from typing import Annotated

from fastapi import Depends, Request

from src.summaries.service import SummaryService


async def get_summary_service(request: Request) -> SummaryService:
    return request.app.state.summary_service


SummaryServiceDep = Annotated[SummaryService, Depends(get_summary_service)]
