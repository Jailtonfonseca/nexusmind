"""Memory API endpoints."""

from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import (
    MemoryCreate,
    MemoryUpdate,
    MemoryResponse,
    MemorySearchRequest,
    MemorySearchResponse,
    MemoryGraphResponse,
    MemoryType,
)
from app.services import memory_service


router = APIRouter(prefix="/memory", tags=["Memory"])


@router.get("", response_model=List[MemoryResponse])
async def list_memories(
    memory_type: Optional[MemoryType] = None,
    limit: int = Query(default=50, le=100),
    offset: int = Query(default=0, ge=0),
):
    """List all memories with optional filtering."""
    memories = await memory_service.list_memories(
        memory_type=memory_type,
        limit=limit,
        offset=offset,
    )

    return [
        MemoryResponse(
            id=m["id"],
            content=m["content"],
            memory_type=MemoryType(m["memory_type"]),
            relevance=m["relevance"],
            metadata=m.get("metadata", {}),
            created_at=datetime.fromisoformat(m["created_at"]),
        )
        for m in memories
    ]


@router.post("", response_model=MemoryResponse)
async def create_memory(request: MemoryCreate):
    """Create a new memory."""
    memory = await memory_service.create_memory(
        content=request.content,
        memory_type=request.memory_type,
        relevance=request.relevance,
        metadata=request.metadata,
    )

    return MemoryResponse(
        id=memory["id"],
        content=memory["content"],
        memory_type=MemoryType(memory["memory_type"]),
        relevance=memory["relevance"],
        metadata=memory.get("metadata", {}),
        created_at=datetime.fromisoformat(memory["created_at"]),
    )


@router.get("/search", response_model=MemorySearchResponse)
async def search_memories(
    query: str = Query(..., min_length=1),
    memory_type: Optional[MemoryType] = None,
    limit: int = Query(default=10, le=50),
    relevance_threshold: float = Query(default=0.3, ge=0, le=1),
):
    """Search memories semantically."""
    results = await memory_service.search_memories(
        query=query,
        memory_type=memory_type,
        limit=limit,
        relevance_threshold=relevance_threshold,
    )

    return MemorySearchResponse(
        results=[
            MemoryResponse(
                id=m["id"],
                content=m["content"],
                memory_type=MemoryType(m["memory_type"]),
                relevance=m.get("search_relevance", m["relevance"]),
                metadata=m.get("metadata", {}),
                created_at=datetime.fromisoformat(m["created_at"]),
            )
            for m in results
        ],
        total=len(results),
    )


@router.get("/graph", response_model=MemoryGraphResponse)
async def get_memory_graph(
    limit: int = Query(default=100, le=200),
):
    """Get memory graph visualization data."""
    graph_data = await memory_service.get_graph_data(limit=limit)

    return MemoryGraphResponse(
        nodes=graph_data["nodes"],
        edges=graph_data["edges"],
    )


@router.get("/stats")
async def get_memory_stats():
    """Get memory statistics."""
    stats = await memory_service.get_memory_stats()
    return stats


@router.get("/{memory_id}", response_model=MemoryResponse)
async def get_memory(memory_id: str):
    """Get a specific memory."""
    memory = await memory_service.get_memory(memory_id)

    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")

    return MemoryResponse(
        id=memory["id"],
        content=memory["content"],
        memory_type=MemoryType(memory["memory_type"]),
        relevance=memory["relevance"],
        metadata=memory.get("metadata", {}),
        created_at=datetime.fromisoformat(memory["created_at"]),
    )


@router.patch("/{memory_id}", response_model=MemoryResponse)
async def update_memory(
    memory_id: str,
    request: MemoryUpdate,
):
    """Update a memory."""
    memory = await memory_service.update_memory(
        memory_id=memory_id,
        content=request.content,
        memory_type=request.memory_type,
        relevance=request.relevance,
        metadata=request.metadata,
    )

    if not memory:
        raise HTTPException(status_code=404, detail="Memory not found")

    return MemoryResponse(
        id=memory["id"],
        content=memory["content"],
        memory_type=MemoryType(memory["memory_type"]),
        relevance=memory["relevance"],
        metadata=memory.get("metadata", {}),
        created_at=datetime.fromisoformat(memory["created_at"]),
    )


@router.delete("/{memory_id}")
async def delete_memory(memory_id: str, hard: bool = False):
    """Delete a memory."""
    success = await memory_service.delete_memory(memory_id, hard=hard)

    if not success:
        raise HTTPException(status_code=404, detail="Memory not found")

    return {"status": "deleted", "memory_id": memory_id}
