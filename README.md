# CloudThinker Python SDK

The official Python client for the CloudThinker public API. Built with `httpx` and Pydantic v2, it provides both synchronous and asynchronous clients, strict PEP 561 typing, automatic pagination, surface-aware write confirmation hooks, and typed HTTP errors.

## Installation

```bash
pip install cloudthinker
```

With [uv](https://docs.astral.sh/uv/):

```bash
uv add cloudthinker
```

## Requirements & Compatibility

- **Python:** 3.10, 3.11, 3.12, 3.13, and 3.14.
- **Sync & Async clients:** First-class synchronous (`CloudThinker`) and asynchronous (`AsyncCloudThinker`) clients with resource-safe `with` and `async with` context managers.
- **Strict typing:** Ships with a PEP 561 `py.typed` marker and frozen Pydantic v2 models checked under `mypy --strict` and Pyright strict mode.
- **Security defaults:** Enforces HTTPS for all remote endpoints (plain HTTP is allowed only for `localhost`, `*.localhost`, `127.0.0.1`, and `::1`), rejects embedded URL credentials/queries/fragments, and disables automatic redirects.

## Configuration

Set credentials and defaults through environment variables or pass them explicitly to the client constructor:

| Variable | Description |
| --- | --- |
| `CLOUDTHINKER_TOKEN` | Workspace API token (`ct_sat_`), workload identity (`ct_wit_`), personal (`ct_pat_`), or OAuth (`ct_oat_`) access token. |
| `CLOUDTHINKER_URL` | API base URL (defaults to `https://app.cloudthinker.io/api/public`). |
| `CLOUDTHINKER_WORKSPACE` | Default workspace UUID used for workspace-scoped operations. |

You can also scope individual calls to another workspace at any time with `client.workspace("<workspace-id>")`.

## Quickstart

### Synchronous

```python
from cloudthinker import CloudThinker

with CloudThinker() as client:
    token = client.token.get()
    page = client.review.reviews.list(limit=5)

    print(f"Allowed workspaces: {len(token.workspace_ids)}")
    print(f"Reviews on page: {len(page.items)}")
    print(f"Request ID: {page.meta.request_id}")
```

### Asynchronous

```python
import asyncio
from cloudthinker import AsyncCloudThinker


async def main() -> None:
    async with AsyncCloudThinker() as client:
        token = await client.token.get()
        page = await client.review.reviews.list(limit=5)

        print(f"Allowed workspaces: {len(token.workspace_ids)}")
        print(f"Reviews on page: {len(page.items)}")
        print(f"Request ID: {page.meta.request_id}")


asyncio.run(main())
```

## Direct Connection Execution

Run read-only or approval-gated write commands directly against configured workspace Connections and poll for completion with `wait_for_execution` / `async_wait_for_execution`.

### Direct Read

```python
from cloudthinker import (
    CloudThinker,
    ExecutionPollSnapshot,
    ExecutionWaitConfig,
    models,
    wait_for_execution,
)

with CloudThinker() as client:
    targets = client.connections.targets.list()
    target = next(item for item in targets.items if item.read_enabled)

    execution = client.connections.reads.create(
        models.ConnectionReadCreate(
            targets=[target.prefix],
            script="SELECT 1",
            timeout=60,
        )
    )

    if execution.status == "running":
        def poll(cursor: str | None) -> ExecutionPollSnapshot[models.ConnectionExecution]:
            current = client.connections.executions.get(
                str(execution.id),
                since=int(cursor) if cursor is not None else 0,
            )
            next_cursor = str(current.next_cursor) if current.next_cursor is not None else None
            return ExecutionPollSnapshot(
                state=current.status,
                cursor=next_cursor,
                payload=current,
                meta=current.meta,
            )

        result = wait_for_execution(poll, ExecutionWaitConfig(timeout=120.0))
        if result.final_update is not None:
            execution = result.final_update.payload

    print(execution.status, execution.return_code)
```

### Approval-Gated Write

Writes run when workspace policy and role permissions permit them, or pause in `awaiting_approval` until approved and resumed with the verified payload digest:

```python
from cloudthinker import CloudThinker, models

with CloudThinker() as client:
    write_exec = client.connections.writes.create(
        models.ConnectionWriteCreate(
            targets=["pg-main"],
            script="DELETE FROM temp_jobs WHERE expired_at < NOW()",
            reasoning="Clear expired temporary jobs",
        )
    )

    if write_exec.status == "awaiting_approval":
        # After approval is granted, resume with the execution payload digest:
        resumed = client.connections.writes.resume(
            str(write_exec.id),
            models.ConnectionWriteResume(payload_digest="sha256:..."),
        )
        print(resumed.status)
```

## Pagination

List endpoints return a `Page[T]` (sync) or an awaitable, async-iterable `Pager[T]` (async). Both `Page` and `AsyncPage` expose `items`, `cursor`, `meta`, `has_next_page()`, `next()`, and `iter_pages()`.

### Synchronous Pagination

```python
from cloudthinker import CloudThinker

with CloudThinker() as client:
    # Iterate across every item across all pages
    for review in client.review.reviews.list(limit=50):
        print(review.id)

    # Or iterate page by page
    first_page = client.review.reviews.list(limit=50)
    for page in first_page.iter_pages():
        print(len(page.items), page.has_next_page())
```

### Asynchronous Pagination

```python
import asyncio
from cloudthinker import AsyncCloudThinker


async def main() -> None:
    async with AsyncCloudThinker() as client:
        # Iterate directly over the pager
        async for review in client.review.reviews.list(limit=50):
            print(review.id)

        # Or inspect the first AsyncPage and continue iterating
        page = await client.review.reviews.list(limit=50)
        async for review in page:
            print(review.id)

        # Or traverse AsyncPage objects explicitly
        async for p in page.iter_pages():
            print(len(p.items), p.has_next_page())


asyncio.run(main())
```

## Surface Profiles & Confirmation Hook

Identify your application surface (`api`, `cli`, `mcp`, `desktop`, `cicd`, `embed`, `mobile`) and optionally intercept write requests before they leave the process:

```python
from cloudthinker import (
    CloudThinker,
    ConfirmDecision,
    ConfirmRequest,
    ConfirmationDeclinedError,
    SurfaceProfile,
    models,
)


def confirm_write(req: ConfirmRequest) -> ConfirmDecision:
    print(f"Confirm {req.operation} on {req.path}?")
    return "allow"


surface = SurfaceProfile(
    surface="cli",
    app_name="ops-tool",
    app_version="1.4.0",
    confirm=confirm_write,
)

with CloudThinker(surface=surface) as client:
    try:
        client.connections.writes.create(
            models.ConnectionWriteCreate(
                targets=["pg-main"],
                script="VACUUM ANALYZE events",
                reasoning="Refresh planner statistics",
            )
        )
    except ConfirmationDeclinedError as err:
        print(f"Blocked locally: {err.operation}")
```

`AsyncCloudThinker` accepts both synchronous and `async def` confirmation hooks.

## Timeouts, Retries & Idempotency

- **Timeouts:** Defaults to `httpx.Timeout(60.0, connect=10.0)`. Pass a `float` (seconds) or `httpx.Timeout` to `CloudThinker(timeout=...)` / `AsyncCloudThinker(timeout=...)`.
- **Custom Headers:** Pass `default_headers={"X-Trace-ID": "..."}` to include headers on every request from a client instance.
- **Retries:** Automatic retries (`retries=2` by default) cover `429` and transient `502`/`503`/`504` responses, honoring `Retry-After` and `RateLimit-Reset` headers (capped at 60s) with jittered exponential backoff. Side-effecting endpoints configured with `RetryPolicy.NO_AUTO_RETRY_UNKNOWN` do not automatically retry on network timeouts or unknown-outcome server errors.
- **Idempotency & Concurrency:** Every write request carries an `Idempotency-Key` header (auto-generated UUIDv4 unless you pass `key=...`) that remains stable across retries. Pass `etag=...` to send `If-Match` on versioned updates.
- **OAuth Token Refresh:** Pass `OAuth(access=..., refresh=..., client=..., expires=..., store=...)` for single-flight automatic token refresh across concurrent threads or asyncio tasks.

```python
import httpx
from cloudthinker import CloudThinker

with CloudThinker(
    timeout=30.0,
    retries=3,
    default_headers={"X-Correlation-ID": "deploy-42"},
) as client:
    token = client.token.get()

with CloudThinker(timeout=httpx.Timeout(45.0, connect=5.0)) as client:
    token = client.token.get()
```

## Typed Error Handling

All SDK exceptions inherit from `CloudThinkerError` (aliased as `Error` for backwards compatibility):

| Exception | Base Class | When Raised |
| --- | --- | --- |
| `BadRequestError` | `ApiError` | HTTP `400` |
| `AuthenticationError` | `ApiError` | HTTP `401` |
| `PermissionDeniedError` | `ApiError` | HTTP `403` |
| `NotFoundError` | `ApiError` | HTTP `404` |
| `ConflictError` | `ApiError` | HTTP `409` |
| `UnprocessableEntityError` | `ApiError` | HTTP `422` |
| `RateLimitError` | `ApiError` | HTTP `429` |
| `InternalServerError` | `ApiError` | HTTP `5xx` |
| `APITimeoutError` | `NetworkError` | Request or connect timeout (`timed_out=True`) |
| `NetworkError` | `CloudThinkerError` | Transport / connectivity failure |
| `ConfigError` | `CloudThinkerError` | Invalid client or request configuration |
| `ConfirmationDeclinedError` | `CloudThinkerError` | Local `SurfaceProfile.confirm` hook returned `"deny"` |

Every `ApiError` exposes `status`, `code`, `category`, `message`, `request_id`, `headers` (case-insensitive read-only mapping), `retryable`, `wait`, `field_errors`, `action`, `action_target`, `owner`, `recovery`, `outcome`, and `has_unknown_outcome()`:

```python
from cloudthinker import (
    APITimeoutError,
    ApiError,
    CloudThinker,
    NotFoundError,
    RateLimitError,
)

with CloudThinker() as client:
    try:
        review = client.review.reviews.get("missing-id")
    except NotFoundError as err:
        print(f"Not found: {err.message} (request_id={err.request_id})")
    except RateLimitError as err:
        print(f"Rate limited; retry after {err.wait}s (header={err.headers.get('retry-after')})")
    except APITimeoutError as err:
        print(f"Timed out (unknown_outcome={err.unknown_outcome})")
    except ApiError as err:
        print(f"API error {err.status} [{err.category}/{err.code}]: {err.message}")
```

## Semantic Versioning & Compatibility Policy

This package follows [Semantic Versioning 2.0.0](https://semver.org/):

- **0.x releases:** Minor versions (`0.x.0`) may introduce breaking changes as the public API stabilizes; patch versions (`0.x.y`) are backwards-compatible fixes and additive fields.
- **1.0+ releases:** Backwards-incompatible changes to public types, method signatures, or error contracts occur only in major versions. Adding new optional fields to response models, new enum values, or new resource methods is considered backwards-compatible.
- **Python runtime support:** New releases support actively maintained Python versions (`>=3.10`). Dropping an end-of-life Python version happens in a minor (0.x) or major (1.0+) release and is called out in [CHANGELOG.md](CHANGELOG.md).

## Contributing

Bug reports, feature requests, and pull requests are welcome at [github.com/cloudthinker-ai/cloudthinker-python](https://github.com/cloudthinker-ai/cloudthinker-python).

Run the local verification suite:

```bash
uv sync --frozen
uv run pytest tests -v
uv run mypy src/cloudthinker
ruff check src tests
```

## Security

Do not open public issues for security vulnerabilities. Report security issues responsibly to `security@cloudthinker.io` and keep API tokens out of logs, exception traces, and bug reports.

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for details.
