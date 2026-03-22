"""Deep Thinking API endpoints."""

from fastapi import APIRouter
from datetime import datetime

from app.models.schemas import (
    DeepThinkRequest,
    DeepThinkResponse,
    ThinkingLevel,
    ThinkingProcess,
)
from app.services import llm_service, thinking_service


router = APIRouter(prefix="/deep-think", tags=["Deep Thinking"])


@router.post("/process", response_model=DeepThinkResponse)
async def process_with_deep_thinking(request: DeepThinkRequest):
    """Process a request with deep thinking."""
    # Execute thinking process
    thinking = await thinking_service.think(
        user_message=request.message,
        context=request.context,
        level=request.depth,
        llm_service=llm_service,
    )

    # Generate response with thinking context
    thinking_prompt = thinking_service.get_thinking_prompt(
        request.message,
        request.context,
        request.depth,
    )

    response = await llm_service.complete(
        prompt=f"User: {request.message}\n\nAssistant:",
        system_prompt=thinking_prompt,
    )

    return DeepThinkResponse(
        thinking=thinking,
        response=response,
    )


@router.get("/state")
async def get_thinking_state():
    """Get current thinking system state."""
    return {
        "available_levels": [
            {"level": 0, "name": "Instant", "description": "Direct response without explicit reasoning"},
            {"level": 1, "name": "Standard", "description": "Basic chain-of-thought visible in response"},
            {"level": 2, "name": "Deep Analysis", "description": "Multi-step reasoning with intermediate conclusions"},
            {"level": 3, "name": "Comprehensive", "description": "Self-verification, alternative hypothesis exploration"},
        ],
        "current_default": 1,
        "thinking_enabled": True,
    }
