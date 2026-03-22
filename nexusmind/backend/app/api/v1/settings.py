"""Settings API endpoints."""

from typing import Dict, Any
from fastapi import APIRouter

from app.models.schemas import (
    SettingsResponse,
    SettingsUpdate,
    ModelConfig,
)


router = APIRouter(prefix="/settings", tags=["Settings"])


# In-memory settings storage
SETTINGS = {
    "theme": "dark",
    "model": {
        "name": "llama3.2:latest",
        "temperature": 0.7,
        "max_tokens": 2048,
        "top_p": 0.9,
    },
    "thinking_level": 1,
    "memory_context_window": 10,
}


@router.get("", response_model=SettingsResponse)
async def get_settings():
    """Get current settings."""
    return SettingsResponse(
        theme=SETTINGS["theme"],
        model=ModelConfig(**SETTINGS["model"]),
        thinking_level=SETTINGS["thinking_level"],
        memory_context_window=SETTINGS["memory_context_window"],
    )


@router.patch("", response_model=SettingsResponse)
async def update_settings(request: SettingsUpdate):
    """Update settings."""
    if request.theme is not None:
        SETTINGS["theme"] = request.theme

    if request.model is not None:
        SETTINGS["model"] = request.model.model_dump()

    if request.thinking_level is not None:
        SETTINGS["thinking_level"] = request.thinking_level

    if request.memory_context_window is not None:
        SETTINGS["memory_context_window"] = request.memory_context_window

    return SettingsResponse(
        theme=SETTINGS["theme"],
        model=ModelConfig(**SETTINGS["model"]),
        thinking_level=SETTINGS["thinking_level"],
        memory_context_window=SETTINGS["memory_context_window"],
    )


@router.post("/reset")
async def reset_settings():
    """Reset settings to defaults."""
    global SETTINGS
    SETTINGS = {
        "theme": "dark",
        "model": {
            "name": "llama3.2:latest",
            "temperature": 0.7,
            "max_tokens": 2048,
            "top_p": 0.9,
        },
        "thinking_level": 1,
        "memory_context_window": 10,
    }

    return {"status": "reset", "settings": SETTINGS}
