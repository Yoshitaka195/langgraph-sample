# LangGraph with Clean Architecture

LangGraphとクリーンアーキテクチャを統合した、プロダクション品質のサンプル実装です。

## 🌟 特徴

- ✅ **クリーンアーキテクチャ**: Enterprise, Application, Adapter層の明確な分離
- ✅ **依存性逆転**: LangChainへの依存を最小化
- ✅ **軽量DI**: DIコンテナ不要の手動依存性注入
- ✅ **テスタビリティ**: モックで完全にテスト可能
- ✅ **拡張性**: LLMプロバイダーの切り替えが容易
- ✅ **実践的**: 実際のプロダクションに応用可能な設計パターン

## 📁 ディレクトリ構造

```
src/
├── enterprise/           # ドメイン層（抽象インターフェース）
│   ├── chat_model.py    # ChatModel抽象IF
│   ├── workflow.py      # Workflow抽象IF
│   └── events.py        # ドメインイベント
├── application/          # ユースケース層
│   └── process_chat.py  # チャット処理ユースケース
├── adapter/              # インフラ層（具体実装）
│   ├── google_chat_model.py    # Google Gemini実装
│   └── langgraph_workflow.py   # LangGraphワークフロー実装
└── cli.py                # エントリーポイント
```

## 🚀 クイックスタート

### インストール

```bash
# uvを使用（推奨）
uv sync

# または pip
pip install -e .
```

### 実行

```bash
# 環境変数の設定
export GOOGLE_API_KEY="your-api-key"

# 設計の説明を表示
uv run langgraph-sample explain

# シンプルチャット
uv run langgraph-sample chat

# ツール付きエージェント
uv run langgraph-sample agent
```

## 📚 詳細ドキュメント

設計の詳細は [CLEAN_ARCHITECTURE.md](CLEAN_ARCHITECTURE.md) をご覧ください。

## 🔄 依存関係の流れ

```
┌─────────────────────────────────────────┐
│         CLI Layer (Entry Point)         │
│              cli.py                     │
│  - 依存性の注入（手動DI、コンテナ不要） │
└────────────────┬────────────────────────┘
                 │ creates & injects
                 ↓
┌─────────────────────────────────────────┐
│      Adapter Layer (Infrastructure)     │
│  google_chat_model / langgraph_workflow │
│  - LangChainの具体的な実装              │
└────────────────┬────────────────────────┘
                 │ implements
                 ↓
┌─────────────────────────────────────────┐
│     Enterprise Layer (Domain/Abstract)  │
│  chat_model / workflow / events         │
│  - 抽象インターフェース（ABC）          │
└────────────────┬────────────────────────┘
                 │ depends on (abstraction)
                 ↑
┌─────────────────────────────────────────┐
│    Application Layer (Use Cases)        │
│         process_chat.py                 │
│  - ビジネスロジックの調整               │
└─────────────────────────────────────────┘
```

## 💡 主な設計パターン

### 1. Abstract Factory パターン

**Enterprise層**で抽象インターフェースを定義:

```python
# src/enterprise/chat_model.py
from abc import ABC, abstractmethod

class ChatModel(ABC):
    @abstractmethod
    def invoke(self, messages: list[Any]) -> Any:
        pass
```

**Adapter層**で具体実装:

```python
# src/adapter/google_chat_model.py
class GoogleChatModel(ChatModel):
    def invoke(self, messages: list[Any]) -> Any:
        return self._model.invoke(messages)
```

### 2. Facade パターン

LangGraphの複雑さを隠蔽:

```python
# src/adapter/langgraph_workflow.py
class LangGraphWorkflow(IWorkflow):
    async def stream(self, message: str, thread_id: str):
        # LangGraphの複雑な処理を内部で実行
        # 外部には単純なストリーミングインターフェースを提供
        async for event in self._graph.astream(...):
            yield ContentEvent(content=...)
```

### 3. 軽量DIパターン

CLI層で手動で依存性を注入:

```python
# src/cli.py
def chat():
    # Adapter層の具体実装を作成
    chat_model = GoogleChatModel(model="gemini-2.0-flash-exp")
    workflow = LangGraphWorkflow(chat_model=chat_model)

    # Application層のユースケースに注入
    use_case = ProcessChatUseCase(workflow=workflow)
```

## 🎯 ユースケース例

### 1. シンプルチャット

```bash
uv run langgraph-sample chat
```

基本的な会話システム：
- LangGraphによる状態管理
- 会話履歴の永続化（MemorySaver）
- クリーンな抽象化

### 2. ツール付きエージェント

```bash
uv run langgraph-sample agent
```

利用可能なツール：
- `calculator`: 計算を実行
- `get_current_time`: 現在時刻を取得
- `get_weather`: 天気情報を取得（モック）
- `search_info`: 情報を検索（モック）

## 🔍 比較: 一般的な実装 vs クリーンアーキテクチャ

### 一般的な実装

```python
# ❌ LangChainに直接依存
from langchain_google_genai import ChatGoogleGenerativeAI

def chatbot_node(state):
    model = ChatGoogleGenerativeAI(model="gemini-2.0-flash-exp")
    return model.invoke(state["messages"])
```

**問題点**:
- ビジネスロジックがGoogle Geminiに直接依存
- テストにAPIキーが必要
- プロバイダー変更時に複数箇所を修正

### クリーンアーキテクチャ版

```python
# ✅ 抽象インターフェースに依存
class ProcessChatUseCase:
    def __init__(self, workflow: IWorkflow):  # 抽象
        self.workflow = workflow

    async def execute(self, input):
        async for event in self.workflow.stream(...):
            yield event  # ドメインイベント
```

**利点**:
- LangChainへの依存をAdapter層に隔離
- モックでテスト可能（APIキー不要）
- プロバイダー変更はAdapter層のみ

## 🧪 テスタビリティ

### モックを使ったテスト例

```python
from unittest.mock import Mock
from src.application.process_chat import ProcessChatUseCase

def test_process_chat():
    # モックWorkflowを作成
    mock_workflow = Mock(spec=IWorkflow)
    mock_workflow.stream.return_value = async_iter([
        ContentEvent(content="Hello!"),
        EndEvent(),
    ])

    # ユースケースをテスト（APIキー不要）
    use_case = ProcessChatUseCase(workflow=mock_workflow)
    result = await use_case.execute(input)

    assert result == expected
```

## 📖 学習の流れ

1. **設計の理解**: `uv run langgraph-sample explain`
2. **ドキュメント**: [CLEAN_ARCHITECTURE.md](CLEAN_ARCHITECTURE.md)
3. **Enterprise層**: `src/enterprise/` の抽象IF
4. **Adapter層**: `src/adapter/` の具体実装
5. **Application層**: `src/application/` のユースケース
6. **CLI層**: `src/cli.py` でDIの仕組み


| 要素 | 元プロジェクト | このサンプル |
|------|--------------|--------------|
| DI | dependency-injector | 手動注入（軽量） |
| Enterprise層 | enterprise/langchain/ | enterprise/ |
| Application層 | application/usecases/ | application/ |
| Adapter層 | adapter/langchain/ | adapter/ |
| ドメインイベント | SceneChatEvent | ChatEvent |

**簡略化した点**:
- DIコンテナを削除（手動注入）
- データベース永続化を削除（MemorySaverのみ）
- マルチテナント機能を削除

**保持したエッセンス**:
- ✅ 依存性逆転の原則
- ✅ 抽象インターフェース
- ✅ ドメインイベント
- ✅ レイヤー分離
- ✅ LangChainの隠蔽

## 🛠️ カスタマイズ

### 新しいツールの追加

`src/tools.py`にツール関数を追加:

```python
def my_custom_tool(param: str) -> str:
    """カスタムツールの実装"""
    return f"結果: {param}"

# TOOLS配列に定義を追加
TOOLS.append({...})

# TOOL_FUNCTIONSに関数を登録
TOOL_FUNCTIONS["my_custom_tool"] = my_custom_tool
```

### LLMプロバイダーの変更

Adapter層に新しい実装を追加:

```python
# src/adapter/openai_chat_model.py
from langchain_openai import ChatOpenAI

class OpenAIChatModel(ChatModel):
    def __init__(self, model: str = "gpt-4o"):
        self._model = ChatOpenAI(model=model)

    def invoke(self, messages):
        return self._model.invoke(messages)
```

CLI層で切り替え:

```python
# src/cli.py
# chat_model = GoogleChatModel()  # 旧
chat_model = OpenAIChatModel()   # 新
```

## 🐛 トラブルシューティング

### API keyエラー

```
エラー: GOOGLE_API_KEYが設定されていません
```

→ 環境変数 `GOOGLE_API_KEY` を設定してください

```bash
export GOOGLE_API_KEY="your-api-key"
```

### モジュールが見つからないエラー

```
ModuleNotFoundError: No module named 'langchain_core'
```

→ 依存関係をインストールしてください

```bash
uv sync
# または
pip install -e .
```

---

Happy Learning with Clean Architecture! 🚀
