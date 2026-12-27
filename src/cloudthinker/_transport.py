from __future__ import annotations

import asyncio
import math
import random
import time
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from enum import Enum
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version
from urllib.parse import quote

import httpx

from ._auth import TokenSource
from ._errors import (
    APITimeoutError,
    ConfigError,
    NetworkError,
    _WireError,
    api_error,
    is_retryable,
    parse_wire_error,
)
from ._surface import SURFACE_HEADER, SurfaceProfile

try:
    VERSION = _dist_version("cloudthinker")
except PackageNotFoundError:
    VERSION = "0.1.0"

_WRITE_METHODS = frozenset({"POST", "PATCH", "PUT", "DELETE"})
_BASE_BACKOFF = 0.5
_MAX_BACKOFF = 8.0
_BAD_SEGMENTS = frozenset({"", ".", ".."})
_MAX_WAIT = 60.0


class RetryPolicy(str, Enum):
    """Retry strategy controlling automatic retries on transient failures."""

    STANDARD = "standard"
    NO_AUTO_RETRY_UNKNOWN = "no-auto-retry-unknown"


@dataclass(frozen=True, slots=True)
class Call:
    """Immutable HTTP request specification executed by SDK transports."""

    method: str
    path: str
    path_params: tuple[tuple[str, str], ...]
    query: httpx.QueryParams
    body: bytes | None
    key: str | None
    etag: str | None
    retry_policy: RetryPolicy = RetryPolicy.STANDARD
    confirm_target: str | None = None
    confirm_summary: str | None = None
    timeout: float | httpx.Timeout | None = None
    extra_headers: tuple[tuple[str, str], ...] = ()
    operation_id: str | None = None
    confirm: bool = False
    timeout_floor: float | None = None


def normalize_timeout(timeout: float | httpx.Timeout | None) -> httpx.Timeout | None:
    """Validate and convert a timeout override into an ``httpx.Timeout``."""
    if timeout is None:
        return None
    if isinstance(timeout, httpx.Timeout):
        return timeout
    if isinstance(timeout, bool) or not math.isfinite(timeout) or timeout <= 0:
        raise ConfigError("timeout must be a positive finite number or httpx.Timeout.")
    return httpx.Timeout(timeout)


def _effective_timeout(
    client_timeout: httpx.Timeout,
    override: httpx.Timeout | None,
    floor: float | None,
) -> httpx.Timeout | None:
    if override is not None:
        return override
    if floor is None:
        return None
    if client_timeout.read is None or client_timeout.read >= floor:
        return None
    return httpx.Timeout(
        connect=client_timeout.connect,
        read=floor,
        write=client_timeout.write,
        pool=client_timeout.pool,
    )


def validate_path_segment(name: str, value: str) -> str:
    """Validate a single URL path segment against traversal or empty values."""
    if value in _BAD_SEGMENTS or "/" in value or "\\" in value:
        raise ConfigError(f"Invalid value for path parameter {name}.")
    return value


def _delta(value: str | None) -> float | None:
    if value is None:
        return None
    value = value.strip()
    if value.isdigit():
        return float(value)
    try:
        at = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    return max(0.0, at.timestamp() - time.time())


def wait_seconds(headers: httpx.Headers) -> float | None:
    """Extract a retry delay in seconds from Retry-After or RateLimit-Reset headers."""
    hinted = _delta(headers.get("Retry-After"))
    return hinted if hinted is not None else _delta(headers.get("RateLimit-Reset"))


def _backoff(attempt: int) -> float:
    return random.uniform(0, min(_MAX_BACKOFF, _BASE_BACKOFF * 2**attempt))


def render_path(template: str, params: tuple[tuple[str, str], ...]) -> str:
    """Render and URL-encode a path template using validated parameter values."""
    path = template
    for name, value in params:
        safe = validate_path_segment(name, value)
        path = path.replace("{" + name + "}", quote(safe, safe=""))
    if "{" in path:
        raise ConfigError(f"Missing path parameter in {template}.")
    return path


class _Plan:
    def __init__(
        self,
        base_url: httpx.URL,
        prefix: str,
        call: Call,
        surface: SurfaceProfile,
        default_headers: tuple[tuple[str, str], ...] = (),
    ) -> None:
        path = prefix + render_path(call.path, call.path_params)
        self.url = base_url.copy_with(raw_path=path.encode("ascii")).copy_merge_params(call.query)
        self.headers = httpx.Headers(
            {
                "Accept": "application/json",
                "User-Agent": surface.user_agent(VERSION),
                SURFACE_HEADER: surface.surface,
            }
        )
        for name, value in default_headers:
            self.headers[name] = value
        if call.body is not None:
            self.headers["Content-Type"] = "application/json"
        if call.method.upper() in _WRITE_METHODS:
            self.headers["Idempotency-Key"] = call.key or str(uuid.uuid4())
        if call.etag is not None:
            self.headers["If-Match"] = call.etag
        for name, value in call.extra_headers:
            self.headers[name] = value
        self.timeout = normalize_timeout(call.timeout)


def _wire(response: httpx.Response) -> _WireError | None:
    return parse_wire_error(response.content) if response.status_code >= 400 else None


def _has_unknown_outcome(wire: _WireError | None) -> bool:
    return (
        wire is not None
        and wire.error is not None
        and wire.error.outcome is not None
        and wire.error.outcome.lower() == "unknown"
    )


def _should_retry(
    response: httpx.Response,
    attempt: int,
    retries: int,
    wire: _WireError | None,
    retry_policy: RetryPolicy,
    hinted: float | None,
) -> float | None:
    if attempt >= retries or response.status_code < 400:
        return None
    if retry_policy is RetryPolicy.NO_AUTO_RETRY_UNKNOWN:
        if (
            response.status_code != 429
            or _has_unknown_outcome(wire)
            or (wire is not None and not is_retryable(response.status_code, wire))
        ):
            return None
    elif not is_retryable(response.status_code, wire):
        return None
    if hinted is not None and hinted > _MAX_WAIT:
        return None
    return hinted if hinted is not None else _backoff(attempt)


def _raise_for(
    response: httpx.Response,
    wire: _WireError | None,
    hinted: float | None,
) -> httpx.Response:
    if response.is_success:
        return response
    raise api_error(
        response.status_code,
        wire,
        response.headers.get("X-Request-ID"),
        hinted,
        headers=response.headers,
    )


class _Attempt:
    def __init__(
        self,
        token: str,
        retries: int,
        *,
        retry_policy: RetryPolicy,
        is_write: bool,
    ) -> None:
        self.token = token
        self.retries = retries
        self.retry_policy = retry_policy
        self.is_write = is_write
        self.refreshed = False
        self.attempt = 0

    @property
    def authorization(self) -> str:
        return f"Bearer {self.token}"

    def on_error(self, exc: httpx.TransportError) -> float:
        timed_out = isinstance(exc, httpx.TimeoutException)
        if (
            self.retry_policy is RetryPolicy.NO_AUTO_RETRY_UNKNOWN
            or (timed_out and self.is_write)
            or self.attempt >= self.retries
        ):
            if timed_out:
                raise APITimeoutError(
                    "Request to CloudThinker timed out.",
                    unknown_outcome=self.is_write,
                ) from exc
            raise NetworkError(
                "Could not reach CloudThinker.",
                timed_out=False,
                unknown_outcome=self.is_write,
            ) from exc
        delay = _backoff(self.attempt)
        self.attempt += 1
        return delay

    def wants_refresh(self, response: httpx.Response) -> bool:
        if response.status_code == 401 and not self.refreshed:
            self.refreshed = True
            return True
        return False

    def accept(self, fresh: str | None) -> bool:
        if fresh is not None and fresh != self.token:
            self.token = fresh
            return True
        return False

    def on_response(
        self,
        response: httpx.Response,
        wire: _WireError | None,
        hinted: float | None,
    ) -> float | None:
        delay = _should_retry(
            response,
            self.attempt,
            self.retries,
            wire,
            self.retry_policy,
            hinted,
        )
        if delay is not None:
            self.attempt += 1
        return delay


class SyncTransport:
    """Synchronous HTTP transport handling auth, retries, timeouts, and error mapping."""

    def __init__(
        self,
        http: httpx.Client,
        base_url: httpx.URL,
        auth: TokenSource,
        retries: int,
        surface: SurfaceProfile | None = None,
        default_headers: Mapping[str, str] | None = None,
    ) -> None:
        self._http = http
        self._base_url = base_url
        self._base_prefix = base_url.raw_path.decode("ascii").rstrip("/")
        self._auth = auth
        self._retries = retries
        self.surface = surface or SurfaceProfile()
        self._default_headers = (
            tuple(default_headers.items()) if default_headers is not None else ()
        )

    def send(self, call: Call) -> httpx.Response:
        """Send a synchronous API call with authentication and retry handling."""
        plan = _Plan(self._base_url, self._base_prefix, call, self.surface, self._default_headers)
        state = _Attempt(
            self._auth.token(self._http),
            self._retries,
            retry_policy=call.retry_policy,
            is_write=call.method.upper() in _WRITE_METHODS,
        )
        resolved_timeout = _effective_timeout(self._http.timeout, plan.timeout, call.timeout_floor)
        timeout = resolved_timeout if resolved_timeout is not None else httpx.USE_CLIENT_DEFAULT
        while True:
            plan.headers["Authorization"] = state.authorization
            try:
                response = self._http.request(
                    call.method,
                    plan.url,
                    content=call.body,
                    headers=plan.headers,
                    timeout=timeout,
                    follow_redirects=False,
                )
            except httpx.TransportError as exc:
                time.sleep(state.on_error(exc))
                continue
            if state.wants_refresh(response):
                if state.accept(self._auth.refresh(self._http, state.token)):
                    continue
            wire = _wire(response)
            hinted = None if response.is_success else wait_seconds(response.headers)
            delay = state.on_response(response, wire, hinted)
            if delay is None:
                return _raise_for(response, wire, hinted)
            time.sleep(delay)


class AsyncTransport:
    """Asynchronous HTTP transport handling auth, retries, timeouts, and error mapping."""

    def __init__(
        self,
        http: httpx.AsyncClient,
        base_url: httpx.URL,
        auth: TokenSource,
        retries: int,
        surface: SurfaceProfile | None = None,
        default_headers: Mapping[str, str] | None = None,
    ) -> None:
        self._http = http
        self._base_url = base_url
        self._base_prefix = base_url.raw_path.decode("ascii").rstrip("/")
        self._auth = auth
        self._retries = retries
        self.surface = surface or SurfaceProfile()
        self._default_headers = (
            tuple(default_headers.items()) if default_headers is not None else ()
        )

    async def send(self, call: Call) -> httpx.Response:
        """Send an asynchronous API call with authentication and retry handling."""
        plan = _Plan(self._base_url, self._base_prefix, call, self.surface, self._default_headers)
        state = _Attempt(
            await self._auth.token_async(self._http),
            self._retries,
            retry_policy=call.retry_policy,
            is_write=call.method.upper() in _WRITE_METHODS,
        )
        resolved_timeout = _effective_timeout(self._http.timeout, plan.timeout, call.timeout_floor)
        timeout = resolved_timeout if resolved_timeout is not None else httpx.USE_CLIENT_DEFAULT
        while True:
            plan.headers["Authorization"] = state.authorization
            try:
                response = await self._http.request(
                    call.method,
                    plan.url,
                    content=call.body,
                    headers=plan.headers,
                    timeout=timeout,
                    follow_redirects=False,
                )
            except httpx.TransportError as exc:
                await asyncio.sleep(state.on_error(exc))
                continue
            if state.wants_refresh(response):
                if state.accept(await self._auth.refresh_async(self._http, state.token)):
                    continue
            wire = _wire(response)
            hinted = None if response.is_success else wait_seconds(response.headers)
            delay = state.on_response(response, wire, hinted)
            if delay is None:
                return _raise_for(response, wire, hinted)
            await asyncio.sleep(delay)
