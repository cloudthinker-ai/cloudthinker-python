from __future__ import annotations

import math
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator, Mapping, Sequence
from dataclasses import replace
from typing import Generic, Protocol, TypeVar, overload

import httpx
from pydantic import BaseModel

from ._errors import ConfigError
from ._model import Meta, Model
from ._surface import ConfirmationDeclinedError, ConfirmRequest, SurfaceProfile
from ._transport import (
    AsyncTransport,
    Call,
    RetryPolicy,
    SyncTransport,
    render_path,
    validate_path_segment,
)

ModelT = TypeVar("ModelT", bound=BaseModel)
ItemT = TypeVar("ItemT", bound=BaseModel)
ItemT_co = TypeVar("ItemT_co", bound=BaseModel, covariant=True)

QueryValue = str | int | float | bool | Sequence[str | int | float | bool] | None

_WORKSPACE = "workspace_id"
_WRITE_METHODS = frozenset({"POST", "PATCH", "PUT", "DELETE"})
_DEFAULT_CONNECTION_EXEC_TIMEOUT = 120.0
_CONNECTION_TIMEOUT_GRACE = 30.0
_CONNECTION_RESUME_TIMEOUT_FLOOR = _DEFAULT_CONNECTION_EXEC_TIMEOUT + _CONNECTION_TIMEOUT_GRACE


def _connection_timeout_floor(operation_id: str | None, body: BaseModel | None) -> float | None:
    if operation_id == "connections.writes.resume":
        return _CONNECTION_RESUME_TIMEOUT_FLOOR
    if operation_id not in {"connections.reads.create", "connections.writes.create"}:
        return None
    if body is not None:
        run_in_background: object = getattr(body, "run_in_background", False)
        if run_in_background is True:
            return None
        raw_timeout: object = getattr(body, "timeout", None)
        if (
            isinstance(raw_timeout, (int, float))
            and not isinstance(raw_timeout, bool)
            and math.isfinite(raw_timeout)
            and raw_timeout > 0
        ):
            return float(raw_timeout) + _CONNECTION_TIMEOUT_GRACE
    return _DEFAULT_CONNECTION_EXEC_TIMEOUT + _CONNECTION_TIMEOUT_GRACE


class PageModel(Protocol[ItemT_co]):
    """Structural protocol for paginated API response models."""

    @property
    def items(self) -> Sequence[ItemT_co]: ...

    @property
    def next_cursor(self) -> str | None: ...


def _query(values: Mapping[str, QueryValue]) -> httpx.QueryParams:
    pairs: list[tuple[str, str | int | float | bool | None]] = []
    for name, value in values.items():
        if value is None:
            continue
        items = value if isinstance(value, Sequence) and not isinstance(value, str) else [value]
        for item in items:
            pairs.append((name, str(item).lower() if isinstance(item, bool) else str(item)))
    return httpx.QueryParams(pairs)


def build_call(
    method: str,
    path: str,
    path_params: Mapping[str, str],
    query: Mapping[str, QueryValue] | None = None,
    body: BaseModel | None = None,
    key: str | None = None,
    etag: str | None = None,
    *,
    retry_policy: RetryPolicy = RetryPolicy.STANDARD,
    confirm_target: str | None = None,
    confirm_summary: str | None = None,
    timeout: float | httpx.Timeout | None = None,
    extra_headers: Mapping[str, str] | None = None,
    operation_id: str | None = None,
    confirm: bool = False,
) -> Call:
    """Build an immutable ``Call`` specification for transport execution."""
    return Call(
        method=method,
        path=path,
        path_params=tuple(path_params.items()),
        query=_query(query or {}),
        body=body.model_dump_json(exclude_unset=True, by_alias=True).encode()
        if body is not None
        else None,
        key=key,
        etag=etag,
        retry_policy=retry_policy,
        confirm_target=confirm_target,
        confirm_summary=confirm_summary,
        timeout=timeout,
        extra_headers=tuple(extra_headers.items()) if extra_headers is not None else (),
        operation_id=operation_id,
        confirm=confirm,
        timeout_floor=_connection_timeout_floor(operation_id, body) if timeout is None else None,
    )


def _confirm_request(surface: SurfaceProfile, scoped: Call) -> ConfirmRequest:
    method = scoped.method.upper()
    rendered_path = render_path(scoped.path, scoped.path_params)
    return ConfirmRequest(
        surface=surface.surface,
        operation=scoped.operation_id or f"{method} {scoped.path}",
        method=method,
        path=rendered_path,
        target=scoped.confirm_target,
        summary=scoped.confirm_summary,
    )


def _scope(call: Call, workspace: str | None) -> Call:
    if "{" + _WORKSPACE + "}" not in call.path:
        return call
    if workspace is None:
        raise ConfigError(
            "No workspace: pass workspace to the client, set CLOUDTHINKER_WORKSPACE "
            "or use ct.workspace(id)."
        )
    return replace(call, path_params=((_WORKSPACE, workspace), *call.path_params))


def _is_empty_response(response: httpx.Response) -> bool:
    return response.status_code == 204 or not response.content.strip()


def _parse_page(page_type: type[PageModel[ItemT]], response: httpx.Response) -> PageModel[ItemT]:
    if not issubclass(page_type, BaseModel):
        raise TypeError("page_type must be a model")
    if _is_empty_response(response):
        page: PageModel[ItemT] = page_type.model_validate({"items": [], "next_cursor": None})
        return page
    page = page_type.model_validate_json(response.content)
    return page


def _decode(response: httpx.Response, response_type: type[ModelT]) -> ModelT:
    if _is_empty_response(response):
        value = response_type.model_validate({})
    else:
        value = response_type.model_validate_json(response.content)
    if isinstance(value, Model):
        value._meta = Meta.of(response)
    return value


def _with_cursor(call: Call, cursor: str | None) -> Call:
    return call if cursor is None else replace(call, query=call.query.set("cursor", cursor))


class SyncCore:
    """Synchronous request execution and pagination coordinator."""

    def __init__(self, transport: SyncTransport, workspace: str | None) -> None:
        self._transport = transport
        self._workspace = (
            validate_path_segment("workspace", workspace) if workspace is not None else None
        )

    def scoped(self, workspace: str) -> SyncCore:
        """Return a core instance bound to the validated workspace identifier."""
        return SyncCore(self._transport, validate_path_segment("workspace", workspace))

    def _send(self, call: Call) -> httpx.Response:
        scoped = _scope(call, self._workspace)
        surface = self._transport.surface
        if surface.has_confirm_hook() and (
            scoped.confirm or scoped.method.upper() in _WRITE_METHODS
        ):
            req = _confirm_request(surface, scoped)
            if surface.evaluate_confirm_sync(req) != "allow":
                raise ConfirmationDeclinedError(req.operation)
        return self._transport.send(scoped)

    @overload
    def request(self, response_type: type[ModelT], call: Call) -> ModelT: ...

    @overload
    def request(self, response_type: None, call: Call) -> None: ...

    def request(self, response_type: type[ModelT] | None, call: Call) -> ModelT | None:
        """Execute a request and decode the response into ``response_type``."""
        response = self._send(call)
        if response_type is None:
            return None
        return _decode(response, response_type)

    def page(self, page_type: type[PageModel[ItemT]], call: Call) -> Page[ItemT]:
        """Fetch the first page of a cursor-paginated endpoint."""

        def fetch(cursor: str | None) -> Page[ItemT]:
            response = self._send(_with_cursor(call, cursor))
            body = _parse_page(page_type, response)
            return Page(list(body.items), body.next_cursor, Meta.of(response), fetch)

        return fetch(None)


class AsyncCore:
    """Asynchronous request execution and pagination coordinator."""

    def __init__(self, transport: AsyncTransport, workspace: str | None) -> None:
        self._transport = transport
        self._workspace = (
            validate_path_segment("workspace", workspace) if workspace is not None else None
        )

    def scoped(self, workspace: str) -> AsyncCore:
        """Return a core instance bound to the validated workspace identifier."""
        return AsyncCore(self._transport, validate_path_segment("workspace", workspace))

    async def _send(self, call: Call) -> httpx.Response:
        scoped = _scope(call, self._workspace)
        surface = self._transport.surface
        if surface.has_confirm_hook() and (
            scoped.confirm or scoped.method.upper() in _WRITE_METHODS
        ):
            req = _confirm_request(surface, scoped)
            if await surface.evaluate_confirm_async(req) != "allow":
                raise ConfirmationDeclinedError(req.operation)
        return await self._transport.send(scoped)

    @overload
    async def request(self, response_type: type[ModelT], call: Call) -> ModelT: ...

    @overload
    async def request(self, response_type: None, call: Call) -> None: ...

    async def request(self, response_type: type[ModelT] | None, call: Call) -> ModelT | None:
        """Execute an asynchronous request and decode the response into ``response_type``."""
        response = await self._send(call)
        if response_type is None:
            return None
        return _decode(response, response_type)

    def page(self, page_type: type[PageModel[ItemT]], call: Call) -> Pager[ItemT]:
        """Return an awaitable and async-iterable pager for a paginated endpoint."""

        async def fetch(cursor: str | None) -> AsyncPage[ItemT]:
            response = await self._send(_with_cursor(call, cursor))
            body = _parse_page(page_type, response)
            return AsyncPage(list(body.items), body.next_cursor, Meta.of(response), fetch)

        return Pager(fetch)


class Page(Generic[ItemT]):
    """Synchronous page of cursor-paginated results."""

    def __init__(
        self,
        items: list[ItemT],
        cursor: str | None,
        meta: Meta,
        fetch: Callable[[str | None], Page[ItemT]],
    ) -> None:
        self.items = items
        self.cursor = cursor
        self.meta = meta
        self._fetch = fetch

    def has_next_page(self) -> bool:
        """Return True when another page is available via ``next()``."""
        return self.cursor is not None

    def next(self) -> Page[ItemT] | None:
        """Fetch and return the next page, or None when exhausted."""
        return self._fetch(self.cursor) if self.cursor is not None else None

    def iter_pages(self) -> Iterator[Page[ItemT]]:
        """Yield this page followed by each subsequent page until exhausted."""
        page: Page[ItemT] | None = self
        while page is not None:
            yield page
            page = page.next()

    def __iter__(self) -> Iterator[ItemT]:
        for page in self.iter_pages():
            yield from page.items


class AsyncPage(Generic[ItemT]):
    """Asynchronous page of cursor-paginated results."""

    def __init__(
        self,
        items: list[ItemT],
        cursor: str | None,
        meta: Meta,
        fetch: Callable[[str | None], Awaitable[AsyncPage[ItemT]]],
    ) -> None:
        self.items = items
        self.cursor = cursor
        self.meta = meta
        self._fetch = fetch

    def has_next_page(self) -> bool:
        """Return True when another page is available via ``await next()``."""
        return self.cursor is not None

    async def next(self) -> AsyncPage[ItemT] | None:
        """Fetch and return the next page asynchronously, or None when exhausted."""
        return await self._fetch(self.cursor) if self.cursor is not None else None

    async def iter_pages(self) -> AsyncIterator[AsyncPage[ItemT]]:
        """Yield this page followed by each subsequent page until exhausted."""
        page: AsyncPage[ItemT] | None = self
        while page is not None:
            yield page
            page = await page.next()

    async def __aiter__(self) -> AsyncIterator[ItemT]:
        async for page in self.iter_pages():
            for item in page.items:
                yield item


class Pager(Generic[ItemT]):
    """Awaitable and async-iterable handle for cursor-paginated async endpoints."""

    def __init__(self, fetch: Callable[[str | None], Awaitable[AsyncPage[ItemT]]]) -> None:
        self._fetch = fetch

    def __await__(self) -> Iterator[AsyncPage[ItemT]]:
        return self._fetch(None).__await__()

    async def iter_pages(self) -> AsyncIterator[AsyncPage[ItemT]]:
        """Fetch and yield each page starting from the first page."""
        page = await self._fetch(None)
        async for current in page.iter_pages():
            yield current

    async def __aiter__(self) -> AsyncIterator[ItemT]:
        async for page in self.iter_pages():
            for item in page.items:
                yield item
