from __future__ import annotations

from pydantic import BaseModel

from cloudthinker import (
    CloudThinker,
    ExecutionPollSnapshot,
    ExecutionWaitConfig,
    SurfaceProfile,
    models,
    wait_for_execution,
)


class DirectReadSummary(BaseModel):
    target: str
    execution_id: str
    status: str
    return_code: int | None
    request_id: str | None


surface = SurfaceProfile(
    surface="api",
    app_name="direct-read-example",
    app_version="1.0.0",
)

with CloudThinker(surface=surface) as client:
    targets = client.connections.targets.list()
    target = next((item for item in targets.items if item.read_enabled), None)
    if target is None:
        raise RuntimeError("No readable Connection target found in this workspace.")

    started = client.connections.reads.create(
        models.ConnectionReadCreate(
            targets=[target.prefix],
            script='echo "direct read ok"',
            timeout=120,
            run_in_background=False,
        )
    )

    final_exec = started
    if started.status == "running":

        def poll(cursor: str | None) -> ExecutionPollSnapshot[models.ConnectionExecution]:
            since = int(cursor) if cursor is not None else 0
            current = client.connections.executions.get(started.id, since=since)
            next_cursor = str(current.next_cursor) if current.next_cursor is not None else None
            return ExecutionPollSnapshot(
                state=current.status,
                cursor=next_cursor,
                payload=current,
                meta=current.meta,
            )

        wait_result = wait_for_execution(poll, ExecutionWaitConfig(timeout=120.0))
        if wait_result.final_update is not None:
            final_exec = wait_result.final_update.payload

    summary = DirectReadSummary(
        target=target.prefix,
        execution_id=final_exec.id,
        status=final_exec.status,
        return_code=final_exec.return_code,
        request_id=final_exec.meta.request_id if final_exec.meta is not None else None,
    )
    print(summary.model_dump_json())
