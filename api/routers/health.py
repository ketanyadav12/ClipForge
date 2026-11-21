from fastapi import APIRouter
from api.schemas.common import HealthResponse
from api.config import settings

router = APIRouter(tags=["health"])

VERSION = "0.1.0-phase0"


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok", version=VERSION, env=settings.app_env)
