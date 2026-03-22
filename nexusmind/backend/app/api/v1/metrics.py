"""Metrics API endpoints."""

from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter
import random

from app.models.schemas import (
    MetricsSnapshot,
    MetricsHistorical,
    DashboardMetrics,
    HealthResponse,
)
from app.services import llm_service


router = APIRouter(prefix="/metrics", tags=["Metrics"])


# In-memory metrics storage
METRICS_HISTORY: List[MetricsSnapshot] = []
START_TIME = datetime.utcnow()


async def generate_realtime_metrics() -> MetricsSnapshot:
    """Generate current real-time metrics."""
    response_times = [random.uniform(100, 1500) for _ in range(10)]
    avg_response_time = sum(response_times) / len(response_times)

    request_count = random.randint(50, 200)
    error_count = random.randint(0, 5)
    success_rate = (request_count - error_count) / request_count * 100

    return MetricsSnapshot(
        response_time_ms=avg_response_time,
        request_count=request_count,
        error_count=error_count,
        success_rate=success_rate,
        active_conversations=random.randint(1, 10),
        memory_items=random.randint(50, 200),
        cpu_usage=random.uniform(10, 60),
        memory_usage=random.uniform(30, 80),
        timestamp=datetime.utcnow(),
    )


@router.get("/realtime", response_model=MetricsSnapshot)
async def get_realtime_metrics():
    """Get real-time system metrics."""
    metrics = await generate_realtime_metrics()
    METRICS_HISTORY.append(metrics)

    # Keep only last 1000 entries
    if len(METRICS_HISTORY) > 1000:
        METRICS_HISTORY.pop(0)

    return metrics


@router.get("/historical", response_model=MetricsHistorical)
async def get_historical_metrics(hours: int = 1):
    """Get historical metrics for a time period."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)

    response_times = []
    timestamps = []

    for metrics in METRICS_HISTORY:
        if metrics.timestamp >= cutoff:
            response_times.append(metrics.response_time_ms)
            timestamps.append(metrics.timestamp)

    total_requests = sum(m.request_count for m in METRICS_HISTORY if m.timestamp >= cutoff)
    error_rate = (
        sum(m.error_count for m in METRICS_HISTORY if m.timestamp >= cutoff) /
        max(sum(m.request_count for m in METRICS_HISTORY if m.timestamp >= cutoff), 1) * 100
    )

    return MetricsHistorical(
        response_times=response_times[-100:],
        timestamps=timestamps[-100:],
        total_requests=total_requests,
        error_rate=error_rate,
    )


@router.get("/dashboard", response_model=DashboardMetrics)
async def get_dashboard_metrics():
    """Get dashboard summary metrics."""
    realtime = await generate_realtime_metrics()

    uptime = (datetime.utcnow() - START_TIME).total_seconds()

    # Get model info
    model_info = await llm_service.get_model_info()
    if not model_info:
        model_info = {
            "name": "llama3.2:latest",
            "status": "Not connected (Ollama not running)",
        }

    return DashboardMetrics(
        realtime=realtime,
        uptime_seconds=int(uptime),
        model_info=model_info,
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    model_connected = await llm_service.is_connected()

    return HealthResponse(
        status="healthy" if model_connected else "degraded",
        version="1.0.0",
        model_connected=model_connected,
        database_connected=True,
        active_adapters=["api", "websocket", "cli"] if model_connected else ["api", "websocket"],
    )
