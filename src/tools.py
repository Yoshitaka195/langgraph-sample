"""Common tools for LangGraph examples."""

import json
from datetime import datetime
from typing import Any


def calculator(expression: str) -> str:
    """Calculate a mathematical expression.

    Args:
        expression: Mathematical expression to evaluate (e.g., "2 + 2", "10 * 5")

    Returns:
        Result of the calculation as a string
    """
    try:
        # Safe evaluation - only allow basic math operations
        result = eval(expression, {"__builtins__": {}}, {})
        return f"計算結果: {result}"
    except Exception as e:
        return f"計算エラー: {str(e)}"


def get_current_time() -> str:
    """Get the current time.

    Returns:
        Current time in ISO format
    """
    now = datetime.now()
    return f"現在時刻: {now.strftime('%Y-%m-%d %H:%M:%S')}"


def get_weather(location: str) -> str:
    """Get weather information (mock implementation).

    Args:
        location: Location name (e.g., "Tokyo", "New York")

    Returns:
        Weather information as a string
    """
    # Mock weather data
    weather_data = {
        "Tokyo": "晴れ、気温25度",
        "東京": "晴れ、気温25度",
        "New York": "曇り、気温18度",
        "London": "雨、気温15度",
        "ロンドン": "雨、気温15度",
    }

    weather = weather_data.get(location, f"{location}の天気情報は取得できませんでした")
    return f"{location}の天気: {weather}"


def search_info(query: str) -> str:
    """Search for information (mock implementation).

    Args:
        query: Search query

    Returns:
        Search results as a string
    """
    # Mock search results
    return f"「{query}」の検索結果:\n- LangGraphは状態機械ベースのワークフローエンジンです\n- エージェントとツールを簡単に統合できます\n- 複雑な会話フローを構築できます"


# Tool definitions for LangChain
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "数式を計算します",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "計算する数式 (例: '2 + 2', '10 * 5')",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "現在の時刻を取得します",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "指定された場所の天気情報を取得します",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "場所の名前 (例: '東京', 'Tokyo', 'New York')",
                    }
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_info",
            "description": "情報を検索します",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "検索クエリ",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


# Tool execution mapping
TOOL_FUNCTIONS = {
    "calculator": calculator,
    "get_current_time": get_current_time,
    "get_weather": get_weather,
    "search_info": search_info,
}


def execute_tool(tool_name: str, tool_input: dict[str, Any]) -> str:
    """Execute a tool by name.

    Args:
        tool_name: Name of the tool to execute
        tool_input: Input parameters for the tool

    Returns:
        Result of the tool execution
    """
    if tool_name not in TOOL_FUNCTIONS:
        return f"エラー: ツール '{tool_name}' が見つかりません"

    func = TOOL_FUNCTIONS[tool_name]
    try:
        return func(**tool_input)
    except Exception as e:
        return f"ツール実行エラー: {str(e)}"
