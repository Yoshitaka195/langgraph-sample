"""Domain events - Enterprise layer."""

from dataclasses import dataclass
from typing import Any


@dataclass
class ChatEvent:
    """Base class for chat events."""

    pass


@dataclass
class ContentEvent(ChatEvent):
    """Content event containing AI response."""

    content: str


@dataclass
class ToolCallEvent(ChatEvent):
    """Tool call event."""

    tool_name: str
    tool_args: dict[str, Any]


@dataclass
class EndEvent(ChatEvent):
    """End of conversation event."""

    pass