"""Process chat use case - Application layer."""

from collections.abc import AsyncGenerator
from dataclasses import dataclass

from ..enterprise.events import ChatEvent
from ..enterprise.workflow import IWorkflow


@dataclass
class ProcessChatInput:
    """Input for process chat use case."""

    message: str
    thread_id: str


class ProcessChatUseCase:
    """Use case for processing chat messages.

    This use case is independent of specific LLM providers or workflow engines.
    It only depends on abstract interfaces (IWorkflow).
    """

    def __init__(self, workflow: IWorkflow):
        """Initialize use case.

        Args:
            workflow: Workflow implementation (injected)
        """
        self.workflow = workflow

    async def execute(
        self, input: ProcessChatInput
    ) -> AsyncGenerator[ChatEvent, None]:
        """Execute chat processing.

        Args:
            input: Chat input

        Yields:
            Chat events
        """
        async for event in self.workflow.stream(
            message=input.message,
            thread_id=input.thread_id,
        ):
            yield event