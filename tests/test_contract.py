from __future__ import annotations

import asyncio
import gc
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import httpx
import pytest
from pydantic import BaseModel

from cloudthinker import (
    SURFACE_HEADER,
    ApiError,
    APITimeoutError,
    AsyncCloudThinker,
    AuthenticationError,
    BadRequestError,
    CloudThinker,
    CloudThinkerError,
    ConfigError,
    ConfirmationDeclinedError,
    ConfirmDecision,
    ConfirmRequest,
    ConflictError,
    Error,
    ExecutionPollError,
    ExecutionPollSnapshot,
    ExecutionWaitConfig,
    InternalServerError,
    Model,
    NetworkError,
    NotFoundError,
    OAuth,
    PermissionDeniedError,
    RateLimitError,
    RetryPolicy,
    SurfaceProfile,
    Tokens,
    UnprocessableEntityError,
    __version__,
    async_wait_for_execution,
    is_terminal_execution_state,
    models,
    wait_for_execution,
)
from cloudthinker._auth import TokenSource
from cloudthinker._core import AsyncCore, SyncCore, build_call
from cloudthinker._transport import AsyncTransport, SyncTransport

_WS_ID = "00000000-0000-0000-0000-000000000001"
_SCOPE_ID = "00000000-0000-0000-0000-000000000002"
_USER_ID = "00000000-0000-0000-0000-000000000003"
_CONN_ID = "00000000-0000-0000-0000-000000000004"
_EXEC_1 = "00000000-0000-0000-0000-000000000010"
_EXEC_R1 = "00000000-0000-0000-0000-000000000011"
_EXEC_W1 = "00000000-0000-0000-0000-000000000012"


class _DummyItem(BaseModel):
    id: str


class _DummyPage(BaseModel):
    items: list[_DummyItem]
    next_cursor: str | None = None


def _execution_payload(
    execution_id: str,
    status: str,
    next_cursor: int | None = None,
) -> dict[str, object]:
    now = "2026-12-21T04:00:00Z"
    return {
        "id": execution_id,
        "workspace_id": _WS_ID,
        "scope_id": _SCOPE_ID,
        "requested_by_user_id": _USER_ID,
        "client_surface": "cli",
        "caller_channel": "public_api",
        "mode": "read",
        "targets": ["pg-main"],
        "status": status,
        "timeout": 120,
        "run_in_background": False,
        "task_id": None,
        "return_code": 0,
        "stdout": "ok",
        "stderr": None,
        "output": "ok",
        "next_cursor": next_cursor,
        "truncated": False,
        "output_expired": False,
        "connection_provenance": [],
        "output_reference": None,
        "connection_failures": [],
        "termination_reason": None,
        "verdict": None,
        "verdict_reason": None,
        "access_class": None,
        "approval_request_id": None,
        "decided_by_user_id": None,
        "decided_at": None,
        "decline_reason": None,
        "executed_at": now,
        "expires_at": now,
        "created_at": now,
        "updated_at": now,
    }


def _json_response(
    status: int,
    payload: object,
    headers: dict[str, str] | None = None,
) -> httpx.Response:
    return httpx.Response(status, json=payload, headers=headers)


def test_url_validation_enforces_https_and_loopback() -> None:
    for url in (
        "https://app.cloudthinker.io/api/public",
        "http://localhost:8000/api/public",
        "http://dev.localhost:8000/api/public",
        "http://127.0.0.1:8080/api/public",
        "http://[::1]:8080/api/public",
    ):
        with CloudThinker(url=url, token="ct_sat_valid_123"):
            pass

    for url in (
        "http://app.cloudthinker.io/api/public",
        "http://example.com/api/public",
        "https://user:pass@app.cloudthinker.io/api/public",
        "https://app.cloudthinker.io/api/public?foo=bar",
        "https://app.cloudthinker.io/api/public#frag",
        "ftp://app.cloudthinker.io/api/public",
    ):
        with pytest.raises(ConfigError):
            CloudThinker(url=url, token="ct_sat_valid_123")


def test_sync_single_flight_oauth_refresh() -> None:
    refresh_calls = 0
    stored_tokens: list[Tokens] = []
    lock = threading.Lock()

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal refresh_calls
        if request.url.path == "/api/oauth/token":
            time.sleep(0.03)
            with lock:
                refresh_calls += 1
            return _json_response(
                200,
                {
                    "access_token": "ct_oat_fresh_token",
                    "refresh_token": "ct_ort_fresh_refresh",
                    "expires_in": 3600,
                },
            )
        if request.headers.get("Authorization") == "Bearer ct_oat_old_token":
            return _json_response(
                401,
                {
                    "error": {
                        "code": "unauthenticated",
                        "category": "unauthenticated",
                        "message": "expired",
                        "retryable": False,
                    }
                },
            )
        assert request.headers.get("Authorization") == "Bearer ct_oat_fresh_token"
        return _json_response(200, {"items": []})

    http = httpx.Client(transport=httpx.MockTransport(handler))
    oauth = OAuth(
        access="ct_oat_old_token",
        refresh="ct_ort_old_refresh",
        client="cli-test",
        expires=time.time() + 3600,
        store=stored_tokens.append,
    )
    with CloudThinker(
        url="https://app.cloudthinker.io/api/public",
        workspace="ws-1",
        oauth=oauth,
        http=http,
    ) as ct:
        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(ct.connections.targets.list) for _ in range(6)]
            results = [f.result() for f in futures]
    http.close()

    assert len(results) == 6
    assert refresh_calls == 1
    assert len(stored_tokens) == 1


def test_async_single_flight_oauth_refresh() -> None:
    refresh_calls = 0
    stored_tokens: list[Tokens] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal refresh_calls
        if request.url.path == "/api/oauth/token":
            await asyncio.sleep(0.03)
            refresh_calls += 1
            return _json_response(
                200,
                {
                    "access_token": "ct_oat_fresh_token",
                    "refresh_token": "ct_ort_fresh_refresh",
                    "expires_in": 3600,
                },
            )
        if request.headers.get("Authorization") == "Bearer ct_oat_old_token":
            return _json_response(
                401,
                {
                    "error": {
                        "code": "unauthenticated",
                        "category": "unauthenticated",
                        "message": "expired",
                        "retryable": False,
                    }
                },
            )
        assert request.headers.get("Authorization") == "Bearer ct_oat_fresh_token"
        return _json_response(200, {"items": []})

    async def store(tokens: Tokens) -> None:
        stored_tokens.append(tokens)

    async def run() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            oauth = OAuth(
                access="ct_oat_old_token",
                refresh="ct_ort_old_refresh",
                client="cli-test",
                expires=time.time() + 3600,
                store=store,
            )
            async with AsyncCloudThinker(
                url="https://app.cloudthinker.io/api/public",
                workspace="ws-1",
                oauth=oauth,
                http=http,
            ) as ct:
                results = await asyncio.gather(*(ct.connections.targets.list() for _ in range(6)))
                assert len(results) == 6

    asyncio.run(run())
    assert refresh_calls == 1
    assert len(stored_tokens) == 1


def test_idempotency_key_stability_on_429_retry() -> None:
    seen_keys: list[str] = []
    attempts = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        seen_keys.append(request.headers["Idempotency-Key"])
        attempts += 1
        if attempts == 1:
            return _json_response(
                429,
                {
                    "error": {
                        "code": "rate_limited",
                        "category": "rate_limited",
                        "message": "slow down",
                        "retryable": True,
                    }
                },
                headers={"Retry-After": "0"},
            )
        return _json_response(201, _execution_payload(_EXEC_1, "succeeded"))

    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            retries=2,
            http=http,
        ) as ct:
            res = ct.connections.reads.create(
                models.ConnectionReadCreate(targets=["pg-main"], script="SELECT 1")
            )
            assert res.id == UUID(_EXEC_1)

    assert len(seen_keys) == 2
    assert seen_keys[0] == seen_keys[1]
    assert len(seen_keys[0]) > 0


def test_no_auto_retry_unknown_sync_and_async() -> None:
    base = httpx.URL("https://app.cloudthinker.io/api/public")
    auth = TokenSource("ct_sat_abc", None, base)

    # Sync: network timeout does not retry and raises APITimeoutError (subclass of NetworkError).
    sync_net_hits = 0

    def sync_timeout(_request: httpx.Request) -> httpx.Response:
        nonlocal sync_net_hits
        sync_net_hits += 1
        raise httpx.ReadTimeout("timed out")

    with httpx.Client(transport=httpx.MockTransport(sync_timeout)) as http:
        transport = SyncTransport(http, base, auth, retries=3)
        call = build_call(
            "POST",
            "/v1/workspaces/{workspace_id}/connections/writes",
            {"workspace_id": "ws-1"},
            body=models.ConnectionWriteCreate(
                targets=["pg-main"],
                script="DELETE FROM tmp",
                reasoning="cleanup",
            ),
            retry_policy=RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
        )
        with pytest.raises(APITimeoutError) as exc_info:
            transport.send(call)
        assert isinstance(exc_info.value, NetworkError)
        assert isinstance(exc_info.value, CloudThinkerError)
        assert exc_info.value.timed_out is True
        assert exc_info.value.unknown_outcome is True
    assert sync_net_hits == 1

    # Sync: 503 unknown outcome does not retry.
    sync_503_hits = 0

    def sync_503(_request: httpx.Request) -> httpx.Response:
        nonlocal sync_503_hits
        sync_503_hits += 1
        return _json_response(
            503,
            {
                "error": {
                    "code": "dependency_unavailable",
                    "category": "dependency_unavailable",
                    "message": "outcome unknown",
                    "outcome": "unknown",
                    "retryable": True,
                }
            },
        )

    with httpx.Client(transport=httpx.MockTransport(sync_503)) as http:
        transport = SyncTransport(http, base, auth, retries=3)
        call = build_call(
            "POST",
            "/v1/workspaces/{workspace_id}/connections/writes/exec-1/resume",
            {"workspace_id": "ws-1"},
            retry_policy=RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
        )
        with pytest.raises(InternalServerError) as api_exc:
            transport.send(call)
        assert isinstance(api_exc.value, ApiError)
        assert api_exc.value.has_unknown_outcome() is True
    assert sync_503_hits == 1

    # Async: 503 unknown outcome and network error do not retry.
    async_hits = 0

    async def async_503(_request: httpx.Request) -> httpx.Response:
        nonlocal async_hits
        async_hits += 1
        return _json_response(
            503,
            {
                "error": {
                    "code": "dependency_unavailable",
                    "category": "dependency_unavailable",
                    "message": "outcome unknown",
                    "outcome": "unknown",
                    "retryable": True,
                }
            },
        )

    async def run_async() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(async_503)) as http:
            transport = AsyncTransport(http, base, auth, retries=3)
            call = build_call(
                "POST",
                "/v1/workspaces/{workspace_id}/connections/writes/exec-1/resume",
                {"workspace_id": "ws-1"},
                retry_policy=RetryPolicy.NO_AUTO_RETRY_UNKNOWN,
            )
            with pytest.raises(InternalServerError) as api_exc:
                await transport.send(call)
            assert api_exc.value.has_unknown_outcome() is True

    asyncio.run(run_async())
    assert async_hits == 1


def test_surface_profile_headers_and_confirm_hooks() -> None:
    hits = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal hits
        hits += 1
        assert request.headers[SURFACE_HEADER] == "desktop"
        assert "surface=desktop" in request.headers["User-Agent"]
        assert "CloudThinkerDesktop/1.2.3" in request.headers["User-Agent"]
        return _json_response(202, _execution_payload(_EXEC_W1, "awaiting_approval"))

    allow_calls = 0

    def allow_hook(req: ConfirmRequest) -> ConfirmDecision:
        nonlocal allow_calls
        allow_calls += 1
        assert req.surface == "desktop"
        return "allow"

    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            surface=SurfaceProfile(
                surface="desktop",
                app_name="CloudThinkerDesktop",
                app_version="1.2.3",
                confirm=allow_hook,
            ),
            http=http,
        ) as ct:
            res = ct.connections.writes.create(
                models.ConnectionWriteCreate(
                    targets=["pg-main"],
                    script="UPDATE t SET a = 1",
                    reasoning="fix",
                )
            )
            assert res.status == "awaiting_approval"
    assert hits == 1
    assert allow_calls == 1

    deny_calls = 0

    def deny_hook(req: ConfirmRequest) -> ConfirmDecision:
        nonlocal deny_calls
        deny_calls += 1
        assert req.surface == "mobile"
        return "deny"

    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            surface=SurfaceProfile(
                surface="mobile",
                confirm=deny_hook,
            ),
            http=http,
        ) as ct:
            with pytest.raises(ConfirmationDeclinedError) as declined:
                ct.connections.writes.create(
                    models.ConnectionWriteCreate(
                        targets=["pg-main"],
                        script="UPDATE t SET a = 1",
                        reasoning="fix",
                    )
                )
            assert isinstance(declined.value, CloudThinkerError)
    assert deny_calls == 1
    assert hits == 1


def test_async_surface_confirm_deny_and_connections_ops() -> None:
    hits: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        hits.append(f"{request.method} {request.url.path}")
        assert request.headers[SURFACE_HEADER] == "cli"
        path = request.url.path
        if path.endswith("/connections/targets"):
            return _json_response(
                200,
                {
                    "items": [
                        {
                            "connection_id": _CONN_ID,
                            "prefix": "pg-main",
                            "alias": "main",
                            "execution_method": "direct",
                            "read_enabled": True,
                            "write_enabled": True,
                            "read_only": False,
                            "status": "connected",
                        }
                    ]
                },
            )
        if path.endswith("/connections/reads"):
            return _json_response(200, _execution_payload(_EXEC_R1, "succeeded"))
        if path.endswith(f"/connections/executions/{_EXEC_R1}"):
            assert request.url.params.get("since") == "42"
            return _json_response(200, _execution_payload(_EXEC_R1, "running", next_cursor=84))
        if path.endswith(f"/connections/executions/{_EXEC_R1}/cancel"):
            return _json_response(200, _execution_payload(_EXEC_R1, "cancelled"))
        if path.endswith("/connections/writes"):
            return _json_response(202, _execution_payload(_EXEC_W1, "awaiting_approval"))
        if path.endswith(f"/connections/writes/{_EXEC_W1}/resume"):
            body = json.loads(request.content.decode())
            assert body["payload_digest"] == "sha256:def"
            return _json_response(200, _execution_payload(_EXEC_W1, "succeeded"))
        return _json_response(404, {"error": {"code": "not_found", "message": "missing"}})

    async def run() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            async with AsyncCloudThinker(
                url="https://app.cloudthinker.io/api/public",
                workspace="ws-1",
                token="ct_sat_abc",
                surface="cli",
                http=http,
            ) as ct:
                targets = await ct.connections.targets.list()
                assert targets.items[0].prefix == "pg-main"
                read_exec = await ct.connections.reads.create(
                    models.ConnectionReadCreate(targets=["pg-main"], script="SELECT 1")
                )
                assert read_exec.id == UUID(_EXEC_R1)
                polled = await ct.connections.executions.get(_EXEC_R1, since=42)
                assert polled.next_cursor == 84
                cancelled = await ct.connections.executions.cancel(_EXEC_R1)
                assert cancelled.status == "cancelled"
                write_exec = await ct.connections.writes.create(
                    models.ConnectionWriteCreate(
                        targets=["pg-main"],
                        script="INSERT INTO t VALUES (1)",
                        reasoning="seed",
                    )
                )
                assert write_exec.status == "awaiting_approval"
                resumed = await ct.connections.writes.resume(
                    _EXEC_W1,
                    models.ConnectionWriteResume(payload_digest="sha256:def"),
                )
                assert resumed.status == "succeeded"

    asyncio.run(run())
    assert len(hits) == 6


def test_wait_for_execution_sync_and_async() -> None:
    for state in (
        "awaiting_approval",
        "denied",
        "declined",
        "expired",
        "outcome_unknown",
        "succeeded",
        "failed",
        "cancelled",
    ):
        assert is_terminal_execution_state(state) is True
    assert is_terminal_execution_state("running") is False

    seen: list[str | None] = []

    def fetch_sync(cursor: str | None) -> ExecutionPollSnapshot[int]:
        seen.append(cursor)
        if cursor is None:
            return ExecutionPollSnapshot(state="running", cursor="c1", payload=1)
        return ExecutionPollSnapshot(state="awaiting_approval", cursor="c2", payload=2)

    cfg = ExecutionWaitConfig(initial_interval=0.005, max_interval=0.01, timeout=2.0)
    sync_res = wait_for_execution(fetch_sync, cfg)
    assert seen == [None, "c1"]
    assert sync_res.stop_reason == "terminal"
    assert sync_res.final_update is not None
    assert sync_res.final_update.state == "awaiting_approval"

    cancel_evt = threading.Event()
    cancel_evt.set()
    sync_cancel_calls = 0

    def fetch_sync_cancelled(_c: str | None) -> ExecutionPollSnapshot[int]:
        nonlocal sync_cancel_calls
        sync_cancel_calls += 1
        return ExecutionPollSnapshot(state="running", payload=0)

    sync_cancelled = wait_for_execution(
        fetch_sync_cancelled,
        cfg,
        cancel=cancel_evt,
    )
    assert sync_cancelled.stop_reason == "cancelled"
    assert sync_cancelled.final_update is None
    assert sync_cancel_calls == 0

    async def run_async() -> None:
        async_cancel_calls = 0

        async def fetch_async(cursor: str | None) -> ExecutionPollSnapshot[int]:
            if cursor is None:
                return ExecutionPollSnapshot(state="queued", cursor="a1", payload=1)
            return ExecutionPollSnapshot(state="outcome_unknown", cursor="a2", payload=2)

        async def fetch_async_cancelled(_cursor: str | None) -> ExecutionPollSnapshot[int]:
            nonlocal async_cancel_calls
            async_cancel_calls += 1
            return ExecutionPollSnapshot(state="running", payload=0)

        async_res = await async_wait_for_execution(fetch_async, cfg)
        assert async_res.stop_reason == "terminal"
        assert async_res.final_update is not None
        assert async_res.final_update.state == "outcome_unknown"

        evt = asyncio.Event()
        evt.set()
        async_cancelled = await async_wait_for_execution(
            fetch_async_cancelled,
            cfg,
            cancel=evt,
        )
        assert async_cancelled.stop_reason == "cancelled"
        assert async_cancelled.final_update is None
        assert async_cancel_calls == 0

    asyncio.run(run_async())


def test_async_page_iteration_and_iter_pages() -> None:
    def make_response(request: httpx.Request) -> httpx.Response:
        cursor = request.url.params.get("cursor")
        if cursor is None:
            return _json_response(
                200,
                {"items": [{"id": "a"}, {"id": "b"}], "next_cursor": "p2"},
                headers={"X-Request-ID": "req-1"},
            )
        if cursor == "p2":
            return _json_response(
                200,
                {"items": [{"id": "c"}], "next_cursor": None},
                headers={"X-Request-ID": "req-2"},
            )
        return _json_response(404, {"error": {"code": "not_found", "message": "bad cursor"}})

    base = httpx.URL("https://app.cloudthinker.io/api/public")
    auth = TokenSource("ct_sat_abc", None, base)

    # Sync Page: has_next_page, iter_pages, and __iter__
    with httpx.Client(transport=httpx.MockTransport(make_response)) as http:
        core = SyncCore(SyncTransport(http, base, auth, retries=0), "ws-1")
        page = core.page(_DummyPage, build_call("GET", "/v1/workspaces/{workspace_id}/items", {}))
        assert page.has_next_page() is True
        pages = list(page.iter_pages())
        assert len(pages) == 2
        assert pages[0].has_next_page() is True
        assert pages[1].has_next_page() is False
        assert [item.id for item in page] == ["a", "b", "c"]

    # AsyncPage: async for item in page, iter_pages(), has_next_page(), and Pager.iter_pages()
    async def run_async() -> None:
        async def async_handler(request: httpx.Request) -> httpx.Response:
            return make_response(request)

        async with httpx.AsyncClient(transport=httpx.MockTransport(async_handler)) as http:
            core = AsyncCore(AsyncTransport(http, base, auth, retries=0), "ws-1")
            pager = core.page(
                _DummyPage,
                build_call("GET", "/v1/workspaces/{workspace_id}/items", {}),
            )
            first_page = await pager
            assert first_page.has_next_page() is True

            items_from_page = [item.id async for item in first_page]
            assert items_from_page == ["a", "b", "c"]

            page_counts = [(len(p.items), p.has_next_page()) async for p in first_page.iter_pages()]
            assert page_counts == [(2, True), (1, False)]

            pager_counts = [len(p.items) async for p in pager.iter_pages()]
            assert pager_counts == [2, 1]

    asyncio.run(run_async())


def test_typed_status_error_subclasses_and_headers() -> None:
    assert Error is CloudThinkerError
    cases: list[tuple[int, type[ApiError]]] = [
        (400, BadRequestError),
        (401, AuthenticationError),
        (403, PermissionDeniedError),
        (404, NotFoundError),
        (409, ConflictError),
        (422, UnprocessableEntityError),
        (429, RateLimitError),
        (500, InternalServerError),
        (503, InternalServerError),
    ]
    base = httpx.URL("https://app.cloudthinker.io/api/public")
    auth = TokenSource("ct_sat_abc", None, base)

    for status, expected_cls in cases:

        def handler(_request: httpx.Request, status_code: int = status) -> httpx.Response:
            return _json_response(
                status_code,
                {
                    "error": {
                        "code": f"err_{status_code}",
                        "message": f"failed {status_code}",
                        "retryable": False,
                    }
                },
                headers={
                    "X-Request-ID": f"req-{status_code}",
                    "X-Custom-Trace": "trace-xyz",
                    "Retry-After": "12",
                },
            )

        with httpx.Client(transport=httpx.MockTransport(handler)) as http:
            transport = SyncTransport(http, base, auth, retries=0)
            with pytest.raises(expected_cls) as exc_info:
                transport.send(build_call("GET", "/v1/token", {}))
            err = exc_info.value
            assert isinstance(err, ApiError)
            assert isinstance(err, CloudThinkerError)
            assert err.status == status
            assert err.request_id == f"req-{status}"
            assert err.headers["x-request-id"] == f"req-{status}"
            assert err.headers["X-Request-ID"] == f"req-{status}"
            assert err.headers.get("X-Custom-Trace") == "trace-xyz"
            assert "X-Custom-Trace" in err.headers
            assert "x-custom-trace" in err.headers
            assert all(key == key.lower() for key in err.headers)


def test_lazy_async_lock_for_sync_oauth_without_event_loop() -> None:
    def worker() -> None:
        # Fresh thread has no running or default event loop.
        oauth = OAuth(
            access="ct_oat_sync_token",
            refresh="ct_ort_sync_refresh",
            client="cli-test",
            expires=time.time() + 3600,
        )
        base = httpx.URL("https://app.cloudthinker.io/api/public")
        source = TokenSource(None, oauth, base)
        assert source._async_lock is None
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            oauth=oauth,
        ):
            pass

    with ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(worker).result()


def test_default_headers_float_timeout_204_scoped_validation_and_version() -> None:
    assert isinstance(__version__, str)
    assert len(__version__) > 0

    seen_headers: list[httpx.Headers] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_headers.append(request.headers)
        if request.url.path.endswith("/no-content"):
            return httpx.Response(204, headers={"X-Request-ID": "req-204"})
        return _json_response(200, {"items": []})

    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            timeout=15.5,
            default_headers={"X-Client-Default": "one", "X-Override": "from-client"},
            http=http,
        ) as ct:
            ct.connections.targets.list()

            # Eager workspace validation matches TS behavior.
            for bad in ("", ".", "..", "a/b", "a\\b"):
                with pytest.raises(ConfigError):
                    ct.workspace(bad)

        # Direct SyncCore test for extra_headers override, per-call float timeout, and 204 body.
        base = httpx.URL("https://app.cloudthinker.io/api/public")
        auth = TokenSource("ct_sat_abc", None, base)
        transport = SyncTransport(
            http,
            base,
            auth,
            retries=0,
            default_headers={"X-Client-Default": "one", "X-Override": "from-client"},
        )
        core = SyncCore(transport, "ws-1")
        empty_model = core.request(
            Model,
            build_call(
                "DELETE",
                "/v1/workspaces/{workspace_id}/no-content",
                {},
                timeout=5.0,
                extra_headers={"X-Override": "from-call", "X-Per-Call": "yes"},
            ),
        )
        assert empty_model.meta is not None
        assert empty_model.meta.status == 204
        assert empty_model.meta.request_id == "req-204"

        none_result = core.request(
            None,
            build_call("DELETE", "/v1/workspaces/{workspace_id}/no-content", {}),
        )
        assert none_result is None

    assert seen_headers[0]["X-Client-Default"] == "one"
    assert seen_headers[0]["X-Override"] == "from-client"
    assert seen_headers[1]["X-Client-Default"] == "one"
    assert seen_headers[1]["X-Override"] == "from-call"
    assert seen_headers[1]["X-Per-Call"] == "yes"

    # Float timeout creates valid httpx.Client timeout; non-positive timeout raises ConfigError.
    with CloudThinker(
        url="https://app.cloudthinker.io/api/public",
        token="ct_sat_abc",
        timeout=12.5,
    ) as ct_float:
        assert ct_float._http.timeout == httpx.Timeout(12.5)

    with pytest.raises(ConfigError):
        CloudThinker(url="https://app.cloudthinker.io/api/public", token="ct_sat_abc", timeout=0.0)
    with pytest.raises(ConfigError):
        CloudThinker(url="https://app.cloudthinker.io/api/public", token="ct_sat_abc", timeout=-1.0)


@pytest.mark.parametrize("use_async", [False, True])
def test_execution_cursor_never_regresses(use_async: bool) -> None:
    replies = ["9", "10", "09", None, "11", "1"]
    seen: list[str | None] = []
    updates: list[str | None] = []
    config = ExecutionWaitConfig(initial_interval=0, max_polls=len(replies))

    def fetch(cursor: str | None) -> ExecutionPollSnapshot[int]:
        seen.append(cursor)
        state = "succeeded" if len(seen) == len(replies) else "running"
        return ExecutionPollSnapshot(state=state, cursor=replies[len(seen) - 1], payload=len(seen))

    async def async_fetch(cursor: str | None) -> ExecutionPollSnapshot[int]:
        return fetch(cursor)

    if use_async:
        result = asyncio.run(
            async_wait_for_execution(
                async_fetch, config, on_update=lambda u: updates.append(u.cursor)
            )
        )
    else:
        result = wait_for_execution(fetch, config, on_update=lambda u: updates.append(u.cursor))
    assert seen == [None, "9", "10", "10", "10", "11"]
    assert updates == ["9", "10", "10", "10", "11", "11"]
    assert result.stop_reason == "terminal"
    assert result.final_update is not None and result.final_update.cursor == "11"


@pytest.mark.parametrize("asynchronous", [False, True])
def test_execution_deadline_prevents_a_late_poll(asynchronous: bool) -> None:
    seen: list[str | None] = []
    config = ExecutionWaitConfig(timeout=0.025, initial_interval=1.0)

    def fetch(cursor: str | None) -> ExecutionPollSnapshot[int]:
        seen.append(cursor)
        state = "running" if cursor is None else "succeeded"
        return ExecutionPollSnapshot(state=state, cursor="17", payload=len(seen))

    async def fetch_async(cursor: str | None) -> ExecutionPollSnapshot[int]:
        return fetch(cursor)

    result = (
        asyncio.run(async_wait_for_execution(fetch_async, config))
        if asynchronous
        else wait_for_execution(fetch, config)
    )
    assert result.stop_reason == "timed_out"
    assert seen == [None]
    assert result.final_update is not None
    assert result.final_update.cursor == "17"


@pytest.mark.parametrize(
    "config",
    [
        ExecutionWaitConfig(timeout=float("nan")),
        ExecutionWaitConfig(timeout=float("inf")),
        ExecutionWaitConfig(timeout=float("-inf")),
        ExecutionWaitConfig(timeout=-1.0),
        ExecutionWaitConfig(timeout=0.0),
        ExecutionWaitConfig(initial_interval=float("nan")),
        ExecutionWaitConfig(initial_interval=-0.1),
        ExecutionWaitConfig(max_interval=float("inf")),
        ExecutionWaitConfig(max_interval=-1.0),
        ExecutionWaitConfig(poll_timeout=float("nan")),
        ExecutionWaitConfig(poll_timeout=0.0),
        ExecutionWaitConfig(poll_timeout=-1.0),
        ExecutionWaitConfig(max_polls=-1),
    ],
)
@pytest.mark.parametrize("asynchronous", [False, True])
def test_execution_wait_config_validation_raises_config_error(
    config: ExecutionWaitConfig, asynchronous: bool
) -> None:
    called = False

    def fetch(_cursor: str | None) -> ExecutionPollSnapshot[int]:
        nonlocal called
        called = True
        return ExecutionPollSnapshot(state="succeeded", payload=1)

    async def fetch_async(cursor: str | None) -> ExecutionPollSnapshot[int]:
        return fetch(cursor)

    with pytest.raises(ConfigError):
        if asynchronous:
            asyncio.run(async_wait_for_execution(fetch_async, config))
        else:
            wait_for_execution(fetch, config)
    assert called is False


def test_writes_default_no_auto_retry_and_write_timeouts_never_retry() -> None:
    create_hits = 0
    resume_hits = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal create_hits, resume_hits
        if request.url.path.endswith("/connections/writes"):
            create_hits += 1
            return _json_response(
                503,
                {
                    "error": {
                        "code": "dependency_unavailable",
                        "category": "dependency_unavailable",
                        "message": "unknown write outcome",
                        "outcome": "unknown",
                        "retryable": True,
                    }
                },
            )
        if request.url.path.endswith(f"/connections/writes/{_EXEC_W1}/resume"):
            resume_hits += 1
            if resume_hits == 1:
                return _json_response(
                    503,
                    {
                        "error": {
                            "code": "dependency_unavailable",
                            "category": "dependency_unavailable",
                            "message": "unknown resume outcome",
                            "outcome": "unknown",
                            "retryable": True,
                        }
                    },
                )
            return _json_response(200, _execution_payload(_EXEC_W1, "succeeded"))
        raise httpx.ReadTimeout("write timed out")

    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            retries=3,
            http=http,
        ) as ct:
            # Default retry_policy on writes.create refuses retry on unknown outcome.
            with pytest.raises(InternalServerError) as create_exc:
                ct.connections.writes.create(
                    models.ConnectionWriteCreate(
                        targets=["pg-main"],
                        script="UPDATE t SET a = 1",
                        reasoning="audit",
                    )
                )
            assert create_exc.value.has_unknown_outcome() is True
            assert create_hits == 1

            # Default retry_policy on writes.resume refuses retry on unknown outcome.
            with pytest.raises(InternalServerError) as resume_exc:
                ct.connections.writes.resume(_EXEC_W1)
            assert resume_exc.value.has_unknown_outcome() is True
            assert resume_hits == 1

            # Explicit RetryPolicy.STANDARD override allows retry on writes.resume.
            resume_hits = 0
            resumed = ct.connections.writes.resume(_EXEC_W1, retry_policy=RetryPolicy.STANDARD)
            assert resumed.status == "succeeded"
            assert resume_hits == 2

    # Even under RetryPolicy.STANDARD, write client timeouts must NEVER auto-retry.
    timeout_hits = 0

    def timeout_handler(_request: httpx.Request) -> httpx.Response:
        nonlocal timeout_hits
        timeout_hits += 1
        raise httpx.ReadTimeout("client timeout")

    with httpx.Client(transport=httpx.MockTransport(timeout_handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            retries=3,
            http=http,
        ) as ct:
            with pytest.raises(APITimeoutError) as timeout_exc:
                ct.connections.reads.create(
                    models.ConnectionReadCreate(targets=["pg-main"], script="SELECT 1"),
                    retry_policy=RetryPolicy.STANDARD,
                )
            assert timeout_exc.value.unknown_outcome is True
            assert timeout_hits == 1


def test_approved_is_terminal_and_connection_timeout_floor_applied() -> None:
    assert is_terminal_execution_state("approved") is True
    assert is_terminal_execution_state("APPROVED") is True
    res = wait_for_execution(
        lambda _c: ExecutionPollSnapshot(state="approved", cursor="9", payload="ok"),
        ExecutionWaitConfig(initial_interval=0.005, timeout=2.0),
    )
    assert res.stop_reason == "terminal"
    assert res.final_update is not None
    assert res.final_update.state == "approved"
    assert res.final_update.cursor == "9"

    captured_timeouts: list[dict[str, float | None]] = []

    def capture_timeout(request: httpx.Request) -> httpx.Response:
        ext = request.extensions.get("timeout")
        assert isinstance(ext, dict)
        captured_timeouts.append(ext)
        return _json_response(200, _execution_payload(_EXEC_W1, "succeeded"))

    with httpx.Client(
        transport=httpx.MockTransport(capture_timeout),
        timeout=httpx.Timeout(60.0, connect=10.0),
    ) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            retries=0,
            http=http,
        ) as ct:
            # Sync read with default timeout (120s) -> floor 150s.
            ct.connections.reads.create(
                models.ConnectionReadCreate(targets=["pg-main"], script="SELECT 1")
            )
            # Sync write with custom body timeout (240s) -> floor 270s.
            ct.connections.writes.create(
                models.ConnectionWriteCreate(
                    targets=["pg-main"],
                    script="UPDATE t SET a = 1",
                    reasoning="long write",
                    timeout=240,
                )
            )
            # writes.resume -> floor 150s.
            ct.connections.writes.resume(_EXEC_W1)
            # Background read -> no floor, stays at client 60s.
            ct.connections.reads.create(
                models.ConnectionReadCreate(
                    targets=["pg-main"],
                    script="SELECT 1",
                    run_in_background=True,
                )
            )
            # Explicit per-request timeout overrides floor.
            ct.connections.writes.resume(_EXEC_W1, timeout=15.0)

    assert captured_timeouts[0]["read"] == 150.0
    assert captured_timeouts[1]["read"] == 270.0
    assert captured_timeouts[2]["read"] == 150.0
    assert captured_timeouts[3]["read"] == 60.0
    assert captured_timeouts[4]["read"] == 15.0


def test_confirm_handler_fail_closed_and_canonical_operation_id() -> None:
    network_hits = 0

    def handler(_request: httpx.Request) -> httpx.Response:
        nonlocal network_hits
        network_hits += 1
        return _json_response(202, _execution_payload(_EXEC_W1, "awaiting_approval"))

    seen_ops: list[str] = []

    def bad_confirm(req: ConfirmRequest) -> ConfirmDecision:
        seen_ops.append(req.operation)
        return "unexpected"  # type: ignore[return-value]

    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        with CloudThinker(
            url="https://app.cloudthinker.io/api/public",
            workspace="ws-1",
            token="ct_sat_abc",
            surface=SurfaceProfile(surface="desktop", confirm=bad_confirm),
            http=http,
        ) as ct:
            with pytest.raises(ConfirmationDeclinedError) as declined:
                ct.connections.writes.create(
                    models.ConnectionWriteCreate(
                        targets=["pg-main"],
                        script="DELETE FROM t",
                        reasoning="fail-closed check",
                    )
                )
            assert declined.value.operation == "connections.writes.create"
    assert network_hits == 0
    assert seen_ops == ["connections.writes.create"]

    async def bad_async_confirm(req: ConfirmRequest) -> ConfirmDecision:
        seen_ops.append(req.operation)
        return ""  # type: ignore[return-value]

    async def run_async() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            async with AsyncCloudThinker(
                url="https://app.cloudthinker.io/api/public",
                workspace="ws-1",
                token="ct_sat_abc",
                surface=SurfaceProfile(surface="desktop", confirm=bad_async_confirm),
                http=http,
            ) as ct:
                with pytest.raises(ConfirmationDeclinedError) as declined:
                    await ct.connections.writes.create(
                        models.ConnectionWriteCreate(
                            targets=["pg-main"],
                            script="DELETE FROM t",
                            reasoning="async fail-closed check",
                        )
                    )
                assert declined.value.operation == "connections.writes.create"

    asyncio.run(run_async())
    assert network_hits == 0
    assert seen_ops == ["connections.writes.create", "connections.writes.create"]


def test_wait_for_execution_caps_poll_timeout_cancels_in_flight_and_preserves_progress() -> None:
    seen_budgets: list[float] = []

    def fetch_with_budget(cursor: str | None, timeout: float) -> ExecutionPollSnapshot[int]:
        seen_budgets.append(timeout)
        if cursor is None:
            return ExecutionPollSnapshot(state="running", cursor="10", payload=1)
        raise NetworkError("transient poll failure")

    with pytest.raises(ExecutionPollError) as poll_exc:
        wait_for_execution(
            fetch_with_budget,
            ExecutionWaitConfig(
                initial_interval=0.005,
                timeout=0.5,
                poll_timeout=0.1,
            ),
        )
    assert poll_exc.value.poll == 2
    assert poll_exc.value.cursor == "10"
    assert poll_exc.value.last_update is not None
    assert poll_exc.value.last_update.cursor == "10"
    assert isinstance(poll_exc.value.cause, NetworkError)
    assert all(0 < budget <= 0.1 for budget in seen_budgets)

    resumed = wait_for_execution(
        lambda c: (
            ExecutionPollSnapshot(state="succeeded", cursor="12", payload=2)
            if c == "10"
            else ExecutionPollSnapshot(state="failed", cursor=c, payload=0)
        ),
        ExecutionWaitConfig(initial_interval=0.005, timeout=1.0, initial_cursor="10"),
    )
    assert resumed.stop_reason == "terminal"
    assert resumed.final_update is not None
    assert resumed.final_update.state == "succeeded"
    assert resumed.final_update.cursor == "12"

    # Async in-flight cancel and deadline timeout stop promptly.
    async def run_async() -> None:
        async def hang(_cursor: str | None, _timeout: float) -> ExecutionPollSnapshot[int]:
            await asyncio.sleep(5.0)
            return ExecutionPollSnapshot(state="succeeded", payload=1)

        t0 = time.monotonic()
        timed_out = await async_wait_for_execution(
            hang,
            ExecutionWaitConfig(initial_interval=0.005, timeout=0.05),
        )
        assert timed_out.stop_reason == "timed_out"
        assert time.monotonic() - t0 < 0.5

        cancel_evt = asyncio.Event()

        async def trigger_cancel() -> None:
            await asyncio.sleep(0.025)
            cancel_evt.set()

        t1 = time.monotonic()
        trigger = asyncio.create_task(trigger_cancel())
        cancelled = await async_wait_for_execution(
            hang,
            ExecutionWaitConfig(initial_interval=0.005, timeout=5.0),
            cancel=cancel_evt,
        )
        await trigger
        assert cancelled.stop_reason == "cancelled"
        assert time.monotonic() - t1 < 0.5

    asyncio.run(run_async())


def test_async_wait_for_execution_outer_cancel_and_race_cleanup() -> None:
    async def run_outer_cancel() -> None:
        started = asyncio.Event()
        fetch_cancelled = False

        async def slow_fetch(_cursor: str | None) -> ExecutionPollSnapshot[int]:
            nonlocal fetch_cancelled
            started.set()
            try:
                await asyncio.sleep(60.0)
            except asyncio.CancelledError:
                fetch_cancelled = True
                raise
            return ExecutionPollSnapshot(state="succeeded", payload=1)

        cancel_evt = asyncio.Event()
        wait_task = asyncio.create_task(
            async_wait_for_execution(
                slow_fetch,
                ExecutionWaitConfig(timeout=10.0),
                cancel=cancel_evt,
            )
        )
        await started.wait()
        wait_task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await wait_task

        assert fetch_cancelled is True
        current = asyncio.current_task()
        pending = [t for t in asyncio.all_tasks() if t is not current]
        assert pending == []

    async def run_cancel_and_fetch_error_race() -> None:
        loop = asyncio.get_running_loop()
        loop_exceptions: list[dict[str, object]] = []
        previous_handler = loop.get_exception_handler()
        loop.set_exception_handler(lambda _loop, context: loop_exceptions.append(dict(context)))
        try:
            gate = asyncio.Event()
            cancel_evt = asyncio.Event()
            fetch_started = asyncio.Event()
            fetch_failed = False

            async def failing_fetch(_cursor: str | None) -> ExecutionPollSnapshot[int]:
                nonlocal fetch_failed
                fetch_started.set()
                await gate.wait()
                fetch_failed = True
                raise RuntimeError("boom during cancel race")

            wait_task = asyncio.create_task(
                async_wait_for_execution(
                    failing_fetch,
                    ExecutionWaitConfig(timeout=10.0),
                    cancel=cancel_evt,
                )
            )
            await fetch_started.wait()
            # Trigger both cancel_evt and fetch failure in the same event loop tick.
            cancel_evt.set()
            gate.set()

            result = await wait_task
            assert result.stop_reason == "cancelled"
            assert fetch_failed is True

            gc.collect()
            await asyncio.sleep(0)
            assert loop_exceptions == []
        finally:
            loop.set_exception_handler(previous_handler)

    asyncio.run(run_outer_cancel())
    asyncio.run(run_cancel_and_fetch_error_race())
