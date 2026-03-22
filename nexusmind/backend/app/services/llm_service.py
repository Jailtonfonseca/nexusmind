"""LLM Service - Multi-Provider Factory for AI Language Models."""

import os
import json
import asyncio
import logging
from typing import Dict, List, Optional, Any, AsyncIterator, Union
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OLLAMA = "ollama"
    OPENAI = "openai"
    OPENROUTER = "openrouter"
    GEMINI = "gemini"
    GROQ = "groq"
    DEEPSEEK = "deepseek"
    ANTHROPIC = "anthropic"
    AZURE = "azure"


@dataclass
class LLMConfig:
    """Configuration for an LLM provider."""
    provider: LLMProvider
    model: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 0.9
    timeout: int = 120
    enabled: bool = True


@dataclass
class LLMResponse:
    """Standardized response from LLM providers."""
    content: str
    provider: LLMProvider
    model: str
    usage: Dict[str, int] = field(default_factory=dict)
    finish_reason: Optional[str] = None
    raw_response: Optional[Dict] = None


@dataclass
class ModelInfo:
    """Information about a model."""
    name: str
    provider: LLMProvider
    display_name: str
    description: str
    context_window: int
    supports_streaming: bool = True
    supports_functions: bool = False


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, config: LLMConfig):
        self.config = config
        self.provider = config.provider

    @abstractmethod
    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate a completion."""
        pass

    @abstractmethod
    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream completion tokens."""
        pass

    @abstractmethod
    async def list_models(self) -> List[ModelInfo]:
        """List available models for this provider."""
        pass

    @abstractmethod
    async def is_connected(self) -> bool:
        """Check if provider is connected and working."""
        pass

    def _prepare_messages(
        self,
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """Prepare messages format for chat API."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        return messages


class OllamaProvider(BaseLLMProvider):
    """Ollama provider for local models."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = config.base_url or "http://localhost:11434"
        self.model = config.model

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate completion using Ollama."""
        url = f"{self.base_url}/api/generate"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }

        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()

            return LLMResponse(
                content=data.get("response", ""),
                provider=self.provider,
                model=self.model,
                raw_response=data
            )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream completion using Ollama."""
        url = f"{self.base_url}/api/generate"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }

        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if "response" in data:
                                yield data["response"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[ModelInfo]:
        """List available Ollama models."""
        url = f"{self.base_url}/api/tags"

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url)
                response.raise_for_status()
                data = response.json()

                models = []
                for model in data.get("models", []):
                    models.append(ModelInfo(
                        name=model.get("name", ""),
                        provider=self.provider,
                        display_name=model.get("name", ""),
                        description=f"Ollama model: {model.get('name', '')}",
                        context_window=4096,  # Default, Ollama doesn't expose this
                        supports_streaming=True,
                        supports_functions=False
                    ))
                return models
        except Exception as e:
            logger.error(f"Failed to list Ollama models: {e}")
            return []

    async def is_connected(self) -> bool:
        """Check Ollama connection."""
        url = f"{self.base_url}/api/tags"

        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(url)
                return response.status_code == 200
        except Exception:
            return False


class OpenAIProvider(BaseLLMProvider):
    """OpenAI provider for GPT models."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = "https://api.openai.com/v1"
        self.api_key = config.api_key
        self.model = config.model

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate completion using OpenAI."""
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(
                url,
                json=payload,
                headers=self._get_headers()
            )
            response.raise_for_status()
            data = response.json()

            return LLMResponse(
                content=data["choices"][0]["message"]["content"],
                provider=self.provider,
                model=self.model,
                usage=data.get("usage", {}),
                finish_reason=data["choices"][0].get("finish_reason"),
                raw_response=data
            )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream completion using OpenAI."""
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream("POST", url, json=payload, headers=self._get_headers()) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line and line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[ModelInfo]:
        """List available OpenAI models."""
        return [
            ModelInfo(
                name="gpt-4-turbo-preview",
                provider=self.provider,
                display_name="GPT-4 Turbo",
                description="Most capable GPT-4 model with improved speed",
                context_window=128000,
                supports_streaming=True,
                supports_functions=True
            ),
            ModelInfo(
                name="gpt-4",
                provider=self.provider,
                display_name="GPT-4",
                description="Powerful GPT-4 model",
                context_window=8192,
                supports_streaming=True,
                supports_functions=True
            ),
            ModelInfo(
                name="gpt-3.5-turbo",
                provider=self.provider,
                display_name="GPT-3.5 Turbo",
                description="Fast and capable model",
                context_window=16385,
                supports_streaming=True,
                supports_functions=True
            ),
        ]

    async def is_connected(self) -> bool:
        """Check OpenAI API connection."""
        url = f"{self.base_url}/models"

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url, headers=self._get_headers())
                return response.status_code == 200
        except Exception:
            return False


class OpenRouterProvider(BaseLLMProvider):
    """OpenRouter provider for multiple model access."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = "https://openrouter.ai/api/v1"
        self.api_key = config.api_key
        self.model = config.model

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://nexusmind.local",
            "X-Title": "NexusMind"
        }

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(url, json=payload, headers=self._get_headers())
            response.raise_for_status()
            data = response.json()

            return LLMResponse(
                content=data["choices"][0]["message"]["content"],
                provider=self.provider,
                model=self.model,
                usage=data.get("usage", {}),
                finish_reason=data["choices"][0].get("finish_reason"),
                raw_response=data
            )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream("POST", url, json=payload, headers=self._get_headers()) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line and line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[ModelInfo]:
        """List popular OpenRouter models."""
        return [
            ModelInfo(name="anthropic/claude-3-opus", provider=self.provider, display_name="Claude 3 Opus", description="Anthropic's most powerful model", context_window=200000, supports_streaming=True),
            ModelInfo(name="anthropic/claude-3-sonnet", provider=self.provider, display_name="Claude 3 Sonnet", description="Balanced performance and speed", context_window=200000, supports_streaming=True),
            ModelInfo(name="google/gemini-pro-1.5", provider=self.provider, display_name="Gemini Pro 1.5", description="Google's advanced model", context_window=1000000, supports_streaming=True),
            ModelInfo(name="meta-llama/llama-3-70b-instruct", provider=self.provider, display_name="Llama 3 70B", description="Open source 70B model", context_window=8192, supports_streaming=True),
            ModelInfo(name="mistralai/mixtral-8x7b-instruct", provider=self.provider, display_name="Mixtral 8x7B", description="Mixture of experts model", context_window=32000, supports_streaming=True),
        ]

    async def is_connected(self) -> bool:
        url = f"{self.base_url}/models"
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url, headers=self._get_headers())
                return response.status_code == 200
        except Exception:
            return False


class GeminiProvider(BaseLLMProvider):
    """Google Gemini provider."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.api_key = config.api_key
        self.model = config.model

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        url = f"{self.base_url}/models/{self.model}:generateContent"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        contents = [{"parts": [{"text": prompt}]}]
        if system_prompt:
            contents.insert(0, {"parts": [{"text": system_prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            }
        }

        params = {"key": self.api_key}

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(url, json=payload, params=params)
            response.raise_for_status()
            data = response.json()

            content = ""
            if "candidates" in data and len(data["candidates"]) > 0:
                parts = data["candidates"][0].get("content", {}).get("parts", [])
                content = "".join(p.get("text", "") for p in parts)

            return LLMResponse(
                content=content,
                provider=self.provider,
                model=self.model,
                usage=data.get("usageMetadata", {}),
                raw_response=data
            )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        url = f"{self.base_url}/models/{self.model}:streamGenerateContent"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        contents = [{"parts": [{"text": prompt}]}]

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            }
        }

        params = {"key": self.api_key}

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream("POST", url, json=payload, params=params) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if "candidates" in data and len(data["candidates"]) > 0:
                                parts = data["candidates"][0].get("content", {}).get("parts", [])
                                for p in parts:
                                    if "text" in p:
                                        yield p["text"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[ModelInfo]:
        return [
            ModelInfo(name="gemini-1.5-pro", provider=self.provider, display_name="Gemini 1.5 Pro", description="Most capable Gemini model", context_window=1000000, supports_streaming=True),
            ModelInfo(name="gemini-1.5-flash", provider=self.provider, display_name="Gemini 1.5 Flash", description="Fast and efficient", context_window=1000000, supports_streaming=True),
            ModelInfo(name="gemini-1.0-pro", provider=self.provider, display_name="Gemini 1.0 Pro", description="Standard Gemini model", context_window=32768, supports_streaming=True),
        ]

    async def is_connected(self) -> bool:
        url = f"{self.base_url}/models?key={self.api_key}"
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url)
                return response.status_code == 200
        except Exception:
            return False


class GroqProvider(BaseLLMProvider):
    """Groq provider for fast inference."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = "https://api.groq.com/openai/v1"
        self.api_key = config.api_key
        self.model = config.model

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(url, json=payload, headers=self._get_headers())
            response.raise_for_status()
            data = response.json()

            return LLMResponse(
                content=data["choices"][0]["message"]["content"],
                provider=self.provider,
                model=self.model,
                usage=data.get("usage", {}),
                finish_reason=data["choices"][0].get("finish_reason"),
                raw_response=data
            )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream("POST", url, json=payload, headers=self._get_headers()) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line and line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[ModelInfo]:
        return [
            ModelInfo(name="mixtral-8x7b-32768", provider=self.provider, display_name="Mixtral 8x7B", description="Fast mixture of experts", context_window=32768, supports_streaming=True),
            ModelInfo(name="llama-3.1-8b-instant", provider=self.provider, display_name="Llama 3.1 8B", description="Fast open model", context_window=8192, supports_streaming=True),
            ModelInfo(name="llama3-70b-8192", provider=self.provider, display_name="Llama 3 70B", description="Powerful open model", context_window=8192, supports_streaming=True),
            ModelInfo(name="gemma2-9b-it", provider=self.provider, display_name="Gemma 2 9B", description="Google's efficient model", context_window=8192, supports_streaming=True),
        ]

    async def is_connected(self) -> bool:
        url = f"{self.base_url}/models"
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url, headers=self._get_headers())
                return response.status_code == 200
        except Exception:
            return False


class DeepSeekProvider(BaseLLMProvider):
    """DeepSeek provider for coding and reasoning."""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = "https://api.deepseek.com/v1"
        self.api_key = config.api_key
        self.model = config.model

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(url, json=payload, headers=self._get_headers())
            response.raise_for_status()
            data = response.json()

            return LLMResponse(
                content=data["choices"][0]["message"]["content"],
                provider=self.provider,
                model=self.model,
                usage=data.get("usage", {}),
                finish_reason=data["choices"][0].get("finish_reason"),
                raw_response=data
            )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        url = f"{self.base_url}/chat/completions"
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        payload = {
            "model": self.model,
            "messages": self._prepare_messages(prompt, system_prompt),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
        }

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream("POST", url, json=payload, headers=self._get_headers()) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line and line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[ModelInfo]:
        return [
            ModelInfo(name="deepseek-chat", provider=self.provider, display_name="DeepSeek Chat", description="General purpose chat model", context_window=64000, supports_streaming=True),
            ModelInfo(name="deepseek-coder", provider=self.provider, display_name="DeepSeek Coder", description="Specialized for code generation", context_window=64000, supports_streaming=True),
        ]

    async def is_connected(self) -> bool:
        url = f"{self.base_url}/models"
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(url, headers=self._get_headers())
                return response.status_code == 200
        except Exception:
            return False


class LLMService:
    """Factory service for managing multiple LLM providers."""

    PROVIDER_CLASSES = {
        LLMProvider.OLLAMA: OllamaProvider,
        LLMProvider.OPENAI: OpenAIProvider,
        LLMProvider.OPENROUTER: OpenRouterProvider,
        LLMProvider.GEMINI: GeminiProvider,
        LLMProvider.GROQ: GroqProvider,
        LLMProvider.DEEPSEEK: DeepSeekProvider,
    }

    def __init__(self):
        self.providers: Dict[LLMProvider, BaseLLMProvider] = {}
        self.active_provider: Optional[LLMProvider] = None
        self._configs: Dict[LLMProvider, LLMConfig] = {}
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize all configured providers."""
        # Ollama (local, no API key needed)
        ollama_config = LLMConfig(
            provider=LLMProvider.OLLAMA,
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=settings.ollama_temperature,
            max_tokens=settings.ollama_max_tokens,
            enabled=True
        )
        self._configs[LLMProvider.OLLAMA] = ollama_config
        if ollama_config.enabled:
            self.providers[LLMProvider.OLLAMA] = OllamaProvider(ollama_config)
            self.active_provider = LLMProvider.OLLAMA

        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            openai_config = LLMConfig(
                provider=LLMProvider.OPENAI,
                model=os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview"),
                api_key=os.getenv("OPENAI_API_KEY"),
                temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", "2048")),
                enabled=True
            )
            self._configs[LLMProvider.OPENAI] = openai_config
            self.providers[LLMProvider.OPENAI] = OpenAIProvider(openai_config)

        # OpenRouter
        if os.getenv("OPENROUTER_API_KEY"):
            openrouter_config = LLMConfig(
                provider=LLMProvider.OPENROUTER,
                model=os.getenv("OPENROUTER_MODEL", "anthropic/claude-3-opus"),
                api_key=os.getenv("OPENROUTER_API_KEY"),
                temperature=float(os.getenv("OPENROUTER_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("OPENROUTER_MAX_TOKENS", "2048")),
                enabled=True
            )
            self._configs[LLMProvider.OPENROUTER] = openrouter_config
            self.providers[LLMProvider.OPENROUTER] = OpenRouterProvider(openrouter_config)

        # Gemini
        if os.getenv("GEMINI_API_KEY"):
            gemini_config = LLMConfig(
                provider=LLMProvider.GEMINI,
                model=os.getenv("GEMINI_MODEL", "gemini-1.5-pro"),
                api_key=os.getenv("GEMINI_API_KEY"),
                temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("GEMINI_MAX_TOKENS", "2048")),
                enabled=True
            )
            self._configs[LLMProvider.GEMINI] = gemini_config
            self.providers[LLMProvider.GEMINI] = GeminiProvider(gemini_config)

        # Groq
        if os.getenv("GROQ_API_KEY"):
            groq_config = LLMConfig(
                provider=LLMProvider.GROQ,
                model=os.getenv("GROQ_MODEL", "mixtral-8x7b-32768"),
                api_key=os.getenv("GROQ_API_KEY"),
                temperature=float(os.getenv("GROQ_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("GROQ_MAX_TOKENS", "2048")),
                enabled=True
            )
            self._configs[LLMProvider.GROQ] = groq_config
            self.providers[LLMProvider.GROQ] = GroqProvider(groq_config)

        # DeepSeek
        if os.getenv("DEEPSEEK_API_KEY"):
            deepseek_config = LLMConfig(
                provider=LLMProvider.DEEPSEEK,
                model=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                temperature=float(os.getenv("DEEPSEEK_TEMPERATURE", "0.7")),
                max_tokens=int(os.getenv("DEEPSEEK_MAX_TOKENS", "2048")),
                enabled=True
            )
            self._configs[LLMProvider.DEEPSEEK] = deepseek_config
            self.providers[LLMProvider.DEEPSEEK] = DeepSeekProvider(deepseek_config)

    def set_active_provider(self, provider: LLMProvider):
        """Set the active provider."""
        if provider in self.providers:
            self.active_provider = provider
        else:
            raise ValueError(f"Provider {provider} not available")

    def get_active_provider(self) -> Optional[BaseLLMProvider]:
        """Get the active provider instance."""
        if self.active_provider and self.active_provider in self.providers:
            return self.providers[self.active_provider]
        return None

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        provider: Optional[LLMProvider] = None,
        **kwargs
    ) -> LLMResponse:
        """Generate completion using specified or active provider."""
        target_provider = provider or self.active_provider
        if not target_provider or target_provider not in self.providers:
            raise ValueError("No active provider available")

        return await self.providers[target_provider].complete(
            prompt=prompt,
            system_prompt=system_prompt,
            **kwargs
        )

    async def stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        provider: Optional[LLMProvider] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream completion using specified or active provider."""
        target_provider = provider or self.active_provider
        if not target_provider or target_provider not in self.providers:
            raise ValueError("No active provider available")

        async for token in self.providers[target_provider].stream(
            prompt=prompt,
            system_prompt=system_prompt,
            **kwargs
        ):
            yield token

    async def list_models(self, provider: Optional[LLMProvider] = None) -> List[Dict[str, Any]]:
        """List models from specified provider or all providers."""
        result = []

        providers_to_check = [provider] if provider else list(self.providers.keys())

        for p in providers_to_check:
            if p in self.providers:
                try:
                    models = await self.providers[p].list_models()
                    for model in models:
                        result.append({
                            "name": model.name,
                            "provider": model.provider.value,
                            "display_name": model.display_name,
                            "description": model.description,
                            "context_window": model.context_window,
                            "supports_streaming": model.supports_streaming,
                            "supports_functions": model.supports_functions,
                            "is_active": p == self.active_provider
                        })
                except Exception as e:
                    logger.error(f"Failed to list models for {p}: {e}")

        return result

    async def is_connected(self, provider: Optional[LLMProvider] = None) -> bool:
        """Check if specified provider or active provider is connected."""
        target_provider = provider or self.active_provider
        if not target_provider or target_provider not in self.providers:
            return False
        return await self.providers[target_provider].is_connected()

    def get_available_providers(self) -> List[Dict[str, Any]]:
        """Get list of available providers with their status."""
        result = []
        for provider_type, provider_instance in self.providers.items():
            result.append({
                "type": provider_type.value,
                "name": provider_type.value.title(),
                "model": self._configs[provider_type].model if provider_type in self._configs else "",
                "is_active": provider_type == self.active_provider,
                "has_api_key": bool(self._configs[provider_type].api_key)
            })
        return result

    async def close(self):
        """Cleanup resources."""
        pass

    @property
    def base_url(self) -> str:
        """Get base URL of active provider."""
        if self.active_provider == LLMProvider.OLLAMA:
            return settings.ollama_base_url
        return ""

    @property
    def model(self) -> str:
        """Get current model name."""
        if self.active_provider and self.active_provider in self._configs:
            return self._configs[self.active_provider].model
        return settings.ollama_model


# Global service instance
llm_service = LLMService()


def get_llm_service() -> LLMService:
    """Get LLM service instance."""
    return llm_service
