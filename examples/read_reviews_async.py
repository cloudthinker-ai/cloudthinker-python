from __future__ import annotations

import asyncio

from pydantic import BaseModel

from cloudthinker import AsyncCloudThinker


class ReadSummary(BaseModel):
    workspace_count: int
    role: str
    review_count: int
    request_id: str | None


async def main() -> None:
    async with AsyncCloudThinker() as client:
        token = await client.token.get()
        page = await client.review.reviews.list(limit=5)
        summary = ReadSummary(
            workspace_count=len(token.workspace_ids),
            role=token.role,
            review_count=len(page.items),
            request_id=page.meta.request_id,
        )
        print(summary.model_dump_json())


asyncio.run(main())
