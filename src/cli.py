"""CLI interface for LangGraph samples - Clean Architecture version."""

import asyncio
import os
import sys

import click
from dotenv import load_dotenv

from .adapter.google_chat_model import GoogleChatModel
from .adapter.langgraph_workflow import LangGraphWorkflow
from .application.process_chat import ProcessChatInput, ProcessChatUseCase
from .enterprise.events import ContentEvent, EndEvent, ToolCallEvent
from .tools import TOOL_FUNCTIONS, TOOLS

# Load environment variables
load_dotenv()


def check_api_key():
    """Check if Google API key is set."""
    if not os.getenv("GOOGLE_API_KEY"):
        click.echo(click.style("エラー: GOOGLE_API_KEYが設定されていません", fg="red"))
        click.echo("export GOOGLE_API_KEY=... を実行してください")
        sys.exit(1)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """LangGraph Sample - Clean Architecture version.

    各サンプルを実行して、クリーンアーキテクチャとLangGraphの統合を学習できます。
    """
    pass


@cli.command()
def chat():
    """Run simple chat example.

    基本的なチャットボットを実行します（クリーンアーキテクチャ版）。
    - Enterprise層: 抽象インターフェース
    - Application層: ユースケース
    - Adapter層: LangGraph実装
    """
    check_api_key()

    click.echo(click.style("Starting Simple Chat (Clean Architecture)...\n", fg="green"))
    click.echo("=" * 60)
    click.echo("Simple Chat Example - Clean Architecture")
    click.echo("=" * 60)
    click.echo("会話を始めましょう！（'exit'で終了）\n")

    # Dependency Injection (manual, no DI container)
    # Adapter layer - concrete implementations
    chat_model = GoogleChatModel(
        model=os.getenv("GOOGLE_MODEL", "gemini-2.0-flash-exp"),
        temperature=0.7,
    )
    workflow = LangGraphWorkflow(chat_model=chat_model)

    # Application layer - use case
    use_case = ProcessChatUseCase(workflow=workflow)

    # Thread ID
    thread_id = "clean-chat-session-1"

    # Chat loop
    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("\nチャットを終了します。さようなら！")
            break

        if not user_input:
            continue

        # Execute use case
        try:
            print("AI: ", end="", flush=True)

            input_data = ProcessChatInput(
                message=user_input,
                thread_id=thread_id,
            )

            # Stream events
            async def run_chat():
                async for event in use_case.execute(input_data):
                    if isinstance(event, ContentEvent):
                        print(event.content)
                    elif isinstance(event, EndEvent):
                        pass  # End of stream

            asyncio.run(run_chat())

        except Exception as e:
            print(f"エラーが発生しました: {e}")

        print()  # Newline


@cli.command()
def agent():
    """Run agent with tools example.

    ツールを使用するエージェントを実行します（クリーンアーキテクチャ版）。
    - LangChainの具体的な型はAdapter層に隠蔽
    - Application層はドメインイベントのみを扱う
    """
    check_api_key()

    click.echo(click.style("Starting Agent with Tools (Clean Architecture)...\n", fg="green"))
    click.echo("=" * 60)
    click.echo("Agent with Tools Example - Clean Architecture")
    click.echo("=" * 60)
    click.echo("利用可能なツール:")
    click.echo("  - calculator: 計算を実行")
    click.echo("  - get_current_time: 現在時刻を取得")
    click.echo("  - get_weather: 天気情報を取得")
    click.echo("  - search_info: 情報を検索")
    click.echo("\n会話を始めましょう！（'exit'で終了）\n")

    # Dependency Injection (manual)
    # Adapter layer
    chat_model = GoogleChatModel(
        model=os.getenv("GOOGLE_MODEL", "gemini-2.0-flash-exp"),
        temperature=0.7,
    )
    workflow = LangGraphWorkflow(
        chat_model=chat_model,
        tools=TOOLS,
        tool_functions=TOOL_FUNCTIONS,
    )

    # Application layer
    use_case = ProcessChatUseCase(workflow=workflow)

    # Thread ID
    thread_id = "clean-agent-session-1"

    # Chat loop
    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("\nエージェントを終了します。さようなら！")
            break

        if not user_input:
            continue

        # Execute use case
        try:
            print("AI: ", end="", flush=True)

            input_data = ProcessChatInput(
                message=user_input,
                thread_id=thread_id,
            )

            # Stream events
            async def run_agent():
                content_printed = False
                async for event in use_case.execute(input_data):
                    if isinstance(event, ToolCallEvent):
                        # Tool call event
                        if not content_printed:
                            print()  # Newline before tool output
                        print(f"  [ツール実行] {event.tool_name}({event.tool_args})")
                    elif isinstance(event, ContentEvent):
                        # Content event
                        if not content_printed:
                            content_printed = True
                        print(event.content)
                    elif isinstance(event, EndEvent):
                        pass  # End of stream

            asyncio.run(run_agent())

        except Exception as e:
            print(f"エラーが発生しました: {e}")

        print()  # Newline


@cli.command()
def explain():
    """Explain the Clean Architecture design.

    このサンプルのクリーンアーキテクチャ設計を説明します。
    """
    click.echo(click.style("\n=== Clean Architecture Design ===\n", fg="cyan", bold=True))

    click.echo(click.style("📁 Directory Structure:", fg="yellow", bold=True))
    click.echo("""
src/
├── enterprise/           # Domain layer (abstractions)
│   ├── chat_model.py    # ChatModel abstract interface
│   ├── workflow.py      # Workflow abstract interface
│   └── events.py        # Domain events (ContentEvent, ToolCallEvent, etc.)
│
├── application/          # Use case layer
│   └── process_chat.py  # ProcessChatUseCase
│
├── adapter/              # Infrastructure layer (concrete implementations)
│   ├── google_chat_model.py    # Google Gemini implementation
│   └── langgraph_workflow.py   # LangGraph workflow implementation
│
└── cli_refactored.py     # Entry point (manual DI)
""")

    click.echo(click.style("\n🔄 Dependency Flow:", fg="yellow", bold=True))
    click.echo("""
[CLI Layer]
    ↓ creates & injects
[Adapter Layer] GoogleChatModel, LangGraphWorkflow
    ↓ implements
[Enterprise Layer] ChatModel (abstract), IWorkflow (abstract)
    ↑ depends on
[Application Layer] ProcessChatUseCase
    ↑ uses
[CLI Layer]
""")

    click.echo(click.style("\n✨ Key Benefits:", fg="yellow", bold=True))
    click.echo("""
1. Dependency Inversion:
   - Application layer depends on abstractions, not concrete implementations
   - Easy to swap LangGraph with another workflow engine

2. No LangChain Leakage:
   - Application layer never imports LangChain directly
   - Domain events (ContentEvent) hide LangChain types (AIMessage)

3. Testability:
   - Mock ChatModel and IWorkflow for testing
   - No external API calls needed in tests

4. Lightweight DI:
   - No DI container required
   - Simple manual injection in CLI layer
""")

    click.echo(click.style("\n📚 Without Clean Architecture:", fg="yellow", bold=True))
    click.echo("""
Typical Implementation (Anti-pattern):
  ❌ Direct LangChain imports in business logic
  ❌ ChatGoogleGenerativeAI hardcoded
  ❌ Difficult to test without API key
  ❌ Provider change requires modifying multiple files

This Implementation (Clean Architecture):
  ✅ LangChain hidden in Adapter layer
  ✅ Abstract interfaces in Enterprise layer
  ✅ Easy to mock and test
  ✅ Provider change only affects Adapter layer
""")


if __name__ == "__main__":
    cli()
