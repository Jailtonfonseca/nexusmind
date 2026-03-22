"""WebSocket connection manager."""

import json
from typing import Dict, Set, Optional
from datetime import datetime
from fastapi import WebSocket
import asyncio


class ConnectionManager:
    """Manages WebSocket connections for real-time communication."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_metadata: Dict[str, dict] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.connection_metadata[client_id] = {
            "connected_at": datetime.utcnow().isoformat(),
            "last_activity": datetime.utcnow().isoformat(),
        }

    def disconnect(self, client_id: str):
        """Remove a WebSocket connection."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.connection_metadata:
            del self.connection_metadata[client_id]

    async def send_message(self, client_id: str, message: dict):
        """Send a message to a specific client."""
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            try:
                await websocket.send_json(message)
                self.connection_metadata[client_id]["last_activity"] = datetime.utcnow().isoformat()
            except Exception:
                self.disconnect(client_id)

    async def broadcast(self, message: dict, exclude: Optional[Set[str]] = None):
        """Broadcast a message to all connected clients."""
        exclude = exclude or set()
        for client_id, websocket in list(self.active_connections.items()):
            if client_id not in exclude:
                try:
                    await websocket.send_json(message)
                except Exception:
                    self.disconnect(client_id)

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send a message to a specific WebSocket connection."""
        try:
            await websocket.send_json(message)
        except Exception:
            pass

    def get_active_count(self) -> int:
        """Get count of active connections."""
        return len(self.active_connections)

    def get_clients(self) -> list:
        """Get list of connected client IDs."""
        return list(self.active_connections.keys())


# Global connection manager instance
connection_manager = ConnectionManager()


def get_connection_manager() -> ConnectionManager:
    """Get connection manager instance."""
    return connection_manager
