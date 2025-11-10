"""Workflow abstraction - Enterprise layer."""

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import Any

from .events import ChatEvent


class IWorkflow(ABC):
    """Abstract interface for chat workflows.

    This interface hides the specific workflow engine (LangGraph, custom, etc.)
    from the application layer.
    """

    @abstractmethod
    async def stream(
        self,
        message: str,
        thread_id: str,
    ) -> AsyncGenerator[ChatEvent, None]:
        """Stream chat responses.

        Args:
            message: User message
            thread_id: Conversation thread ID

        Yields:
            Chat events (content, tool calls, etc.)
        """
        pass
