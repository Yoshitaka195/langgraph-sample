"""Google Gemini chat model implementation - Adapter layer."""

from typing import Any

from langchain_google_genai import ChatGoogleGenerativeAI

from ..enterprise.chat_model import ChatModel


class GoogleChatModel(ChatModel):
    """Google Gemini implementation of ChatModel interface.

    This class wraps LangChain's ChatGoogleGenerativeAI,
    hiding its details from the enterprise layer.
    """

    def __init__(self, model: str = "gemini-2.0-flash-exp", temperature: float = 0.7):
        """Initialize Google Gemini chat model.

        Args:
            model: Model name
            temperature: Temperature for response generation
        """
        self._model = ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
        )

    def invoke(self, messages: list[Any]) -> Any:
        """Send messages to Google Gemini and get a response.

        Args:
            messages: List of messages (LangChain format)

        Returns:
            Response from Gemini
        """
        return self._model.invoke(messages)

    def bind_tools(self, tools: list[dict]) -> "GoogleChatModel":
        """Bind tools to the Google Gemini model.

        Args:
            tools: List of tool definitions

        Returns:
            New instance with bound tools
        """
        bound_model = GoogleChatModel.__new__(GoogleChatModel)
        bound_model._model = self._model.bind_tools(tools)
        return bound_model
