"""Configuration management for NexusMind backend."""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server Configuration
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    debug: bool = Field(default=False, alias="DEBUG")

    # LLM Configuration (Ollama - Default)
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="llama3.2:latest", alias="OLLAMA_MODEL")
    ollama_temperature: float = Field(default=0.7, alias="OLLAMA_TEMPERATURE")
    ollama_max_tokens: int = Field(default=2048, alias="OLLAMA_MAX_TOKENS")
    embedding_model: str = Field(default="nomic-embed-text:latest", alias="EMBEDDING_MODEL")

    # Active Provider Selection
    active_provider: str = Field(default="ollama", alias="ACTIVE_PROVIDER")

    # Orange Pi 3B Optimizations
    max_workers: int = Field(default=2, alias="MAX_WORKERS")
    max_concurrent_requests: int = Field(default=4, alias="MAX_CONCURRENT_REQUESTS")
    request_timeout: int = Field(default=120, alias="REQUEST_TIMEOUT")
    cache_enabled: bool = Field(default=True, alias="CACHE_ENABLED")
    cache_ttl: int = Field(default=3600, alias="CACHE_TTL")
    ollama_keep_alive: int = Field(default=300, alias="OLLAMA_KEEP_ALIVE")
    ollama_num_parallel: int = Field(default=2, alias="OLLAMA_NUM_PARALLEL")
    stream_buffer_size: int = Field(default=64, alias="STREAM_BUFFER_SIZE")
    max_memory_mb: int = Field(default=2048, alias="MAX_MEMORY_MB")
    cpu_limit: int = Field(default=4, alias="CPU_LIMIT")

    # Database Configuration
    database_url: str = Field(default="sqlite:///./nexusmind.db", alias="DATABASE_URL")

    # Redis Configuration
    redis_url: str = Field(default="redis://localhost:6379", alias="REDIS_URL")

    # Vector Database Configuration
    qdrant_host: str = Field(default="localhost", alias="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, alias="QDRANT_PORT")
    qdrant_collection: str = Field(default="nexusmind_memories", alias="QDRANT_COLLECTION")
    vector_dimension: int = Field(default=768, alias="VECTOR_DIMENSION")

    # Memory Configuration
    memory_context_window: int = Field(default=10, alias="MEMORY_CONTEXT_WINDOW")

    # Execution Configuration
    sandbox_execution_timeout: int = Field(default=30, alias="SANDBOX_EXECUTION_TIMEOUT")
    max_parallel_tasks: int = Field(default=5, alias="MAX_PARALLEL_TASKS")

    # Thinking Configuration
    default_thinking_level: int = Field(default=1, alias="DEFAULT_THINKING_LEVEL")
    max_thinking_depth: int = Field(default=3, alias="MAX_THINKING_DEPTH")

    # Paths
    base_dir: Path = Path(__file__).resolve().parent.parent.parent
    data_dir: Path = base_dir / "data"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings
