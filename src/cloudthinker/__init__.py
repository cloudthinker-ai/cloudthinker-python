"""Typed synchronous and asynchronous Python SDK for the CloudThinker public API."""

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version

from . import models
from ._auth import OAuth, Tokens
from ._client import AsyncCloudThinker, CloudThinker
from ._core import AsyncPage, Page, Pager
from ._errors import (
    ApiError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    Category,
    CloudThinkerError,
    ConfigError,
    ConflictError,
    Error,
    FieldError,
    InternalServerError,
    NetworkError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    UnprocessableEntityError,
)
from ._executions import (
    TERMINAL_EXECUTION_STATES,
    ExecutionPollError,
    ExecutionPollSnapshot,
    ExecutionPollUpdate,
    ExecutionStopReason,
    ExecutionWaitConfig,
    ExecutionWaitResult,
    KnownExecutionState,
    async_wait_for_execution,
    is_terminal_execution_state,
    normalize_execution_state,
    wait_for_execution,
)
from ._model import Meta, Model
from ._surface import (
    SURFACE_HEADER,
    ClientSurface,
    ConfirmationDeclinedError,
    ConfirmDecision,
    ConfirmHandler,
    ConfirmRequest,
    SurfaceProfile,
)
from ._transport import RetryPolicy

try:
    __version__ = _dist_version("cloudthinker")
except PackageNotFoundError:
    __version__ = "0.1.1"

__all__ = [
    "SURFACE_HEADER",
    "TERMINAL_EXECUTION_STATES",
    "APITimeoutError",
    "ApiError",
    "AsyncCloudThinker",
    "AsyncPage",
    "AuthenticationError",
    "BadRequestError",
    "Category",
    "ClientSurface",
    "CloudThinker",
    "CloudThinkerError",
    "ConfigError",
    "ConfirmDecision",
    "ConfirmHandler",
    "ConfirmRequest",
    "ConfirmationDeclinedError",
    "ConflictError",
    "Error",
    "ExecutionPollError",
    "ExecutionPollSnapshot",
    "ExecutionPollUpdate",
    "ExecutionStopReason",
    "ExecutionWaitConfig",
    "ExecutionWaitResult",
    "FieldError",
    "InternalServerError",
    "KnownExecutionState",
    "Meta",
    "Model",
    "NetworkError",
    "NotFoundError",
    "OAuth",
    "Page",
    "Pager",
    "PermissionDeniedError",
    "RateLimitError",
    "RetryPolicy",
    "SurfaceProfile",
    "Tokens",
    "UnprocessableEntityError",
    "__version__",
    "async_wait_for_execution",
    "is_terminal_execution_state",
    "models",
    "normalize_execution_state",
    "wait_for_execution",
]
