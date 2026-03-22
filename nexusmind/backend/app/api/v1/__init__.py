"""API v1 router initialization."""

from fastapi import APIRouter

from app.api.v1 import chat, memory, skills, metrics, deep_think, models, settings


api_router = APIRouter(prefix="/api/v1")

api_router.include_router(chat.router)
api_router.include_router(memory.router)
api_router.include_router(skills.router)
api_router.include_router(metrics.router)
api_router.include_router(deep_think.router)
api_router.include_router(models.router)
api_router.include_router(settings.router)
