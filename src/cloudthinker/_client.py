from __future__ import annotations

import os
from collections.abc import Mapping
from types import TracebackType

import httpx

from ._auth import OAuth, TokenSource
from ._core import AsyncCore, SyncCore
from ._errors import ConfigError
from ._operations import AsyncOperations, SyncOperations
from ._surface import ClientSurface, SurfaceProfile, resolve_surface_profile
from ._transport import AsyncTransport, SyncTransport, normalize_timeout

_DEFAULT_URL = "https://app.cloudthinker.io/api/public"
_LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
_TIMEOUT = httpx.Timeout(60.0, connect=10.0)


def _url(value: str | None) -> httpx.URL:
    url = httpx.URL(value or os.environ.get("CLOUDTHINKER_URL") or _DEFAULT_URL)
    host = url.host.rstrip(".")
    local = host in _LOCAL_HOSTS or host.endswith(".localhost")
    if url.scheme != "https" and not (local and url.scheme == "http"):
        raise ConfigError("url must use https.")
    if url.query or url.fragment or url.userinfo:
        raise ConfigError("url must not carry credentials, a query or a fragment.")
    return url


def _token(token: str | None, oauth: OAuth | None) -> str | None:
    if token is None and oauth is None:
        token = os.environ.get("CLOUDTHINKER_TOKEN")
        if token is None:
            raise ConfigError("Set token, oauth or CLOUDTHINKER_TOKEN.")
    return token


def _workspace(workspace: str | None) -> str | None:
    return workspace or os.environ.get("CLOUDTHINKER_WORKSPACE")


def _resolve_timeout(timeout: float | httpx.Timeout | None) -> httpx.Timeout:
    resolved = normalize_timeout(timeout)
    return resolved if resolved is not None else _TIMEOUT


class CloudThinker(SyncOperations):
    """Synchronous client for the CloudThinker public API."""

    def __init__(
        self,
        *,
        token: str | None = None,
        oauth: OAuth | None = None,
        workspace: str | None = None,
        url: str | None = None,
        retries: int = 2,
        surface: SurfaceProfile | ClientSurface | None = None,
        timeout: float | httpx.Timeout | None = None,
        default_headers: Mapping[str, str] | None = None,
        http: httpx.Client | None = None,
    ) -> None:
        if retries < 0:
            raise ConfigError("retries must be non-negative.")
        base = _url(url)
        resolved_timeout = _resolve_timeout(timeout)
        self._http = http or httpx.Client(timeout=resolved_timeout, follow_redirects=False)
        self._owns_http = http is None
        self.surface = resolve_surface_profile(surface)
        auth = TokenSource(_token(token, oauth), oauth, base)
        transport = SyncTransport(
            self._http,
            base,
            auth,
            retries,
            self.surface,
            default_headers=default_headers,
        )
        super().__init__(SyncCore(transport, _workspace(workspace)))

    def close(self) -> None:
        """Close the underlying HTTP client if owned by this instance."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> CloudThinker:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


class AsyncCloudThinker(AsyncOperations):
    """Asynchronous client for the CloudThinker public API."""

    def __init__(
        self,
        *,
        token: str | None = None,
        oauth: OAuth | None = None,
        workspace: str | None = None,
        url: str | None = None,
        retries: int = 2,
        surface: SurfaceProfile | ClientSurface | None = None,
        timeout: float | httpx.Timeout | None = None,
        default_headers: Mapping[str, str] | None = None,
        http: httpx.AsyncClient | None = None,
    ) -> None:
        if retries < 0:
            raise ConfigError("retries must be non-negative.")
        base = _url(url)
        resolved_timeout = _resolve_timeout(timeout)
        self._http = http or httpx.AsyncClient(timeout=resolved_timeout, follow_redirects=False)
        self._owns_http = http is None
        self.surface = resolve_surface_profile(surface)
        auth = TokenSource(_token(token, oauth), oauth, base)
        transport = AsyncTransport(
            self._http,
            base,
            auth,
            retries,
            self.surface,
            default_headers=default_headers,
        )
        super().__init__(AsyncCore(transport, _workspace(workspace)))

    async def close(self) -> None:
        """Close the underlying asynchronous HTTP client if owned by this instance."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> AsyncCloudThinker:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.close()
