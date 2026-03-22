"""Main FastAPI application for NexusMind."""

import uuid
from datetime import datetime
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from app.core.config import settings
from app.core.websocket import connection_manager
from app.api.v1 import api_router
from app.services import llm_service, memory_service, thinking_service


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan handler."""
    # Startup
    print(f"Starting NexusMind v1.0.0")
    print(f"Server: http://{settings.host}:{settings.port}")

    yield

    # Shutdown
    await llm_service.close()
    print("NexusMind shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="NexusMind API",
    description="Sovereign Personal AI Assistant - API Documentation",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint - serve API info."""
    return """
    <!DOCTYPE html>
    <html>
        <head>
            <title>NexusMind API</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    max-width: 800px;
                    margin: 100px auto;
                    padding: 20px;
                    background: #0B0E14;
                    color: #F8FAFC;
                }
                h1 { color: #00D4FF; }
                .endpoint {
                    background: #12161F;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 8px;
                    font-family: monospace;
                }
                a { color: #3B82F6; }
            </style>
        </head>
        <body>
            <h1>NexusMind API</h1>
            <p>Version 1.0.0 - Sovereign Personal AI Assistant</p>
            <h2>API Documentation</h2>
            <div class="endpoint">
                <a href="/docs">/docs</a> - Swagger UI
            </div>
            <div class="endpoint">
                <a href="/redoc">/redoc</a> - ReDoc Documentation
            </div>
            <h2>WebSocket</h2>
            <div class="endpoint">
                ws://host/api/v1/ws - Real-time communication
            </div>
            <h2>Health Check</h2>
            <div class="endpoint">
                <a href="/api/v1/metrics/health">/api/v1/metrics/health</a>
            </div>
        </body>
    </html>
    """


@app.websocket("/api/v1/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication."""
    client_id = str(uuid.uuid4())
    await connection_manager.connect(websocket, client_id)

    try:
        # Send connection confirmation
        await websocket.send_json({
            "type": "connected",
            "client_id": client_id,
            "timestamp": datetime.utcnow().isoformat(),
        })

        while True:
            # Receive message
            data = await websocket.receive_json()
            message_type = data.get("type", "")
            payload = data.get("payload", {})

            # Handle different message types
            if message_type == "ping":
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat(),
                })

            elif message_type == "chat.start":
                # Handle chat message
                message_text = payload.get("message", "")
                conversation_id = payload.get("conversation_id")
                thinking_level = payload.get("thinking_level", 1)

                # Get context from memory
                context_results = await memory_service.search_memories(message_text, limit=3)
                context = [m["content"] for m in context_results]

                # Send thinking start
                await websocket.send_json({
                    "type": "thinking.start",
                    "payload": {
                        "level": thinking_level,
                        "message_id": str(uuid.uuid4()),
                    },
                    "timestamp": datetime.utcnow().isoformat(),
                })

                # Stream thinking steps
                thinking_level_enum = thinking_service.think(
                    user_message=message_text,
                    context=context,
                    level=thinking_level,
                    llm_service=llm_service,
                )

                # Send thinking steps
                async for step in thinking_service.stream_thinking_steps(
                    message_text,
                    context,
                    thinking_level,
                    llm_service,
                ):
                    await websocket.send_json({
                        "type": "thinking.step",
                        "payload": {
                            "step": step.step,
                            "phase": step.phase,
                            "content": step.content,
                        },
                        "timestamp": datetime.utcnow().isoformat(),
                    })

                # Complete thinking
                await websocket.send_json({
                    "type": "thinking.complete",
                    "payload": {},
                    "timestamp": datetime.utcnow().isoformat(),
                })

                # Generate and stream response
                message_id = str(uuid.uuid4())
                system_prompt = thinking_service.get_thinking_prompt(
                    message_text,
                    context,
                    thinking_level,
                )

                # Stream tokens
                full_response = ""
                async for token in llm_service.stream(
                    prompt=f"User: {message_text}\n\nAssistant:",
                    system_prompt=system_prompt,
                ):
                    full_response += token
                    await websocket.send_json({
                        "type": "chat.token",
                        "payload": {
                            "token": token,
                            "message_id": message_id,
                        },
                        "timestamp": datetime.utcnow().isoformat(),
                    })

                # Complete chat
                await websocket.send_json({
                    "type": "chat.complete",
                    "payload": {
                        "message_id": message_id,
                        "conversation_id": conversation_id,
                        "content": full_response,
                        "context_used": len(context),
                    },
                    "timestamp": datetime.utcnow().isoformat(),
                })

            elif message_type == "skill.execute":
                # Handle skill execution
                skill_name = payload.get("skill", "")
                params = payload.get("params", {})

                await websocket.send_json({
                    "type": "skill.start",
                    "payload": {"skill": skill_name},
                    "timestamp": datetime.utcnow().isoformat(),
                })

                # Simulate skill execution
                import asyncio
                await asyncio.sleep(0.5)

                await websocket.send_json({
                    "type": "skill.output",
                    "payload": {
                        "skill": skill_name,
                        "result": {"status": "success", "data": f"Executed {skill_name}"},
                    },
                    "timestamp": datetime.utcnow().isoformat(),
                })

            elif message_type == "metrics.request":
                # Handle metrics request
                from app.models.schemas import MetricsSnapshot
                import random

                metrics = MetricsSnapshot(
                    response_time_ms=random.uniform(100, 1000),
                    request_count=random.randint(50, 200),
                    error_count=random.randint(0, 5),
                    success_rate=95.0,
                    active_conversations=random.randint(1, 10),
                    memory_items=random.randint(50, 200),
                    cpu_usage=random.uniform(10, 60),
                    memory_usage=random.uniform(30, 80),
                    timestamp=datetime.utcnow(),
                )

                await websocket.send_json({
                    "type": "metrics.update",
                    "payload": metrics.model_dump(),
                    "timestamp": datetime.utcnow().isoformat(),
                })

    except WebSocketDisconnect:
        connection_manager.disconnect(client_id)
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "payload": {"message": str(e)},
            "timestamp": datetime.utcnow().isoformat(),
        })
        connection_manager.disconnect(client_id)


@app.get("/api/v1/ws/status")
async def websocket_status():
    """Get WebSocket connection status."""
    return {
        "active_connections": connection_manager.get_active_count(),
        "clients": connection_manager.get_clients(),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
