# Clean Architecture with LangGraph

このドキュメントでは、LangGraphとクリーンアーキテクチャを統合したサンプル実装について説明します。

## 🎯 目的

LangChainやLangGraphは強力なツールですが、直接使用するとビジネスロジックが特定のフレームワークに依存してしまいます。

このサンプルでは、**クリーンアーキテクチャの原則**を適用することで:
- ✅ LangChainへの依存を最小化
- ✅ テスタビリティを向上
- ✅ プロバイダーの切り替えを容易に
- ✅ ビジネスロジックを明確に

## 📁 ディレクトリ構造

```
src/
├── enterprise/           # ドメイン層（抽象インターフェース）
│   ├── __init__.py
│   ├── chat_model.py    # ChatModel 抽象インターフェース
│   ├── workflow.py      # Workflow 抽象インターフェース
│   └── events.py        # ドメインイベント（ContentEvent, ToolCallEvent等）
│
├── application/          # ユースケース層
│   ├── __init__.py
│   └── process_chat.py  # ProcessChatUseCase
│
├── adapter/              # インフラ層（具体実装）
│   ├── __init__.py
│   ├── google_chat_model.py    # Google Gemini実装
│   └── langgraph_workflow.py   # LangGraphワークフロー実装
│
└── cli_refactored.py     # エントリーポイント（軽量DI）
```

## 🔄 依存関係の流れ

```
┌─────────────────────────────────────────────────────────┐
│                    CLI Layer (Entry Point)              │
│                   cli_refactored.py                     │
│  - 依存性の注入（手動DI、コンテナ不要）                   │
│  - 具体実装の組み立て                                     │
└────────────────┬────────────────────────────────────────┘
                 │ creates & injects
                 ↓
┌─────────────────────────────────────────────────────────┐
│              Adapter Layer (Infrastructure)             │
│   google_chat_model.py / langgraph_workflow.py          │
│  - LangChainの具体的な実装                               │
│  - AWS、Azure、GCPとの統合                               │
│  - エラーハンドリング、リトライ等                         │
└────────────────┬────────────────────────────────────────┘
                 │ implements
                 ↓
┌─────────────────────────────────────────────────────────┐
│           Enterprise Layer (Domain/Abstract)            │
│       chat_model.py / workflow.py / events.py           │
│  - 抽象インターフェース（ABC）                            │
│  - ドメインイベント定義                                   │
│  - LangChainの具体的な型を含まない                        │
└────────────────┬────────────────────────────────────────┘
                 │ depends on (abstraction)
                 ↑
┌─────────────────────────────────────────────────────────┐
│            Application Layer (Use Cases)                │
│                 process_chat.py                         │
│  - ビジネスロジックの調整                                 │
│  - 抽象インターフェースにのみ依存                         │
│  - LangChainを一切知らない                                │
└─────────────────────────────────────────────────────────┘
```

**重要**: 依存の方向は常に「上から下」ではなく、「具体→抽象←ユースケース」です。
これが**依存性逆転の原則（DIP）**です。

## 🌟 主要な設計パターン

### 1. Abstract Factory パターン

**Enterprise層** で抽象インターフェースを定義:

```python
# src/enterprise/chat_model.py
from abc import ABC, abstractmethod

class ChatModel(ABC):
    @abstractmethod
    def invoke(self, messages: list[Any]) -> Any:
        pass
```

**Adapter層** で具体実装:

```python
# src/adapter/google_chat_model.py
from langchain_google_genai import ChatGoogleGenerativeAI

class GoogleChatModel(ChatModel):
    def __init__(self, model: str = "gemini-2.0-flash-exp"):
        self._model = ChatGoogleGenerativeAI(model=model)

    def invoke(self, messages: list[Any]) -> Any:
        return self._model.invoke(messages)
```

### 2. Facade パターン

**LangGraphの複雑さを隠蔽**:

```python
# src/adapter/langgraph_workflow.py
class LangGraphWorkflow(IWorkflow):
    async def stream(self, message: str, thread_id: str):
        # LangGraphの複雑な処理を内部で実行
        # 外部には単純なストリーミングインターフェースを提供
        async for event in self._graph.astream(...):
            # LangChainのメッセージをドメインイベントに変換
            yield ContentEvent(content=last_message.content)
```

### 3. 軽量DIパターン（コンテナ不要）

**CLI層で手動で依存性を注入**:

```python
# src/cli_refactored.py
def chat():
    # Adapter層の具体実装を作成
    chat_model = GoogleChatModel(model="gemini-2.0-flash-exp")
    workflow = LangGraphWorkflow(chat_model=chat_model)

    # Application層のユースケースに注入
    use_case = ProcessChatUseCase(workflow=workflow)

    # 実行
    async for event in use_case.execute(input_data):
        if isinstance(event, ContentEvent):
            print(event.content)
```

**DIコンテナ不要**の理由:
- シンプルなCLIアプリなのでコンテナのオーバーヘッドが不要
- 依存関係が少ない（2-3個）
- 手動注入で十分に管理可能

## 🎨 レイヤーごとの責務

### Enterprise層（ドメイン/抽象）

**責務**:
- ビジネスの概念を抽象インターフェースで表現
- ドメインイベントの定義
- 具体的な実装を一切含まない

**ファイル**:
- `chat_model.py`: チャットモデルの抽象化
- `workflow.py`: ワークフローの抽象化
- `events.py`: ドメインイベント（ContentEvent、ToolCallEvent等）

**特徴**:
- LangChainへの直接import: **ゼロ**
- 外部ライブラリへの依存: **なし**
- テスト: モック不要で完全にテスト可能

### Application層（ユースケース）

**責務**:
- ビジネスロジックの実行フロー
- 抽象インターフェースの調整
- エラーハンドリング

**ファイル**:
- `process_chat.py`: チャット処理ユースケース

**特徴**:
```python
class ProcessChatUseCase:
    def __init__(self, workflow: IWorkflow):  # 抽象IFに依存
        self.workflow = workflow

    async def execute(self, input: ProcessChatInput):
        async for event in self.workflow.stream(...):
            yield event  # ドメインイベントをそのまま返す
```

- LangChainを**一切知らない**
- ドメインイベント（ContentEvent等）のみを扱う

### Adapter層（インフラ/具体実装）

**責務**:
- 外部ライブラリの統合
- LangChain、LangGraphの具体的な使用
- エラーハンドリング、リトライ

**ファイル**:
- `google_chat_model.py`: Google Gemini実装
- `langgraph_workflow.py`: LangGraphワークフロー実装

**特徴**:
```python
class LangGraphWorkflow(IWorkflow):
    async def stream(self, message: str, thread_id: str):
        # LangChainのメッセージ型を使用
        user_message = HumanMessage(content=message)

        async for event in self._graph.astream(...):
            last_message = event["messages"][-1]

            # LangChain型 → ドメインイベントに変換
            if isinstance(last_message, AIMessage):
                yield ContentEvent(content=last_message.content)
```

- LangChainの**すべての詳細**をここに隠蔽
- 外部には抽象インターフェースのみを公開

## 🔍 比較: 一般的な実装 vs クリーンアーキテクチャ

### 一般的な実装（アンチパターン）

```python
# ❌ LangChainに直接依存
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph

def chatbot_node(state: State) -> dict:
    # ❌ ビジネスロジック内でLLMプロバイダーをハードコード
    model = ChatGoogleGenerativeAI(model="gemini-2.0-flash-exp")
    response = model.invoke(state["messages"])
    return {"messages": [response]}

def create_graph():
    workflow = StateGraph(State)
    workflow.add_node("chatbot", chatbot_node)
    # ...
```

**問題点**:
- ビジネスロジックがGoogle Geminiに直接依存
- OpenAIに変更する場合、複数箇所を修正
- テストにAPIキーが必要
- フレームワークに縛られた設計

### クリーンアーキテクチャ版（このプロジェクト）

```python
# ✅ 抽象インターフェースに依存
from enterprise.workflow import IWorkflow
from application.process_chat import ProcessChatUseCase

class ProcessChatUseCase:
    def __init__(self, workflow: IWorkflow):  # 抽象
        self.workflow = workflow

    async def execute(self, input):
        async for event in self.workflow.stream(...):
            yield event  # ドメインイベント

# CLI層で具体実装を注入
chat_model = GoogleChatModel()  # または OpenAIChatModel()
workflow = LangGraphWorkflow(chat_model=chat_model)
use_case = ProcessChatUseCase(workflow=workflow)
```

**利点**:
- ビジネスロジックがLLMプロバイダーから独立
- `GoogleChatModel`を`OpenAIChatModel`に変更するだけ
- ユースケースのテストにAPIキー不要（モック可能）

## 🧪 テスタビリティの向上

### 一般的な実装のテスト

```python
# ❌ 実際のAPIキーが必要
def test_chatbot():
    os.environ["GOOGLE_API_KEY"] = "..."  # 必須
    graph = create_graph()
    result = graph.invoke(...)  # 実際にAPI呼び出し
```

### クリーンアーキテクチャ版のテスト

```python
# ✅ モックで完全にテスト可能
def test_process_chat():
    # モックWorkflowを作成
    mock_workflow = Mock(spec=IWorkflow)
    mock_workflow.stream.return_value = AsyncIterator([
        ContentEvent(content="Hello!"),
        EndEvent(),
    ])

    # ユースケースをテスト（APIキー不要）
    use_case = ProcessChatUseCase(workflow=mock_workflow)
    result = await use_case.execute(input)

    assert result == expected
```

## 🚀 使用方法

### インストール

```bash
cd /Users/yoshitaka_mizunuma/Development/langgraph-sample

# 依存関係のインストール
pip install -e .

# または uv を使用
uv pip install -e .
```

### 実行

```bash
# 環境変数の設定
export GOOGLE_API_KEY="your-api-key"

# 設計の説明
langgraph-sample explain

# シンプルチャット
langgraph-sample chat

# ツール付きエージェント
langgraph-sample agent
```

### Pythonスクリプトとして実行

```bash
python -m src.cli chat
python -m src.cli agent
python -m src.cli explain
```

## 📊 依存関係の可視化

### Application層の依存関係

```python
# src/application/process_chat.py

from ..enterprise.workflow import IWorkflow        # ✅ 抽象IFのみ
from ..enterprise.events import ChatEvent          # ✅ ドメイン型のみ

# ❌ LangChainのimportは一切なし
# ❌ from langchain_core.messages import AIMessage  # これはNG
# ❌ from langgraph.graph import StateGraph         # これもNG
```

### Adapter層の依存関係

```python
# src/adapter/langgraph_workflow.py

from langchain_core.messages import AIMessage     # ✅ ここだけOK
from langgraph.graph import StateGraph            # ✅ ここだけOK

from ..enterprise.workflow import IWorkflow        # ✅ 実装する
from ..enterprise.events import ContentEvent       # ✅ 変換に使用
```

## 💡 学習ポイント

1. **依存性逆転の原則（DIP）**
   - Application層は抽象（IWorkflow）に依存
   - Adapter層が抽象を実装
   - 依存の方向: `Adapter → Enterprise ← Application`

2. **ドメインイベントによる抽象化**
   - LangChainの`AIMessage`を`ContentEvent`に変換
   - Application層はLangChainの型を知らない

3. **軽量DIパターン**
   - DIコンテナなしで依存性注入
   - CLI層で手動組み立て
   - シンプルで理解しやすい

4. **Facadeパターン**
   - LangGraphの複雑さを`LangGraphWorkflow`に隠蔽
   - シンプルな`stream()`メソッドのみ公開

5. **テスタビリティ**
   - 抽象インターフェースをモック
   - 外部APIなしでテスト可能

## 🎓 まとめ

このサンプルは、**LangGraphとクリーンアーキテクチャを統合する方法**を示しています。

**キーポイント**:
1. LangChainはツールであり、ビジネスロジックを支配すべきではない
2. 抽象インターフェースで依存を逆転させる
3. ドメインイベントで外部ライブラリの型を隠蔽
4. 軽量DIで十分（コンテナは必須ではない）
5. テスタビリティと保守性が劇的に向上

**学習の順序**:
1. `src/enterprise/` の抽象インターフェースを理解
2. `src/adapter/` の具体実装を理解
3. `src/application/` のユースケースを理解
4. `src/cli_refactored.py` でDIの仕組みを理解

これで、**本格的なプロダクションアプリケーション**に応用できる設計パターンを習得できます！