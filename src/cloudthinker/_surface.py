from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Literal

from ._errors import CloudThinkerError, ConfigError

SURFACE_HEADER = "X-CloudThinker-Surface"

ClientSurface = Literal["api", "cli", "mcp", "desktop", "cicd", "embed", "mobile"]
ConfirmDecision = Literal["allow", "deny"]


class ConfirmationDeclinedError(CloudThinkerError):
    """Raised when a configured confirmation hook denies a write operation."""

    def __init__(self, operation: str, message: str | None = None) -> None:
        super().__init__(message or f"Operation declined by confirmation prompt: {operation}")
        self.operation = operation


@dataclass(frozen=True, slots=True)
class ConfirmRequest:
    """Context passed to a surface confirmation hook before executing a write."""

    surface: ClientSurface
    operation: str
    method: str
    path: str
    target: str | None = None
    summary: str | None = None


ConfirmHandler = Callable[[ConfirmRequest], ConfirmDecision | Awaitable[ConfirmDecision]]


def _sanitize_ua_token(raw: str) -> str:
    return "".join(ch for ch in raw.strip() if 0x21 <= ord(ch) <= 0x7E and ch not in ("(", ")"))


@dataclass(frozen=True, slots=True)
class SurfaceProfile:
    """Client surface metadata and optional write confirmation hook."""

    surface: ClientSurface = "api"
    app_name: str | None = None
    app_version: str | None = None
    confirm: ConfirmHandler | None = None

    def has_confirm_hook(self) -> bool:
        """Return True when a confirmation handler is configured."""
        return self.confirm is not None

    def user_agent(self, sdk_version: str) -> str:
        """Build the User-Agent header value for this surface profile."""
        ua = f"cloudthinker-sdk-python/{sdk_version} (surface={self.surface})"
        clean_name = _sanitize_ua_token(self.app_name) if self.app_name is not None else ""
        if clean_name:
            ua += f" {clean_name}"
            clean_version = (
                _sanitize_ua_token(self.app_version) if self.app_version is not None else ""
            )
            if clean_version:
                ua += f"/{clean_version}"
        return ua

    def evaluate_confirm_sync(self, request: ConfirmRequest) -> ConfirmDecision:
        """Run the confirmation hook synchronously and return the decision."""
        if self.confirm is None:
            return "allow"
        result = self.confirm(request)
        if inspect.isawaitable(result):
            raise ConfigError("SurfaceProfile.confirm must be synchronous for CloudThinker.")
        return result

    async def evaluate_confirm_async(self, request: ConfirmRequest) -> ConfirmDecision:
        """Run the confirmation hook asynchronously and return the decision."""
        if self.confirm is None:
            return "allow"
        result = self.confirm(request)
        if inspect.isawaitable(result):
            return await result
        return result


def resolve_surface_profile(surface: SurfaceProfile | ClientSurface | None) -> SurfaceProfile:
    """Normalize a surface name, profile, or None into a ``SurfaceProfile``."""
    if isinstance(surface, SurfaceProfile):
        return surface
    if surface is None:
        return SurfaceProfile()
    return SurfaceProfile(surface=surface)
