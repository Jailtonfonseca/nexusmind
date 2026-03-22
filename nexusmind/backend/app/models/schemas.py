"""Pydantic schemas for NexusMind API."""

from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, Field
from enum import Enum


class ThinkingLevel(int, Enum):
    INSTANT = 0
    STANDARD = 1
    DEEP = 2
    COMPREHENSIVE = 3


class MemoryType(str, Enum):
    FACT = "fact"
    CONCEPT = "concept"
    PREFERENCE = "preference"
    SKILL = "skill"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class SkillStatus(str, Enum):
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"


class TimestampMixin(BaseModel):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


class UserBase(BaseModel):
    email: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: str
    settings: Dict[str, Any] = {}
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    title: Optional[str] = None
    model: Optional[str] = None
    thinking_level: Optional[int] = 1


class ConversationCreate(ConversationBase):
    pass


class ConversationUpdate(BaseModel):
    title: Optional[str] = None
    thinking_level: Optional[int] = None


class ConversationResponse(ConversationBase, TimestampMixin):
    id: str
    message_count: int = 0

    class Config:
        from_attributes = True


class ConversationWithMessages(ConversationResponse):
    messages: List["MessageResponse"] = []


class MessageBase(BaseModel):
    content: str
    role: MessageRole


class MessageCreate(MessageBase):
    conversation_id: str


class MessageResponse(MessageBase, TimestampMixin):
    id: str
    conversation_id: str
    thinking_process: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = {}
    feedback: Optional["FeedbackResponse"] = None

    class Config:
        from_attributes = True


class ThinkingStep(BaseModel):
    step: int
    phase: str
    content: str
    duration_ms: Optional[int] = None


class ThinkingProcess(BaseModel):
    level: ThinkingLevel
    steps: List[ThinkingStep] = []
    total_duration_ms: Optional[int] = None


class DeepThinkRequest(BaseModel):
    message: str
    depth: ThinkingLevel = ThinkingLevel.STANDARD
    context: List[str] = []


class DeepThinkResponse(BaseModel):
    thinking: ThinkingProcess
    response: str


class MemoryBase(BaseModel):
    content: str
    memory_type: MemoryType
    relevance: float = 1.0
    metadata: Dict[str, Any] = {}


class MemoryCreate(MemoryBase):
    pass


class MemoryUpdate(BaseModel):
    content: Optional[str] = None
    memory_type: Optional[MemoryType] = None
    relevance: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class MemoryResponse(MemoryBase, TimestampMixin):
    id: str
    embedding_id: Optional[str] = None

    class Config:
        from_attributes = True


class MemorySearchRequest(BaseModel):
    query: str
    memory_type: Optional[MemoryType] = None
    limit: int = 10
    relevance_threshold: float = 0.5


class MemorySearchResponse(BaseModel):
    results: List[MemoryResponse]
    total: int


class MemoryGraphResponse(BaseModel):
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]


class SkillBase(BaseModel):
    name: str
    description: Optional[str] = None
    enabled: bool = True
    config: Dict[str, Any] = {}


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    description: Optional[str] = None
    enabled: Optional[bool] = None
    config: Optional[Dict[str, Any]] = None


class SkillResponse(SkillBase, TimestampMixin):
    id: str
    usage_count: int = 0
    last_used: Optional[datetime] = None

    class Config:
        from_attributes = True


class SkillExecutionRequest(BaseModel):
    skill: str
    params: Dict[str, Any] = {}


class SkillExecutionResponse(BaseModel):
    id: str
    skill: str
    params: Dict[str, Any]
    result: Optional[Dict[str, Any]] = None
    status: SkillStatus
    error_message: Optional[str] = None
    execution_time_ms: Optional[int] = None


class SkillLogResponse(BaseModel):
    id: str
    skill_id: str
    skill_name: str
    params: Dict[str, Any]
    result: Optional[Dict[str, Any]] = None
    status: SkillStatus
    execution_time_ms: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackCreate(BaseModel):
    rating: Literal[-1, 1]
    comment: Optional[str] = None


class FeedbackResponse(FeedbackCreate, TimestampMixin):
    id: str
    message_id: str

    class Config:
        from_attributes = True


class MetricsSnapshot(BaseModel):
    response_time_ms: float
    request_count: int
    error_count: int
    success_rate: float
    active_conversations: int
    memory_items: int
    cpu_usage: float
    memory_usage: float
    timestamp: datetime


class MetricsHistorical(BaseModel):
    response_times: List[float]
    timestamps: List[datetime]
    total_requests: int
    error_rate: float


class DashboardMetrics(BaseModel):
    realtime: MetricsSnapshot
    uptime_seconds: int
    model_info: Dict[str, Any]


class ModelConfig(BaseModel):
    name: str
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 0.9


class SettingsUpdate(BaseModel):
    theme: Optional[str] = None
    model: Optional[ModelConfig] = None
    thinking_level: Optional[int] = None
    memory_context_window: Optional[int] = None


class SettingsResponse(BaseModel):
    theme: str = "dark"
    model: ModelConfig
    thinking_level: int = 1
    memory_context_window: int = 10


class WSMessageType(str, Enum):
    CHAT_START = "chat.start"
    CHAT_TOKEN = "chat.token"
    CHAT_COMPLETE = "chat.complete"
    THINKING_START = "thinking.start"
    THINKING_STEP = "thinking.step"
    THINKING_COMPLETE = "thinking.complete"
    SKILL_EXECUTE = "skill.execute"
    SKILL_OUTPUT = "skill.output"
    METRICS_UPDATE = "metrics.update"
    PING = "ping"
    PONG = "pong"


class WSMessage(BaseModel):
    type: WSMessageType
    payload: Dict[str, Any] = {}
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    message_id: Optional[str] = None


class ChatCompletionRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    model: Optional[str] = None
    thinking_level: int = 1
    stream: bool = True


class ChatCompletionResponse(BaseModel):
    message_id: str
    conversation_id: str
    content: str
    thinking_process: Optional[ThinkingProcess] = None
    usage: Dict[str, int] = {}
    created_at: datetime


class HealthResponse(BaseModel):
    status: str
    version: str
    model_connected: bool
    database_connected: bool
    active_adapters: List[str]


ConversationWithMessages.model_rebuild()
