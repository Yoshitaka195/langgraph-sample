"""LangGraph workflow implementation - Adapter layer."""

from collections.abc import AsyncGenerator
from typing import Annotated, Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, add_messages
from typing_extensions import TypedDict

from ..enterprise.chat_model import ChatModel
from ..enterprise.events import ChatEvent, ContentEvent, EndEvent, ToolCallEvent
from ..enterprise.workflow import IWorkflow


class State(TypedDict):
    """State for LangGraph workflow."""

    messages: Annotated[list[BaseMessage], add_messages]


class LangGraphWorkflow(IWorkflow):
    """LangGraph implementation of Workflow interface.

    This class encapsulates LangGraph's complexity,
    exposing only a simple streaming interface to the application layer.
    """

    def __init__(
        self,
        chat_model: ChatModel,
        tools: list[dict] | None = None,
        tool_functions: dict[str, Any] | None = None,
    ):
        """Initialize LangGraph workflow.

        Args:
            chat_model: Chat model to use
            tools: Tool definitions (optional)
            tool_functions: Tool function implementations (optional)
        """
        self.chat_model = chat_model
        self.tools = tools or []
        self.tool_functions = tool_functions or {}
        self._graph = self._build_graph()

    def _build_graph(self):
        """Build LangGraph workflow.

        Returns:
            Compiled LangGraph
        """
        workflow = StateGraph(State)

        # Add agent node
        workflow.add_node("agent", self._agent_node)

        # Add tool node if tools are provided
        if self.tools:
            workflow.add_node("tools", self._tool_node)

            # Entry point
            workflow.set_entry_point("agent")

            # Conditional edges
            workflow.add_conditional_edges(
                "agent",
                self._should_continue,
                {
                    "tools": "tools",
                    "end": "__end__",
                },
            )

            # Tool -> Agent edge
            workflow.add_edge("tools", "agent")
        else:
            # Simple workflow without tools
            workflow.set_entry_point("agent")
            workflow.set_finish_point("agent")

        # Compile with memory
        memory = MemorySaver()
        return workflow.compile(checkpointer=memory)

    def _agent_node(self, state: State) -> dict:
        """Agent node that invokes the chat model.

        Args:
            state: Current state

        Returns:
            Updated state with AI response
        """
        if self.tools:
            model_with_tools = self.chat_model.bind_tools(self.tools)
            response = model_with_tools.invoke(state["messages"])
        else:
            response = self.chat_model.invoke(state["messages"])

        return {"messages": [response]}

    def _tool_node(self, state: State) -> dict:
        """Tool node that executes tools.

        Args:
            state: Current state

        Returns:
            Updated state with tool results
        """
        last_message = state["messages"][-1]

        if not isinstance(last_message, AIMessage) or not last_message.tool_calls:
            return {"messages": []}

        tool_messages = []

        for tool_call in last_message.tool_calls:
            tool_name = tool_call["name"]
            tool_input = tool_call["args"]

            # Execute tool
            if tool_name in self.tool_functions:
                func = self.tool_functions[tool_name]
                try:
                    result = func(**tool_input)
                except Exception as e:
                    result = f"Tool execution error: {str(e)}"
            else:
                result = f"Tool '{tool_name}' not found"

            # Create tool message
            tool_message = ToolMessage(
                content=result,
                tool_call_id=tool_call["id"],
            )
            tool_messages.append(tool_message)

        return {"messages": tool_messages}

    def _should_continue(self, state: State) -> str:
        """Determine next node.

        Args:
            state: Current state

        Returns:
            Next node name
        """
        last_message = state["messages"][-1]

        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"

        return "end"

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
            Domain events (ContentEvent, ToolCallEvent, EndEvent)
        """
        config = {"configurable": {"thread_id": thread_id}}
        user_message = HumanMessage(content=message)

        async for event in self._graph.astream(
            {"messages": [user_message]},
            config,
            stream_mode="values",
        ):
            last_message = event["messages"][-1]

            # Convert LangChain messages to domain events
            if isinstance(last_message, AIMessage):
                # Tool calls
                if last_message.tool_calls:
                    for tool_call in last_message.tool_calls:
                        yield ToolCallEvent(
                            tool_name=tool_call["name"],
                            tool_args=tool_call["args"],
                        )
                # Final response
                elif last_message.content:
                    yield ContentEvent(content=last_message.content)

        yield EndEvent()
