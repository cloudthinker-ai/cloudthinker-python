from __future__ import annotations

from dataclasses import dataclass

import httpx
from pydantic import BaseModel, ConfigDict, PrivateAttr


def _count(value: str | None) -> int | None:
    return int(value) if value is not None and value.isdecimal() else None


@dataclass(frozen=True, slots=True)
class Meta:
    """HTTP response metadata attached to decoded SDK models and pages."""

    status: int
    request_id: str | None
    etag: str | None
    deprecation: str | None
    sunset: str | None
    limit: int | None
    remaining: int | None
    reset: int | None

    @classmethod
    def of(cls, response: httpx.Response) -> Meta:
        """Extract response metadata from an ``httpx.Response``."""
        return cls(
            status=response.status_code,
            request_id=response.headers.get("X-Request-ID"),
            etag=response.headers.get("ETag"),
            deprecation=response.headers.get("Deprecation"),
            sunset=response.headers.get("Sunset"),
            limit=_count(response.headers.get("RateLimit-Limit")),
            remaining=_count(response.headers.get("RateLimit-Remaining")),
            reset=_count(response.headers.get("RateLimit-Reset")),
        )


class Model(BaseModel):
    """Frozen Pydantic base model for CloudThinker API payloads."""

    model_config = ConfigDict(extra="allow", frozen=True, populate_by_name=True)

    _meta: Meta | None = PrivateAttr(default=None)

    @property
    def meta(self) -> Meta | None:
        """Return HTTP response metadata when this model came from an API response."""
        return self._meta
