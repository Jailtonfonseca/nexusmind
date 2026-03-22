"""Thinking Service - Deep Thinking Engine."""

import time
from typing import List, Optional, Dict, Any, AsyncIterator
from dataclasses import dataclass, field

from app.models.schemas import ThinkingLevel, ThinkingStep, ThinkingProcess


@dataclass
class ThinkingState:
    """State for thinking process."""
    level: ThinkingLevel
    steps: List[ThinkingStep] = field(default_factory=list)
    start_time: float = field(default_factory=time.time)
    current_phase: str = ""

    def add_step(self, phase: str, content: str):
        """Add a thinking step."""
        step = ThinkingStep(
            step=len(self.steps) + 1,
            phase=phase,
            content=content,
            duration_ms=int((time.time() - self.start_time) * 1000)
        )
        self.steps.append(step)
        self.current_phase = phase

    def get_process(self) -> ThinkingProcess:
        """Get thinking process result."""
        return ThinkingProcess(
            level=self.level,
            steps=self.steps,
            total_duration_ms=int((time.time() - self.start_time) * 1000)
        )


class ThinkingService:
    """Service for deep thinking capabilities."""

    PHASE_LABELS = {
        "analyzing": "Analyzing Request",
        "context": "Retrieving Context",
        "reasoning": "Reasoning Through Problem",
        "verification": "Verifying Reasoning",
        "synthesizing": "Synthesizing Response",
        "finalizing": "Finalizing Answer",
    }

    async def create_thinking_state(
        self,
        level: ThinkingLevel,
        user_message: str
    ) -> ThinkingState:
        """Create initial thinking state."""
        state = ThinkingState(level=level)

        if level >= ThinkingLevel.STANDARD:
            state.add_step(
                "analyzing",
                f"Analyzing the user's request: {user_message[:100]}..."
            )

        return state

    async def think(
        self,
        user_message: str,
        context: List[str],
        level: ThinkingLevel = ThinkingLevel.STANDARD,
        llm_service=None
    ) -> ThinkingProcess:
        """Execute deep thinking process."""
        state = await self.create_thinking_state(level, user_message)

        if level >= ThinkingLevel.STANDARD and llm_service:
            # Context retrieval phase
            if context:
                state.add_step(
                    "context",
                    f"Found {len(context)} relevant context items from memory"
                )

            # Reasoning phase based on depth level
            if level >= ThinkingLevel.DEEP:
                reasoning_prompt = f"""Analyze this request deeply:
Request: {user_message}

Break down the request into:
1. Core intent (what the user really wants)
2. Implicit needs (what's not explicitly stated)
3. Potential challenges or edge cases
4. Supporting context needed

Provide a structured analysis."""

                result = await llm_service.complete(
                    reasoning_prompt,
                    temperature=0.7
                )
                state.add_step("reasoning", f"Deep analysis: {result[:200]}...")

            if level >= ThinkingLevel.COMPREHENSIVE:
                # Verification phase
                verification_prompt = f"""Review this reasoning for potential issues:
{state.steps[-1].content if state.steps else 'No reasoning yet'}

Check for:
1. Logical fallacies
2. Missing information
3. Alternative interpretations
4. Confidence level

Provide verification notes."""

                result = await llm_service.complete(
                    verification_prompt,
                    temperature=0.5
                )
                state.add_step("verification", f"Verification: {result[:200]}...")

                # Synthesis phase
                state.add_step(
                    "synthesizing",
                    "Combining analysis, context, and verification into coherent response"
                )

        state.add_step("finalizing", "Ready to generate response")

        return state.get_process()

    async def stream_thinking_steps(
        self,
        user_message: str,
        context: List[str],
        level: ThinkingLevel = ThinkingLevel.STANDARD,
        llm_service=None
    ) -> AsyncIterator[ThinkingStep]:
        """Stream thinking steps as they are generated."""
        state = ThinkingState(level=level)

        # Analysis step
        await self._simulate_think()
        step = ThinkingStep(
            step=1,
            phase="analyzing",
            content=f"Analyzing request: {user_message[:50]}..."
        )
        state.steps.append(step)
        yield step

        if level >= ThinkingLevel.STANDARD:
            # Context step
            await self._simulate_think()
            context_info = f"Found {len(context)} relevant memories" if context else "No additional context needed"
            step = ThinkingStep(
                step=2,
                phase="context",
                content=context_info
            )
            state.steps.append(step)
            yield step

        if level >= ThinkingLevel.DEEP and llm_service:
            # Reasoning step
            await self._simulate_think()
            reasoning_prompt = f"Analyze this request: {user_message}"
            result = await llm_service.complete(reasoning_prompt, temperature=0.6)
            step = ThinkingStep(
                step=3,
                phase="reasoning",
                content=f"Reasoning: {result[:150]}..."
            )
            state.steps.append(step)
            yield step

        if level >= ThinkingLevel.COMPREHENSIVE:
            # Verification step
            await self._simulate_think()
            step = ThinkingStep(
                step=4,
                phase="verification",
                content="Verifying logical consistency and completeness"
            )
            state.steps.append(step)
            yield step

    async def _simulate_think(self):
        """Simulate thinking delay."""
        import asyncio
        await asyncio.sleep(0.1)

    def get_thinking_prompt(
        self,
        user_message: str,
        context: List[str],
        level: ThinkingLevel
    ) -> str:
        """Generate appropriate system prompt based on thinking level."""
        context_str = "\n".join(f"- {c}" for c in context) if context else "No additional context"

        base_prompt = f"""You are NexusMind, an AI assistant with deep thinking capabilities.

User Request: {user_message}

Relevant Context:
{context_str}

"""

        if level == ThinkingLevel.INSTANT:
            return base_prompt + "Provide a direct, concise response."
        elif level == ThinkingLevel.STANDARD:
            return base_prompt + "Provide a thoughtful response with brief reasoning."
        elif level == ThinkingLevel.DEEP:
            return base_prompt + "Provide a comprehensive response with detailed analysis."
        else:  # COMPREHENSIVE
            return base_prompt + """Provide an exhaustive response that:
1. Analyzes the core request thoroughly
2. Considers multiple perspectives
3. Verifies reasoning logic
4. Provides well-supported conclusions"""


# Global thinking service instance
thinking_service = ThinkingService()


def get_thinking_service() -> ThinkingService:
    """Get thinking service instance."""
    return thinking_service
