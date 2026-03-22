"""Models API endpoints - Provider and model management."""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

from app.services.llm_service import llm_service, LLMProvider
from app.models.schemas import ModelConfig


router = APIRouter(prefix="/models", tags=["Models"])


@router.get("", response_model=List[Dict[str, Any]])
async def list_models(provider: Optional[str] = Query(None, description="Filter by provider")):
    """List available models from all providers or specific provider."""
    provider_enum = None
    if provider:
        try:
            provider_enum = LLMProvider(provider.lower())
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")

    models = await llm_service.list_models(provider=provider_enum)
    return models


@router.get("/{model_name}")
async def get_model_info(model_name: str):
    """Get detailed information about a model."""
    # Search across all providers
    all_models = await llm_service.list_models()

    for model in all_models:
        if model["name"] == model_name:
            return model

    raise HTTPException(status_code=404, detail="Model not found")


@router.get("/status/connection")
async def get_connection_status():
    """Get connection status for all providers."""
    providers = llm_service.get_available_providers()

    status = []
    for provider in providers:
        provider_type = LLMProvider(provider["type"])
        is_connected = await llm_service.is_connected(provider_type)

        status.append({
            **provider,
            "connected": is_connected
        })

    return {
        "providers": status,
        "active_provider": llm_service.active_provider.value if llm_service.active_provider else None
    }


@router.get("/providers")
async def list_providers():
    """List all configured providers."""
    providers = llm_service.get_available_providers()

    return {
        "providers": providers,
        "active_provider": llm_service.active_provider.value if llm_service.active_provider else None,
        "available_count": len(providers)
    }


@router.post("/providers/{provider}/activate")
async def activate_provider(provider: str):
    """Activate a specific provider."""
    try:
        provider_enum = LLMProvider(provider.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")

    if provider_enum not in llm_service.providers:
        raise HTTPException(status_code=404, detail=f"Provider {provider} not configured")

    # Check if provider is connected
    is_connected = await llm_service.is_connected(provider_enum)
    if not is_connected:
        raise HTTPException(
            status_code=503,
            detail=f"Provider {provider} is not connected. Please check API key or connection."
        )

    llm_service.set_active_provider(provider_enum)

    return {
        "success": True,
        "active_provider": provider_enum.value,
        "model": llm_service.model
    }


@router.post("/providers/{provider}/test")
async def test_provider(provider: str):
    """Test connection to a specific provider."""
    try:
        provider_enum = LLMProvider(provider.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid provider: {provider}")

    if provider_enum not in llm_service.providers:
        raise HTTPException(status_code=404, detail=f"Provider {provider} not configured")

    is_connected = await llm_service.is_connected(provider_enum)

    models = []
    if is_connected:
        try:
            models = await llm_service.list_models(provider=provider_enum)
        except Exception as e:
            pass

    return {
        "provider": provider_enum.value,
        "connected": is_connected,
        "available_models": len(models),
        "models": models[:5] if models else []
    }
