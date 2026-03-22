"""Memory Service - Vector Memory Management."""

from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import math

from app.models.schemas import MemoryType


class MemoryService:
    """Service for managing vector memories."""

    def __init__(self):
        self.memories: List[Dict[str, Any]] = []
        self._next_id = 1

    async def create_memory(
        self,
        content: str,
        memory_type: MemoryType,
        user_id: Optional[str] = None,
        relevance: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a new memory."""
        memory_id = str(uuid.uuid4())

        memory = {
            "id": memory_id,
            "user_id": user_id,
            "content": content,
            "memory_type": memory_type.value,
            "relevance": relevance,
            "metadata": metadata or {},
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "embedding_id": f"emb_{self._next_id}",
        }

        self._next_id += 1
        self.memories.append(memory)

        return memory

    async def get_memory(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific memory by ID."""
        for memory in self.memories:
            if memory["id"] == memory_id:
                return memory
        return None

    async def list_memories(
        self,
        user_id: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Dict[str, Any]]:
        """List memories with optional filtering."""
        results = self.memories.copy()

        if user_id:
            results = [m for m in results if m.get("user_id") == user_id]

        if memory_type:
            results = [m for m in results if m["memory_type"] == memory_type.value]

        # Sort by relevance and recency
        results.sort(key=lambda x: (x["relevance"], x["created_at"]), reverse=True)

        return results[offset:offset + limit]

    async def update_memory(
        self,
        memory_id: str,
        content: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        relevance: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        """Update an existing memory."""
        for memory in self.memories:
            if memory["id"] == memory_id:
                if content is not None:
                    memory["content"] = content
                if memory_type is not None:
                    memory["memory_type"] = memory_type.value
                if relevance is not None:
                    memory["relevance"] = relevance
                if metadata is not None:
                    memory["metadata"] = metadata
                memory["updated_at"] = datetime.utcnow().isoformat()
                return memory
        return None

    async def delete_memory(self, memory_id: str, hard: bool = False) -> bool:
        """Delete a memory."""
        for i, memory in enumerate(self.memories):
            if memory["id"] == memory_id:
                if hard:
                    self.memories.pop(i)
                else:
                    memory["deleted_at"] = datetime.utcnow().isoformat()
                return True
        return False

    async def search_memories(
        self,
        query: str,
        user_id: Optional[str] = None,
        memory_type: Optional[MemoryType] = None,
        limit: int = 10,
        relevance_threshold: float = 0.5,
    ) -> List[Dict[str, Any]]:
        """Search memories using simple keyword matching."""
        query_lower = query.lower()
        results = []

        for memory in self.memories:
            if memory.get("deleted_at"):
                continue

            if user_id and memory.get("user_id") != user_id:
                continue

            if memory_type and memory["memory_type"] != memory_type.value:
                continue

            # Simple relevance scoring based on keyword matches
            content_lower = memory["content"].lower()
            query_words = query_lower.split()

            matches = sum(1 for word in query_words if word in content_lower)
            relevance = matches / len(query_words) if query_words else 0

            if relevance >= relevance_threshold:
                results.append({
                    **memory,
                    "search_relevance": relevance,
                })

        # Sort by relevance
        results.sort(key=lambda x: x["search_relevance"], reverse=True)

        return results[:limit]

    async def get_memory_stats(self, user_id: Optional[str] = None) -> Dict[str, Any]:
        """Get memory statistics."""
        memories = self.memories
        if user_id:
            memories = [m for m in memories if m.get("user_id") == user_id]

        active = [m for m in memories if not m.get("deleted_at")]

        by_type = {}
        for memory in active:
            mtype = memory["memory_type"]
            by_type[mtype] = by_type.get(mtype, 0) + 1

        avg_relevance = (
            sum(m["relevance"] for m in active) / len(active)
            if active else 0
        )

        return {
            "total": len(active),
            "by_type": by_type,
            "average_relevance": avg_relevance,
            "deleted": len([m for m in memories if m.get("deleted_at")]),
        }

    async def get_graph_data(
        self,
        user_id: Optional[str] = None,
        limit: int = 100,
    ) -> Dict[str, Any]:
        """Get data for memory graph visualization."""
        memories = await self.list_memories(user_id=user_id, limit=limit)

        nodes = []
        edges = []

        type_colors = {
            "fact": "#00D4FF",
            "concept": "#8B5CF6",
            "preference": "#10B981",
            "skill": "#F59E0B",
        }

        for i, memory in enumerate(memories):
            node = {
                "id": memory["id"],
                "label": memory["content"][:50] + "...",
                "type": memory["memory_type"],
                "color": type_colors.get(memory["memory_type"], "#64748B"),
                "relevance": memory["relevance"],
                "size": 10 + (memory["relevance"] * 20),
            }
            nodes.append(node)

            # Create some connections between related memories
            if i > 0 and i % 3 == 0 and nodes:
                edges.append({
                    "source": memory["id"],
                    "target": nodes[i - 3]["id"] if i >= 3 else nodes[0]["id"],
                })

        return {"nodes": nodes, "edges": edges}

    async def extract_from_text(
        self,
        text: str,
        user_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Extract potential memories from text."""
        # Simple extraction based on patterns
        extracted = []

        # Extract sentences that might be facts
        sentences = text.split(". ")
        for sentence in sentences:
            if len(sentence) > 20 and len(sentence) < 200:
                # Check for factual indicators
                factual_indicators = ["likes", "prefers", "works", "lives", "is", "are"]
                if any(indicator in sentence.lower() for indicator in factual_indicators):
                    extracted.append({
                        "content": sentence.strip(),
                        "memory_type": MemoryType.FACT.value,
                        "relevance": 0.8,
                    })

        return extracted


# Global memory service instance
memory_service = MemoryService()


def get_memory_service() -> MemoryService:
    """Get memory service instance."""
    return memory_service
