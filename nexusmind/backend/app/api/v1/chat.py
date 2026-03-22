"""Chat API endpoints."""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

from app.models.schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationWithMessages,
    MessageResponse,
    MessageRole,
    ThinkingLevel,
    ThinkingProcess,
)
from app.services import llm_service, thinking_service, memory_service


router = APIRouter(prefix="/chat", tags=["Chat"])


class ConversationsResponse(BaseModel):
    conversations: List[ConversationResponse]
    total: int


# In-memory conversation storage for demo
conversations: dict = {}
messages: dict = {}


@router.post("/completions", response_model=ChatCompletionResponse)
async def chat_completion(request: ChatCompletionRequest):
    """Send a message and get a streaming response."""
    start_time = datetime.utcnow()

    # Get or create conversation
    conversation_id = request.conversation_id
    if not conversation_id:
        conversation_id = str(id(conversations))
        conversations[conversation_id] = {
            "id": conversation_id,
            "title": request.message[:50] + "..." if len(request.message) > 50 else request.message,
            "model": request.model or "llama3.2:latest",
            "thinking_level": request.thinking_level,
            "created_at": start_time.isoformat(),
        }
        messages[conversation_id] = []

    # Create user message
    user_message_id = f"msg_{len(messages.get(conversation_id, [])) + 1}"
    user_message = {
        "id": user_message_id,
        "conversation_id": conversation_id,
        "role": MessageRole.USER.value,
        "content": request.message,
        "created_at": start_time.isoformat(),
    }
    messages[conversation_id].append(user_message)

    # Get relevant memories for context
    context_results = await memory_service.search_memories(request.message, limit=3)
    context = [m["content"] for m in context_results]

    # Get thinking prompt based on level
    thinking_level = ThinkingLevel(request.thinking_level)
    system_prompt = thinking_service.get_thinking_prompt(
        request.message,
        context,
        thinking_level
    )

    # Generate response
    thinking_process = None
    if request.thinking_level > 0:
        thinking_process = await thinking_service.think(
            request.message,
            context,
            thinking_level,
            llm_service
        )

    # Get LLM response
    response_text = await llm_service.complete(
        prompt=f"User: {request.message}\n\nAssistant:",
        model=request.model,
        system_prompt=system_prompt,
    )

    # Create assistant message
    assistant_message_id = f"msg_{len(messages.get(conversation_id, [])) + 1}"
    assistant_message = {
        "id": assistant_message_id,
        "conversation_id": conversation_id,
        "role": MessageRole.ASSISTANT.value,
        "content": response_text,
        "thinking_process": thinking_process.model_dump() if thinking_process else None,
        "created_at": datetime.utcnow().isoformat(),
    }
    messages[conversation_id].append(assistant_message)

    # Calculate response time
    response_time = (datetime.utcnow() - start_time).total_seconds() * 1000

    return ChatCompletionResponse(
        message_id=assistant_message_id,
        conversation_id=conversation_id,
        content=response_text,
        thinking_process=thinking_process,
        usage={"response_time_ms": int(response_time)},
        created_at=datetime.utcnow(),
    )


@router.get("/conversations", response_model=ConversationsResponse)
async def list_conversations(limit: int = 50, offset: int = 0):
    """List all conversations."""
    conv_list = [
        ConversationResponse(
            id=conv["id"],
            title=conv["title"],
            model=conv["model"],
            thinking_level=conv["thinking_level"],
            message_count=len(messages.get(conv["id"], [])),
            created_at=datetime.fromisoformat(conv["created_at"]),
        )
        for conv in conversations.values()
    ]

    # Sort by most recent
    conv_list.sort(key=lambda x: x.created_at, reverse=True)

    return ConversationsResponse(
        conversations=conv_list[offset:offset + limit],
        total=len(conv_list),
    )


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(request: ConversationCreate):
    """Create a new conversation."""
    conv_id = str(len(conversations) + 1)
    conv = {
        "id": conv_id,
        "title": request.title or "New Conversation",
        "model": request.model or "llama3.2:latest",
        "thinking_level": request.thinking_level or 1,
        "created_at": datetime.utcnow().isoformat(),
    }
    conversations[conv_id] = conv
    messages[conv_id] = []

    return ConversationResponse(
        id=conv["id"],
        title=conv["title"],
        model=conv["model"],
        thinking_level=conv["thinking_level"],
        message_count=0,
        created_at=datetime.fromisoformat(conv["created_at"]),
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(conversation_id: str):
    """Get a conversation with its messages."""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")

    conv = conversations[conversation_id]
    conv_messages = messages.get(conversation_id, [])

    message_responses = [
        MessageResponse(
            id=msg["id"],
            conversation_id=msg["conversation_id"],
            role=MessageRole(msg["role"]),
            content=msg["content"],
            thinking_process=msg.get("thinking_process"),
            created_at=datetime.fromisoformat(msg["created_at"]),
        )
        for msg in conv_messages
    ]

    return ConversationWithMessages(
        id=conv["id"],
        title=conv["title"],
        model=conv["model"],
        thinking_level=conv["thinking_level"],
        message_count=len(conv_messages),
        messages=message_responses,
        created_at=datetime.fromisoformat(conv["created_at"]),
    )


@router.patch("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: str,
    request: ConversationUpdate
):
    """Update a conversation."""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")

    conv = conversations[conversation_id]
    if request.title is not None:
        conv["title"] = request.title
    if request.thinking_level is not None:
        conv["thinking_level"] = request.thinking_level

    return ConversationResponse(
        id=conv["id"],
        title=conv["title"],
        model=conv["model"],
        thinking_level=conv["thinking_level"],
        message_count=len(messages.get(conversation_id, [])),
        created_at=datetime.fromisoformat(conv["created_at"]),
    )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")

    del conversations[conversation_id]
    if conversation_id in messages:
        del messages[conversation_id]

    return {"status": "deleted", "conversation_id": conversation_id}
