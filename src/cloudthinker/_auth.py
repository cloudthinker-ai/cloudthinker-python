from __future__ import annotations

import asyncio
import inspect
import re
import threading
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from ._errors import ApiError, APITimeoutError, ConfigError, NetworkError, error_class_for_status

_TOKEN = re.compile(r"ct_(pat|sat|wit|oat)_[A-Za-z0-9_-]+")
_REFRESH = re.compile(r"ct_ort_[A-Za-z0-9_-]+")
_EXPIRY_SKEW_SECONDS = 60.0


def check_token(value: str, pattern: re.Pattern[str], label: str) -> str:
    """Validate that ``value`` matches the expected CloudThinker token format."""
    if not pattern.fullmatch(value):
        raise ConfigError(f"{label} is not a CloudThinker token of the expected kind.")
    return value


def check_access_token(value: str) -> str:
    """Validate a CloudThinker access token string."""
    return check_token(value, _TOKEN, "token")


@dataclass(frozen=True, slots=True)
class Tokens:
    """OAuth access and refresh token pair with optional UNIX expiry timestamp."""

    access: str = field(repr=False)
    refresh: str = field(repr=False)
    expires: float | None = None


@dataclass(frozen=True, slots=True)
class OAuth:
    """OAuth configuration with single-flight token refresh and persistence hook."""

    access: str = field(repr=False)
    refresh: str = field(repr=False)
    client: str
    expires: float | None = None
    endpoint: str | None = None
    store: Callable[[Tokens], Awaitable[None] | None] | None = None


class _TokenResponse(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    access_token: str = Field(repr=False)
    refresh_token: str = Field(repr=False)
    expires_in: float | None = None


def _refresh_failed(response: httpx.Response | None) -> ApiError:
    status = response.status_code if response is not None else 401
    cls = error_class_for_status(status)
    return cls(
        status=status,
        code="refresh_failed",
        category="unauthenticated",
        message="The session expired. Sign in again to get new tokens.",
        action="sign_in",
        action_target=None,
        retryable=False,
        field_errors=[],
        request_id=response.headers.get("X-Request-ID") if response is not None else None,
        wait=None,
        headers=response.headers if response is not None else None,
    )


class TokenSource:
    """Manages static or refreshable OAuth bearer tokens for HTTP requests."""

    def __init__(self, token: str | None, oauth: OAuth | None, url: httpx.URL) -> None:
        if (token is None) == (oauth is None):
            raise ConfigError("Pass exactly one of token or oauth.")
        self._static = check_access_token(token) if token is not None else None
        self._oauth = oauth
        self._tokens: Tokens | None = None
        self._endpoint: httpx.URL | None = None
        if oauth is not None:
            self._tokens = Tokens(
                check_access_token(oauth.access),
                check_token(oauth.refresh, _REFRESH, "oauth.refresh"),
                oauth.expires,
            )
            self._endpoint = url.join(oauth.endpoint or "/api/oauth/token")
            if (
                self._endpoint.host != url.host
                or self._endpoint.scheme != url.scheme
                or self._endpoint.port != url.port
            ):
                raise ConfigError("oauth.endpoint must be on the API origin.")
        self._thread_lock = threading.Lock()
        self._async_lock: asyncio.Lock | None = None

    def _get_async_lock(self) -> asyncio.Lock:
        if self._async_lock is None:
            self._async_lock = asyncio.Lock()
        return self._async_lock

    def _needs_refresh(self) -> bool:
        tokens = self._tokens
        return (
            tokens is not None
            and tokens.expires is not None
            and tokens.expires - _EXPIRY_SKEW_SECONDS <= time.time()
        )

    def _current(self) -> str:
        if self._static is not None:
            return self._static
        if self._tokens is None:
            raise ConfigError("No token configured.")
        return self._tokens.access

    def _form(self) -> dict[str, str]:
        if self._oauth is None or self._tokens is None:
            raise ConfigError("No OAuth tokens configured.")
        return {
            "grant_type": "refresh_token",
            "refresh_token": self._tokens.refresh,
            "client_id": self._oauth.client,
        }

    def _accept(self, response: httpx.Response) -> Tokens:
        if not response.is_success:
            raise _refresh_failed(response)
        try:
            body = _TokenResponse.model_validate_json(response.content)
        except ValidationError:
            body = None
        if body is None:
            raise _refresh_failed(response)
        self._tokens = Tokens(
            check_access_token(body.access_token),
            check_token(body.refresh_token, _REFRESH, "refresh_token"),
            time.time() + body.expires_in if body.expires_in is not None else None,
        )
        return self._tokens

    def _store(self, tokens: Tokens) -> Awaitable[None] | None:
        store = self._oauth.store if self._oauth is not None else None
        return store(tokens) if store is not None else None

    def token(self, http: httpx.Client) -> str:
        """Return a valid access token, refreshing synchronously if expired."""
        if self._needs_refresh():
            return self.refresh(http, self._current()) or self._current()
        return self._current()

    def refresh(self, http: httpx.Client, rejected: str) -> str | None:
        """Perform a single-flight synchronous OAuth token refresh."""
        if self._endpoint is None:
            return None
        with self._thread_lock:
            if self._current() != rejected:
                return self._current()
            try:
                response = http.post(self._endpoint, data=self._form(), follow_redirects=False)
            except httpx.TimeoutException as exc:
                raise APITimeoutError("Token refresh timed out.") from exc
            except httpx.TransportError as exc:
                raise NetworkError("Token refresh failed to reach CloudThinker.") from exc
            tokens = self._accept(response)
        pending = self._store(tokens)
        if inspect.isawaitable(pending):
            raise ConfigError("oauth.store must be synchronous for CloudThinker.")
        return tokens.access

    async def token_async(self, http: httpx.AsyncClient) -> str:
        """Return a valid access token, refreshing asynchronously if expired."""
        if self._needs_refresh():
            return await self.refresh_async(http, self._current()) or self._current()
        return self._current()

    async def refresh_async(self, http: httpx.AsyncClient, rejected: str) -> str | None:
        """Perform a single-flight asynchronous OAuth token refresh."""
        if self._endpoint is None:
            return None
        async with self._get_async_lock():
            if self._current() != rejected:
                return self._current()
            try:
                response = await http.post(
                    self._endpoint, data=self._form(), follow_redirects=False
                )
            except httpx.TimeoutException as exc:
                raise APITimeoutError("Token refresh timed out.") from exc
            except httpx.TransportError as exc:
                raise NetworkError("Token refresh failed to reach CloudThinker.") from exc
            tokens = self._accept(response)
        pending = self._store(tokens)
        if pending is not None:
            await pending
        return tokens.access
