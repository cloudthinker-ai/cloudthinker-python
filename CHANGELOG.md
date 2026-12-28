# Changelog

All notable changes to `cloudthinker` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this package adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.1] - 2026-12-28

### Security

- `OAuth` and `Tokens` no longer include the access and refresh tokens when they are printed or logged. A malformed token refresh response no longer puts token text in the error traceback. If you logged either object with 0.1.0, revoke those tokens.

### Changed

- `CyberApp.frameworks` now also lists the known values `network` and `owasp_llm`.

## [0.1.0] - 2026-12-22

### Added

- Library: `library.items.list`, `library.items.get`, `library.items.create` and `library.items.update` list, search, read and save Library pages and files.
- Initial official CloudThinker Python SDK (`cloudthinker`) supporting Python 3.10–3.14 with parallel synchronous (`CloudThinker`) and asynchronous (`AsyncCloudThinker`) clients, context managers, and PEP 561 `py.typed` strict typing.
- Full Pydantic v2 coverage of all 79 Public API v1 operations (including direct Connection execution: `connections.targets.list`, `connections.reads.create`, `connections.executions.get`, `connections.executions.cancel`, `connections.writes.create`, `connections.writes.resume`) with per-call `retry_policy`, `confirm_target`, `confirm_summary`, `timeout`, and `extra_headers`.
- Single-flight OAuth token refresh (thread-safe + lazy `asyncio.Lock`), HTTPS-only URL validation (with loopback HTTP exemption), `default_headers`, and `float | httpx.Timeout` support.
- Multi-client `SurfaceProfile` seam (`api`, `cli`, `mcp`, `desktop`, `cicd`, `embed`, `mobile`) with optional confirmation hook and `RetryPolicy.NO_AUTO_RETRY_UNKNOWN` write safety guard.
- Cursor pagination across both `Page` / `AsyncPage` (`for` / `async for`, `has_next_page()`, `iter_pages()`) and cursor-streaming `wait_for_execution` / `async_wait_for_execution`.
- Structured `CloudThinkerError` hierarchy with typed HTTP status subclasses (`BadRequestError`, `AuthenticationError`, `PermissionDeniedError`, `NotFoundError`, `ConflictError`, `UnprocessableEntityError`, `RateLimitError`, `InternalServerError`, `APITimeoutError`) and case-insensitive response `headers`.
