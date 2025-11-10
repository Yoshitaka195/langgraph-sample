"""Chat model abstraction - Enterprise layer."""

from abc import ABC, abstractmethod
from typing import Any


class ChatModel(ABC):
    """Abstract interface for chat models.

    This interface hides the specific LLM provider (OpenAI, Google, Anthropic, etc.)
    from the business logic layer.
    """

    @abstractmethod
    def invoke(self, messages: list[Any]) -> Any:
        """Send messages to the chat model and get a response.

        Args:
            messages: List of messages to send

        Returns:
            Response from the chat model
        """
        pass

    @abstractmethod
    def bind_tools(self, tools: list[dict]) -> "ChatModel":
        """Bind tools to the chat model.

        Args:
            tools: List of tool definitions

        Returns:
            Chat model with bound tools
        """
        pass