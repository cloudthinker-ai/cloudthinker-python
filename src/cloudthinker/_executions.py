from __future__ import annotations

import asyncio
import math
import threading
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Generic, Literal, TypeVar

from ._model import Meta

T = TypeVar("T")

TERMINAL_EXECUTION_STATES: frozenset[str] = frozenset(
    {
        "awaiting_approval",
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
    fetch: Callable[[str | None], ExecutionPollSnapshot[T]],
    config: ExecutionWaitConfig | None = None,
    *,
    on_update: Callable[[ExecutionPollUpdate[T]], None] | None = None,
    cancel: threading.Event | None = None,
) -> ExecutionWaitResult[T]:
    """Poll synchronously until an execution reaches a terminal state or stops."""
    cfg = config or ExecutionWaitConfig()
    deadline = time.monotonic() + cfg.timeout
    interval = cfg.initial_interval
    cursor: str | None = None
    poll = 0
    last_update: ExecutionPollUpdate[T] | None = None

    while True:
        if cancel is not None and cancel.is_set():
            return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)

        if time.monotonic() >= deadline:
            return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)

        poll += 1
        snapshot = fetch(cursor)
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


async def async_wait_for_execution(
    fetch: Callable[[str | None], Awaitable[ExecutionPollSnapshot[T]]],
    config: ExecutionWaitConfig | None = None,
    *,
    on_update: Callable[[ExecutionPollUpdate[T]], None] | None = None,
    cancel: asyncio.Event | None = None,
) -> ExecutionWaitResult[T]:
    """Poll asynchronously until an execution reaches a terminal state or stops."""
    cfg = config or ExecutionWaitConfig()
    deadline = time.monotonic() + cfg.timeout
    interval = cfg.initial_interval
    cursor: str | None = None
    poll = 0
    last_update: ExecutionPollUpdate[T] | None = None

    while True:
        if cancel is not None and cancel.is_set():
            return ExecutionWaitResult(stop_reason="cancelled", final_update=last_update)

        if time.monotonic() >= deadline:
            return ExecutionWaitResult(stop_reason="timed_out", final_update=last_update)

        poll += 1
        snapshot = await fetch(cursor)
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
