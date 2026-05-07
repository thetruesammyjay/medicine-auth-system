from fastapi import APIRouter

from .routes.health import router as health_router
from .routes.verify import router as verify_router

api_router = APIRouter()
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(verify_router, prefix="/verify", tags=["verify"])

__all__ = ["api_router"]
