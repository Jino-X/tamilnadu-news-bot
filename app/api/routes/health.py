from datetime import datetime

from fastapi import APIRouter

from app.models.schemas import HealthResponse
from app.scheduler import is_scheduler_running

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(),
        scheduler_running=is_scheduler_running(),
    )
