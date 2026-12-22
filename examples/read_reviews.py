from __future__ import annotations

from pydantic import BaseModel

from cloudthinker import CloudThinker


class ReadSummary(BaseModel):
    workspace_count: int
    role: str
    review_count: int
    request_id: str | None


with CloudThinker() as client:
    token = client.token.get()
    page = client.review.reviews.list(limit=5)
    summary = ReadSummary(
        workspace_count=len(token.workspace_ids),
        role=token.role,
        review_count=len(page.items),
        request_id=page.meta.request_id,
    )
    print(summary.model_dump_json())
