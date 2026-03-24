"""API v1 routes."""
from fastapi import APIRouter

from .devices import router as devices_router
from .backups import router as backups_router
from .groups import router as groups_router
from .auth import router as auth_router
from .system import router as system_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(devices_router)
api_router.include_router(backups_router)
api_router.include_router(groups_router)
api_router.include_router(system_router)