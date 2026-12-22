from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Literal, get_args

from pydantic import BaseModel, ConfigDict, ValidationError

Category = Literal[
    "invalid_input",
    "unauthenticated",
    "forbidden",
    "policy_blocked",
    "plan_limit",
    "not_found",
    "conflict",
    "reconnect_required",
    "rate_limited",
    "dependency_unavailable",
    "dependency_timeout",
    "internal",
]


class _Headers(Mapping[str, str]):
    """Read-only, case-insensitive view over HTTP response headers."""

    __slots__ = ("_data",)

    def __init__(self, headers: Mapping[str, str] | None = None) -> None:
        self._data: dict[str, str] = (
            {key.lower(): value for key, value in headers.items()} if headers is not None else {}
        )

    def __getitem__(self, key: str) -> str:
        return self._data[key.lower()]

    def __contains__(self, key: object) -> bool:
        return isinstance(key, str) and key.lower() in self._data

    def __iter__(self) -> Iterator[str]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"Headers({self._data!r})"


class FieldError(BaseModel):
    """Field-level validation error reported inside an API error response."""

    model_config = ConfigDict(frozen=True)

    path: list[str | int]
    code: str
    message: str


class _WireDetail(BaseModel):
    code: str | None = None
    category: str | None = None
    message: str | None = None
    action: str | None = None
    action_target: str | None = None
    owner: str | None = None
    recovery: str | None = None
    outcome: str | None = None
    retryable: bool | None = None
    field_errors: list[FieldError] | None = None


class _WireError(BaseModel):
    error: _WireDetail | None = None
    request_id: str | None = None


class CloudThinkerError(Exception):
    """Base exception for all errors raised by the CloudThinker SDK."""


Error = CloudThinkerError


class ConfigError(CloudThinkerError):
    """Raised when client configuration or request parameters are invalid."""


class NetworkError(CloudThinkerError):
    """Raised when a request fails at the network or transport layer."""

    def __init__(
        self,
        message: str,
        *,
        timed_out: bool = False,
        unknown_outcome: bool = False,
    ) -> None:
        super().__init__(message)
        self.timed_out = timed_out
        self.unknown_outcome = unknown_outcome


class APITimeoutError(NetworkError):
    """Raised when a request times out before receiving a response."""

    def __init__(
        self,
        message: str = "Request to CloudThinker timed out.",
        *,
        unknown_outcome: bool = False,
    ) -> None:
        super().__init__(message, timed_out=True, unknown_outcome=unknown_outcome)


class ApiError(CloudThinkerError):
    """Raised when the CloudThinker API returns a non-2xx HTTP response."""

    def __init__(
        self,
        *,
        status: int,
        code: str,
        category: Category,
        message: str,
        action: str | None,
        action_target: str | None,
        retryable: bool,
        field_errors: list[FieldError],
        request_id: str | None,
        wait: float | None,
        owner: str | None = None,
        recovery: str | None = None,
        outcome: str | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(f"{message} (request {request_id})" if request_id else message)
        self.status = status
        self.code = code
        self.category: Category = category
        self.message = message
        self.action = action
        self.action_target = action_target
        self.retryable = retryable
        self.field_errors = field_errors
        self.request_id = request_id
        self.wait = wait
        self.owner = owner
        self.recovery = recovery
        self.outcome = outcome
        self.headers: Mapping[str, str] = _Headers(headers)

    def has_unknown_outcome(self) -> bool:
        """Return True when the API reported that the operation outcome is unknown."""
        return self.outcome is not None and self.outcome.lower() == "unknown"


class BadRequestError(ApiError):
    """Raised on HTTP 400 Bad Request responses."""


class AuthenticationError(ApiError):
    """Raised on HTTP 401 Unauthorized responses."""


class PermissionDeniedError(ApiError):
    """Raised on HTTP 403 Forbidden responses."""


class NotFoundError(ApiError):
    """Raised on HTTP 404 Not Found responses."""


class ConflictError(ApiError):
    """Raised on HTTP 409 Conflict responses."""


class UnprocessableEntityError(ApiError):
    """Raised on HTTP 422 Unprocessable Entity responses."""


class RateLimitError(ApiError):
    """Raised on HTTP 429 Too Many Requests responses."""


class InternalServerError(ApiError):
    """Raised on HTTP 5xx server error responses."""


_CATEGORIES: dict[str, Category] = {
    category: category for category in get_args(Category)
}
_RETRYABLE_STATUSES = frozenset({429, 502, 503, 504})
_STATUS_ERROR_MAP: dict[int, type[ApiError]] = {
    400: BadRequestError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    409: ConflictError,
    422: UnprocessableEntityError,
    429: RateLimitError,
}


def error_class_for_status(status: int) -> type[ApiError]:
    if status in _STATUS_ERROR_MAP:
        return _STATUS_ERROR_MAP[status]
    if status >= 500:
        return InternalServerError
    return ApiError


def _category_for_status(status: int) -> Category:
    if status == 401:
        return "unauthenticated"
    if status == 403:
        return "forbidden"
    if status == 404:
        return "not_found"
    if status in (409, 412):
        return "conflict"
    if status == 429:
        return "rate_limited"
    if status == 504:
        return "dependency_timeout"
    if status in (502, 503):
        return "dependency_unavailable"
    if status >= 500:
        return "internal"
    return "invalid_input"


def _as_category(value: str | None, status: int) -> Category:
    if value is not None:
        category = _CATEGORIES.get(value)
        if category is not None:
            return category
    return _category_for_status(status)


def parse_wire_error(content: bytes) -> _WireError | None:
    try:
        return _WireError.model_validate_json(content)
    except ValidationError:
        return None


def _retryable(detail: _WireDetail | None, status: int) -> bool:
    if detail is not None and detail.retryable is not None:
        return detail.retryable
    return status in _RETRYABLE_STATUSES


def is_retryable(status: int, wire: _WireError | None) -> bool:
    return _retryable(wire.error if wire is not None else None, status)


def api_error(
    status: int,
    wire: _WireError | None,
    request_id: str | None,
    wait: float | None,
    headers: Mapping[str, str] | None = None,
) -> ApiError:
    wire = wire or _WireError()
    detail = wire.error or _WireDetail()
    category = _as_category(detail.category, status)
    cls = error_class_for_status(status)
    return cls(
        status=status,
        code=detail.code or category,
        category=category,
        message=detail.message or f"HTTP {status}",
        action=detail.action,
        action_target=detail.action_target,
        retryable=_retryable(detail, status),
        field_errors=detail.field_errors or [],
        request_id=request_id or wire.request_id,
        wait=wait,
        owner=detail.owner,
        recovery=detail.recovery,
        outcome=detail.outcome,
        headers=headers,
    )
