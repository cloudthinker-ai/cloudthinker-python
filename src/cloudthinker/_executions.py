from __future__ import annotations

import asyncio
import inspect
import math
import threading
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Generic, Literal, TypeGuard, TypeVar

import httpx

from ._errors import APITimeoutError, CloudThinkerError, ConfigError
from ._model import Meta

T = TypeVar("T")
U = TypeVar("U")

TERMINAL_EXECUTION_STATES: frozenset[str] = frozenset(
    {
        "awaiting_approval",
        "approved",
        "succeeded",
        "failed",
        "cancelled",
        "denied",
        "declined",
        "expired",
        "outcome_unknown",
    }
)

KnownExecutionState = Literal[
    "queued",
    "running",
    "awaiting_approval",
    "approved",
    "succeeded",
    "failed",
    "cancelled",
    "denied",
    "declined",
    "expired",
    "outcome_unknown",
]

ExecutionStopReason = Literal["terminal", "timed_out", "cancelled", "max_polls_reached"]


def normalize_execution_state(raw: str) -> str:
    """Normalize an execution state string to its canonical SDK label."""
    normalized = raw.strip().lower()
    if normalized == "pending":
        return "queued"
    if normalized == "in_progress":
        return "running"
    if normalized == "completed":
        return "succeeded"
    if normalized == "canceled":
        return "cancelled"
    return normalized


def is_terminal_execution_state(state: str) -> bool:
    """Return True when ``state`` is a terminal execution state."""
    return normalize_execution_state(state) in TERMINAL_EXECUTION_STATES


@dataclass(frozen=True, slots=True)
class ExecutionWaitConfig:
    """Polling backoff, timeout, and poll-limit settings for execution waiters."""

    initial_interval: float = 0.25
    max_interval: float = 5.0
    backoff_factor: float = 1.5
    timeout: float = 120.0
    max_polls: int | None = None
    poll_timeout: float | None = None
    initial_cursor: str | None = None


@dataclass(frozen=True, slots=True)
class ExecutionPollSnapshot(Generic[T]):
    """Single poll observation returned by a caller-supplied fetch callback."""

    state: str
    payload: T
    cursor: str | None = None
    meta: Meta | None = None


@dataclass(frozen=True, slots=True)
class ExecutionPollUpdate(Generic[T]):
    """Normalized poll update emitted to ``on_update`` and returned on completion."""

    poll: int
    cursor: str | None
    state: str
    payload: T
    meta: Meta | None


@dataclass(frozen=True, slots=True)
class ExecutionWaitResult(Generic[T]):
    """Final outcome returned by ``wait_for_execution`` and ``async_wait_for_execution``."""

    stop_reason: ExecutionStopReason
    final_update: ExecutionPollUpdate[T] | None


class ExecutionPollError(CloudThinkerError, Generic[T]):
    """Raised when a poll attempt fails, preserving last observed progress for resumption."""

    def __init__(
        self,
        cause: Exception,
        *,
        poll: int,
        cursor: str | None,
        last_update: ExecutionPollUpdate[T] | None,
    ) -> None:
        super().__init__(f"Execution poll {poll} failed: {cause}")
        self.cause = cause
        self.poll = poll
        self.cursor = cursor
        self.last_update = last_update


SyncExecutionFetcher = (
    Callable[[str | None], ExecutionPollSnapshot[T]]
    | Callable[[str | None, float], ExecutionPollSnapshot[T]]
)
AsyncExecutionFetcher = (
    Callable[[str | None], Awaitable[ExecutionPollSnapshot[T]]]
    | Callable[[str | None, float], Awaitable[ExecutionPollSnapshot[T]]]
)


def _supports_timeout_arg(fn: Callable[..., object]) -> bool:
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return False
    positional = 0
    for param in sig.parameters.values():
        if param.kind is inspect.Parameter.VAR_POSITIONAL:
            return True
        if param.kind in (
            inspect.Parameter.POSITIONAL_ONLY,
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
        ):
            positional += 1
    return positional >= 2


def _is_sync_with_timeout(
    fn: SyncExecutionFetcher[T],
) -> TypeGuard[Callable[[str | None, float], ExecutionPollSnapshot[T]]]:
    return _supports_timeout_arg(fn)


def _is_async_with_timeout(
    fn: AsyncExecutionFetcher[T],
) -> TypeGuard[Callable[[str | None, float], Awaitable[ExecutionPollSnapshot[T]]]]:
    return _supports_timeout_arg(fn)


def _validate_wait_config(cfg: ExecutionWaitConfig) -> None:
    if isinstance(cfg.timeout, bool) or not math.isfinite(cfg.timeout) or cfg.timeout <= 0:
        raise ConfigError("timeout must be a positive finite number.")
    if (
        isinstance(cfg.initial_interval, bool)
        or not math.isfinite(cfg.initial_interval)
        or cfg.initial_interval < 0
    ):
        raise ConfigError("initial_interval must be a non-negative finite number.")
    if (
        isinstance(cfg.max_interval, bool)
        or not math.isfinite(cfg.max_interval)
        or cfg.max_interval < 0
    ):
        raise ConfigError("max_interval must be a non-negative finite number.")
    if cfg.poll_timeout is not None and (
        isinstance(cfg.poll_timeout, bool)
        or not math.isfinite(cfg.poll_timeout)
        or cfg.poll_timeout <= 0
    ):
        raise ConfigError("poll_timeout must be a positive finite number.")
    if cfg.max_polls is not None and (isinstance(cfg.max_polls, bool) or cfg.max_polls < 0):
        raise ConfigError("max_polls must be a non-negative integer.")


def _poll_budget(cfg: ExecutionWaitConfig, remaining: float) -> float:
    if cfg.poll_timeout is not None:
        return min(cfg.poll_timeout, remaining)
    return remaining


def _next_interval(current: float, maximum: float, factor: float) -> float:
    safe_factor = factor if math.isfinite(factor) and factor >= 1.0 else 1.0
    scaled = current * safe_factor
    if not math.isfinite(scaled):
        return maximum
    return min(scaled, maximum)


def _poll_cursor(current: str | None, received: str | None) -> str | None:
    if received is None:
        return current
    if current is None or not all(s.isascii() and s.isdecimal() for s in (current, received)):
        return received
    previous = current.lstrip("0")
    candidate = received.lstrip("0")
    return current if (len(candidate), candidate) < (len(previous), previous) else received


def wait_for_execution(
    fetch: SyncExecutionFetcher[T],
    config: ExecutionWaitConfig | None = None,
    *,
    on_update: Callable[[ExecutionPollUpdate[T]], None] | None = None,
    cancel: threading.Event | None = None,
) -> ExecutionWaitResult[T]:
    """Poll synchronously until an execution reaches a terminal state or stops."""
    cfg = config or ExecutionWaitConfig()
    _validate_wait_config(cfg)
    deadline = time.monotonic() + cfg.timeout
    interval = cfg.initial_interval
    cursor: str | None = cfg.initial_cursor
    poll = 0
    last_update: ExecutionPollUpdate[T] | None = None
    accepts_timeout = _is_sync_with_timeout(fetch)

    while True:
        if cancel is not None and cancel.is_set():
            return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)

        remaining_before = deadline - time.monotonic()
        if remaining_before <= 0:
            return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)

        attempt = poll + 1
        budget = _poll_budget(cfg, remaining_before)
        try:
            if accepts_timeout and _is_sync_with_timeout(fetch):
                snapshot = fetch(cursor, budget)
            else:
                snapshot = fetch(cursor)  # type: ignore[call-arg]
        except (APITimeoutError, httpx.TimeoutException, TimeoutError) as exc:
            if cancel is not None and cancel.is_set():
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
            if time.monotonic() >= deadline:
                return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)
            raise ExecutionPollError(
                exc,
                poll=attempt,
                cursor=cursor,
                last_update=last_update,
            ) from exc
        except (CloudThinkerError, httpx.HTTPError, OSError) as exc:
            if cancel is not None and cancel.is_set():
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
            raise ExecutionPollError(
                exc,
                poll=attempt,
                cursor=cursor,
                last_update=last_update,
            ) from exc

        poll = attempt
        cursor = _poll_cursor(cursor, snapshot.cursor)
        state = normalize_execution_state(snapshot.state)
        update = ExecutionPollUpdate(
            poll=poll,
            cursor=cursor,
            state=state,
            payload=snapshot.payload,
            meta=snapshot.meta,
        )
        if on_update is not None:
            on_update(update)

        if is_terminal_execution_state(state):
            return ExecutionWaitResult(stop_reason="terminal", final_update=update)
        if cfg.max_polls is not None and poll >= cfg.max_polls:
            return ExecutionWaitResult(stop_reason="max_polls_reached", final_update=update)

        last_update = update
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)

        sleep_for = min(interval, remaining)
        if cancel is not None:
            if cancel.wait(sleep_for):
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
        else:
            time.sleep(sleep_for)
        interval = _next_interval(interval, cfg.max_interval, cfg.backoff_factor)


async def _run_async_poll(
    fetch: AsyncExecutionFetcher[T],
    cursor: str | None,
    budget: float,
    accepts_timeout: bool,
) -> ExecutionPollSnapshot[T]:
    if accepts_timeout and _is_async_with_timeout(fetch):
        return await fetch(cursor, budget)
    return await fetch(cursor)  # type: ignore[call-arg]


async def _discard_task(task: asyncio.Task[U]) -> None:
    if not task.done():
        task.cancel()
        await asyncio.wait({task})
    if task.done() and not task.cancelled():
        task.exception()


async def async_wait_for_execution(
    fetch: AsyncExecutionFetcher[T],
    config: ExecutionWaitConfig | None = None,
    *,
    on_update: Callable[[ExecutionPollUpdate[T]], None] | None = None,
    cancel: asyncio.Event | None = None,
) -> ExecutionWaitResult[T]:
    """Poll asynchronously until an execution reaches a terminal state or stops."""
    cfg = config or ExecutionWaitConfig()
    _validate_wait_config(cfg)
    deadline = time.monotonic() + cfg.timeout
    interval = cfg.initial_interval
    cursor: str | None = cfg.initial_cursor
    poll = 0
    last_update: ExecutionPollUpdate[T] | None = None
    accepts_timeout = _is_async_with_timeout(fetch)

    while True:
        if cancel is not None and cancel.is_set():
            return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)

        remaining_before = deadline - time.monotonic()
        if remaining_before <= 0:
            return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)

        attempt = poll + 1
        budget = _poll_budget(cfg, remaining_before)
        fetch_task: asyncio.Task[ExecutionPollSnapshot[T]] = asyncio.create_task(
            _run_async_poll(fetch, cursor, budget, accepts_timeout)
        )
        cancel_task: asyncio.Task[bool] | None = (
            asyncio.create_task(cancel.wait()) if cancel is not None else None
        )
        wait_tasks: set[asyncio.Task[object]] = (
            {fetch_task, cancel_task} if cancel_task is not None else {fetch_task}
        )
        fetch_consumed = False
        try:
            done, _pending = await asyncio.wait(
                wait_tasks,
                timeout=remaining_before,
                return_when=asyncio.FIRST_COMPLETED,
            )
            if cancel_task is not None and cancel_task in done:
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
            if fetch_task not in done:
                return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)
            fetch_consumed = True
            snapshot = fetch_task.result()
        except (APITimeoutError, httpx.TimeoutException, TimeoutError) as exc:
            if cancel is not None and cancel.is_set():
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
            if time.monotonic() >= deadline:
                return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)
            raise ExecutionPollError(
                exc,
                poll=attempt,
                cursor=cursor,
                last_update=last_update,
            ) from exc
        except (CloudThinkerError, httpx.HTTPError, OSError) as exc:
            if cancel is not None and cancel.is_set():
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
            raise ExecutionPollError(
                exc,
                poll=attempt,
                cursor=cursor,
                last_update=last_update,
            ) from exc
        finally:
            if not fetch_consumed:
                await _discard_task(fetch_task)
            if cancel_task is not None:
                await _discard_task(cancel_task)

        poll = attempt
        cursor = _poll_cursor(cursor, snapshot.cursor)
        state = normalize_execution_state(snapshot.state)
        update = ExecutionPollUpdate(
            poll=poll,
            cursor=cursor,
            state=state,
            payload=snapshot.payload,
            meta=snapshot.meta,
        )
        if on_update is not None:
            on_update(update)

        if is_terminal_execution_state(state):
            return ExecutionWaitResult(stop_reason="terminal", final_update=update)
        if cfg.max_polls is not None and poll >= cfg.max_polls:
            return ExecutionWaitResult(stop_reason="max_polls_reached", final_update=update)

        last_update = update
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)

        sleep_for = min(interval, remaining)
        if cancel is not None:
            try:
                await asyncio.wait_for(cancel.wait(), timeout=sleep_for)
            except asyncio.TimeoutError:
                pass
            else:
                return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)
        else:
            await asyncio.sleep(sleep_for)
        interval = _next_interval(interval, cfg.max_interval, cfg.backoff_factor)
