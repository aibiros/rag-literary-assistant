# RAG Agent System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local LangChain-based RAG intelligent Q&A system with a static web UI, FastAPI backend, DeepSeek model integration, Chroma persistence, document ingestion, citations, and basic tests.

**Architecture:** The system is a lightweight Python monolith with clear module boundaries. FastAPI serves API routes and static assets, the RAG layer handles ingestion and retrieval, Chroma persists vectors under the project directory, and a single-purpose retrieval tool powers a citation-aware answer flow.

**Tech Stack:** Python, FastAPI, Uvicorn, LangChain, langchain-openai, langchain-community, langchain-chroma, ChromaDB, pytest, httpx, HTML, CSS, JavaScript

---

## File Map

### Create

- `app/__init__.py`
- `app/main.py`
- `app/api/__init__.py`
- `app/api/health.py`
- `app/api/ingest.py`
- `app/api/chat.py`
- `app/core/__init__.py`
- `app/core/config.py`
- `app/core/logging.py`
- `app/rag/__init__.py`
- `app/rag/loader.py`
- `app/rag/splitter.py`
- `app/rag/embeddings.py`
- `app/rag/vectorstore.py`
- `app/rag/retriever.py`
- `app/rag/chains.py`
- `app/rag/agent.py`
- `app/schemas/__init__.py`
- `app/schemas/chat.py`
- `app/schemas/ingest.py`
- `data/docs/.gitkeep`
- `data/chroma/.gitkeep`
- `data/samples/company_overview.md`
- `data/samples/product_notes.txt`
- `web/index.html`
- `web/style.css`
- `web/app.js`
- `tests/conftest.py`
- `tests/test_health.py`
- `tests/test_ingest.py`
- `tests/test_chat.py`
- `.env.example`
- `requirements.txt`
- `README.md`

### Notes

- The current directory is not a Git repository, so commit steps below assume the repository is initialized before execution.
- The plan keeps embeddings behind a dedicated module so DeepSeek chat configuration and embedding configuration can evolve independently.

### Task 1: Bootstrap dependencies and health route

**Files:**
- Create: `requirements.txt`
- Create: `app/__init__.py`
- Create: `app/main.py`
- Create: `app/api/__init__.py`
- Create: `app/api/health.py`
- Create: `tests/test_health.py`

- [ ] **Step 1: Write the failing health test**

```python
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_health.py -v`
Expected: FAIL with `ModuleNotFoundError` for `app.main` or missing `/api/health` route

- [ ] **Step 3: Write minimal implementation**

`requirements.txt`
```text
fastapi==0.115.12
uvicorn==0.34.0
langchain==0.3.23
langchain-openai==0.3.14
langchain-community==0.3.21
langchain-chroma==0.2.2
chromadb==0.6.3
pypdf==5.4.0
python-dotenv==1.1.0
pydantic-settings==2.8.1
langchain-text-splitters==0.3.8
pytest==8.3.5
httpx==0.28.1
```

`app/api/health.py`
```python
from fastapi import APIRouter


router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
```

`app/main.py`
```python
from fastapi import FastAPI

from app.api.health import router as health_router


app = FastAPI(title="RAG Agent System")
app.include_router(health_router, prefix="/api")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_health.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add requirements.txt app/__init__.py app/main.py app/api/__init__.py app/api/health.py tests/test_health.py
git commit -m "feat: bootstrap fastapi app with health endpoint"
```

### Task 2: Add configuration and project paths

**Files:**
- Modify: `app/main.py`
- Create: `app/core/__init__.py`
- Create: `app/core/config.py`
- Create: `app/core/logging.py`
- Create: `.env.example`
- Create: `data/docs/.gitkeep`
- Create: `data/chroma/.gitkeep`
- Create: `data/samples/company_overview.md`
- Create: `data/samples/product_notes.txt`
- Modify: `tests/test_health.py`

- [ ] **Step 1: Write the failing configuration test**

Append to `tests/test_health.py`:

```python
from app.core.config import Settings


def test_settings_compute_project_paths():
    settings = Settings(
        deepseek_api_key="test-key",
        deepseek_base_url="https://api.deepseek.com",
        deepseek_chat_model="deepseek-chat",
        embedding_api_key="embed-key",
        embedding_base_url="https://api.deepseek.com",
        embedding_model="text-embedding-3-small",
    )

    assert settings.docs_dir.name == "docs"
    assert settings.chroma_dir.name == "chroma"
    assert settings.samples_dir.name == "samples"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_health.py::test_settings_compute_project_paths -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app.core.config'`

- [ ] **Step 3: Write minimal implementation**

`app/core/config.py`
```python
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    deepseek_api_key: str = Field(..., alias="DEEPSEEK_API_KEY")
    deepseek_base_url: str = Field(..., alias="DEEPSEEK_BASE_URL")
    deepseek_chat_model: str = Field(..., alias="DEEPSEEK_CHAT_MODEL")
    embedding_api_key: str = Field(..., alias="EMBEDDING_API_KEY")
    embedding_base_url: str = Field(..., alias="EMBEDDING_BASE_URL")
    embedding_model: str = Field(..., alias="EMBEDDING_MODEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )

    @property
    def docs_dir(self) -> Path:
        return ROOT_DIR / "data" / "docs"

    @property
    def chroma_dir(self) -> Path:
        return ROOT_DIR / "data" / "chroma"

    @property
    def samples_dir(self) -> Path:
        return ROOT_DIR / "data" / "samples"


def get_settings() -> Settings:
    return Settings()
```

`app/core/logging.py`
```python
import logging


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
```

`.env.example`
```dotenv
DEEPSEEK_API_KEY=your-deepseek-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_CHAT_MODEL=deepseek-chat
EMBEDDING_API_KEY=your-embedding-api-key
EMBEDDING_BASE_URL=https://api.deepseek.com
EMBEDDING_MODEL=text-embedding-3-small
```

`data/samples/company_overview.md`
```md
# Company Overview

Acme AI builds internal knowledge assistants for small teams.
The flagship offering is a retrieval-based question answering assistant.
```

`data/samples/product_notes.txt`
```text
The support assistant can answer product questions from indexed documents.
It should return citations and admit when information is missing.
```

`app/main.py`
```python
from fastapi import FastAPI

from app.api.health import router as health_router
from app.core.logging import configure_logging


configure_logging()
app = FastAPI(title="RAG Agent System")
app.include_router(health_router, prefix="/api")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_health.py::test_settings_compute_project_paths -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add .env.example app/main.py app/core/__init__.py app/core/config.py app/core/logging.py data/docs/.gitkeep data/chroma/.gitkeep data/samples/company_overview.md data/samples/product_notes.txt tests/test_health.py
git commit -m "feat: add configuration and project paths"
```

### Task 3: Implement document loading and splitting

**Files:**
- Create: `app/rag/__init__.py`
- Create: `app/rag/loader.py`
- Create: `app/rag/splitter.py`
- Create: `tests/conftest.py`
- Create: `tests/test_ingest.py`

- [ ] **Step 1: Write the failing ingestion unit test**

`tests/test_ingest.py`
```python
from pathlib import Path

from app.rag.loader import load_documents
from app.rag.splitter import split_documents


def test_load_and_split_documents_from_directory(tmp_path: Path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "notes.md").write_text("# Notes\n\nRAG systems use retrieved context.", encoding="utf-8")
    (docs_dir / "faq.txt").write_text("Agents should cite their sources.", encoding="utf-8")

    documents = load_documents(docs_dir)
    chunks = split_documents(documents)

    assert len(documents) == 2
    assert len(chunks) >= 2
    assert all("source" in chunk.metadata for chunk in chunks)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_ingest.py::test_load_and_split_documents_from_directory -v`
Expected: FAIL with `ModuleNotFoundError` for loader or splitter module

- [ ] **Step 3: Write minimal implementation**

`app/rag/loader.py`
```python
from pathlib import Path

from langchain_core.documents import Document


SUPPORTED_SUFFIXES = {".md", ".txt", ".pdf"}


def load_documents(directory: Path) -> list[Document]:
    documents: list[Document] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        if path.suffix.lower() == ".pdf":
            continue
        documents.append(
            Document(
                page_content=path.read_text(encoding="utf-8"),
                metadata={"source": str(path), "filename": path.name},
            )
        )
    return documents
```

`app/rag/splitter.py`
```python
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
    )
    return splitter.split_documents(documents)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_ingest.py::test_load_and_split_documents_from_directory -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/rag/__init__.py app/rag/loader.py app/rag/splitter.py tests/conftest.py tests/test_ingest.py
git commit -m "feat: add document loading and splitting"
```

### Task 4: Implement embeddings and vector store management

**Files:**
- Create: `app/rag/embeddings.py`
- Create: `app/rag/vectorstore.py`
- Modify: `tests/test_ingest.py`

- [ ] **Step 1: Write the failing vector store test**

Append to `tests/test_ingest.py`:

```python
from langchain_core.documents import Document

from app.rag.vectorstore import build_vectorstore


class FakeEmbeddings:
    def embed_documents(self, texts):
        return [[float(i + 1)] * 4 for i, _ in enumerate(texts)]

    def embed_query(self, text):
        return [1.0, 1.0, 1.0, 1.0]


def test_build_vectorstore_persists_chunks(tmp_path):
    chunks = [
        Document(page_content="RAG systems use retrieval.", metadata={"source": "sample-1"}),
        Document(page_content="Agents should include citations.", metadata={"source": "sample-2"}),
    ]

    store = build_vectorstore(chunks, tmp_path / "chroma", FakeEmbeddings())

    results = store.similarity_search("citations", k=1)

    assert len(results) == 1
    assert results[0].metadata["source"] == "sample-2"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_ingest.py::test_build_vectorstore_persists_chunks -v`
Expected: FAIL with missing `build_vectorstore`

- [ ] **Step 3: Write minimal implementation**

`app/rag/embeddings.py`
```python
from langchain_openai import OpenAIEmbeddings

from app.core.config import Settings


def build_embeddings(settings: Settings) -> OpenAIEmbeddings:
    return OpenAIEmbeddings(
        api_key=settings.embedding_api_key,
        base_url=settings.embedding_base_url,
        model=settings.embedding_model,
    )
```

`app/rag/vectorstore.py`
```python
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document


def build_vectorstore(documents: list[Document], persist_dir: Path, embeddings) -> Chroma:
    persist_dir.mkdir(parents=True, exist_ok=True)
    return Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=str(persist_dir),
    )


def load_vectorstore(persist_dir: Path, embeddings) -> Chroma:
    return Chroma(
        persist_directory=str(persist_dir),
        embedding_function=embeddings,
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_ingest.py::test_build_vectorstore_persists_chunks -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/rag/embeddings.py app/rag/vectorstore.py tests/test_ingest.py
git commit -m "feat: add embeddings wrapper and vectorstore support"
```

### Task 5: Add ingest API and response schemas

**Files:**
- Create: `app/schemas/__init__.py`
- Create: `app/schemas/ingest.py`
- Create: `app/api/ingest.py`
- Modify: `app/main.py`
- Modify: `tests/test_ingest.py`

- [ ] **Step 1: Write the failing ingest API test**

Append to `tests/test_ingest.py`:

```python
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_ingest_endpoint_indexes_sample_documents(monkeypatch, tmp_path):
    from app.core.config import Settings

    sample_dir = tmp_path / "samples"
    docs_dir = tmp_path / "docs"
    sample_dir.mkdir()
    docs_dir.mkdir()
    (sample_dir / "sample.md").write_text("The product supports citations.", encoding="utf-8")

    settings = Settings(
        deepseek_api_key="test-key",
        deepseek_base_url="https://api.deepseek.com",
        deepseek_chat_model="deepseek-chat",
        embedding_api_key="embed-key",
        embedding_base_url="https://api.deepseek.com",
        embedding_model="text-embedding-3-small",
    )

    monkeypatch.setattr(settings, "samples_dir", sample_dir)
    monkeypatch.setattr(settings, "docs_dir", docs_dir)
    monkeypatch.setattr(settings, "chroma_dir", tmp_path / "chroma")

    monkeypatch.setattr("app.api.ingest.get_settings", lambda: settings)
    monkeypatch.setattr("app.api.ingest.build_embeddings", lambda _: FakeEmbeddings())

    response = client.post("/api/ingest", json={"use_samples": True})

    assert response.status_code == 200
    assert response.json()["indexed_files"] == 1
    assert response.json()["chunk_count"] >= 1
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_ingest.py::test_ingest_endpoint_indexes_sample_documents -v`
Expected: FAIL with missing ingest route or schema

- [ ] **Step 3: Write minimal implementation**

`app/schemas/ingest.py`
```python
from pydantic import BaseModel


class IngestRequest(BaseModel):
    use_samples: bool = False


class IngestResponse(BaseModel):
    indexed_files: int
    chunk_count: int
    skipped_files: list[str]
```

`app/api/ingest.py`
```python
from fastapi import APIRouter

from app.core.config import get_settings
from app.rag.embeddings import build_embeddings
from app.rag.loader import load_documents
from app.rag.splitter import split_documents
from app.rag.vectorstore import build_vectorstore
from app.schemas.ingest import IngestRequest, IngestResponse


router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
def ingest_documents(payload: IngestRequest) -> IngestResponse:
    settings = get_settings()
    source_dir = settings.samples_dir if payload.use_samples else settings.docs_dir
    documents = load_documents(source_dir)
    chunks = split_documents(documents)
    embeddings = build_embeddings(settings)
    build_vectorstore(chunks, settings.chroma_dir, embeddings)
    return IngestResponse(
        indexed_files=len(documents),
        chunk_count=len(chunks),
        skipped_files=[],
    )
```

`app/main.py`
```python
from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.ingest import router as ingest_router
from app.core.logging import configure_logging


configure_logging()
app = FastAPI(title="RAG Agent System")
app.include_router(health_router, prefix="/api")
app.include_router(ingest_router, prefix="/api")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_ingest.py::test_ingest_endpoint_indexes_sample_documents -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/main.py app/api/ingest.py app/schemas/__init__.py app/schemas/ingest.py tests/test_ingest.py
git commit -m "feat: add ingest api for sample and local documents"
```

### Task 6: Add retriever, answer chain, and chat schema

**Files:**
- Create: `app/rag/retriever.py`
- Create: `app/rag/chains.py`
- Create: `app/schemas/chat.py`
- Create: `tests/test_chat.py`

- [ ] **Step 1: Write the failing citation formatting test**

`tests/test_chat.py`
```python
from langchain_core.documents import Document

from app.rag.chains import build_citations


def test_build_citations_returns_filename_and_excerpt():
    docs = [
        Document(
            page_content="Acme AI ships a retrieval-based assistant for internal teams.",
            metadata={"source": "data/samples/company_overview.md", "filename": "company_overview.md"},
        )
    ]

    citations = build_citations(docs)

    assert citations == [
        {
            "source": "data/samples/company_overview.md",
            "filename": "company_overview.md",
            "excerpt": "Acme AI ships a retrieval-based assistant for internal teams.",
        }
    ]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_chat.py::test_build_citations_returns_filename_and_excerpt -v`
Expected: FAIL with missing `app.rag.chains`

- [ ] **Step 3: Write minimal implementation**

`app/schemas/chat.py`
```python
from pydantic import BaseModel


class Citation(BaseModel):
    source: str
    filename: str
    excerpt: str


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
```

`app/rag/retriever.py`
```python
def build_retriever(vectorstore):
    return vectorstore.as_retriever(search_kwargs={"k": 4})
```

`app/rag/chains.py`
```python
from langchain_core.documents import Document


def build_citations(documents: list[Document]) -> list[dict[str, str]]:
    citations: list[dict[str, str]] = []
    for doc in documents:
        citations.append(
            {
                "source": doc.metadata.get("source", ""),
                "filename": doc.metadata.get("filename", ""),
                "excerpt": doc.page_content[:240],
            }
        )
    return citations
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_chat.py::test_build_citations_returns_filename_and_excerpt -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/rag/retriever.py app/rag/chains.py app/schemas/chat.py tests/test_chat.py
git commit -m "feat: add retriever and chat schemas"
```

### Task 7: Implement retrieval-backed chat endpoint

**Files:**
- Create: `app/rag/agent.py`
- Create: `app/api/chat.py`
- Modify: `app/main.py`
- Modify: `tests/test_chat.py`

- [ ] **Step 1: Write the failing chat API test**

Append to `tests/test_chat.py`:

```python
from fastapi.testclient import TestClient
from langchain_core.documents import Document

from app.main import app


client = TestClient(app)


class FakeRetriever:
    def invoke(self, question):
        return [
            Document(
                page_content="Acme AI builds retrieval-based assistants for small teams.",
                metadata={"source": "data/samples/company_overview.md", "filename": "company_overview.md"},
            )
        ]


class FakeChatModel:
    def invoke(self, messages):
        return type("Message", (), {"content": "Acme AI builds retrieval-based assistants for small teams."})()


def test_chat_endpoint_returns_answer_and_citations(monkeypatch):
    monkeypatch.setattr("app.api.chat.has_index", lambda *_: True)
    monkeypatch.setattr("app.api.chat.load_retriever", lambda *_: FakeRetriever())
    monkeypatch.setattr("app.api.chat.build_chat_model", lambda *_: FakeChatModel())

    response = client.post("/api/chat", json={"question": "What does Acme AI build?"})

    assert response.status_code == 200
    assert response.json()["answer"].startswith("Acme AI builds")
    assert response.json()["citations"][0]["filename"] == "company_overview.md"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_chat.py::test_chat_endpoint_returns_answer_and_citations -v`
Expected: FAIL with missing chat route or helper functions

- [ ] **Step 3: Write minimal implementation**

`app/rag/agent.py`
```python
from langchain_openai import ChatOpenAI

from app.core.config import Settings
from app.rag.chains import build_citations


def build_chat_model(settings: Settings) -> ChatOpenAI:
    return ChatOpenAI(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
        model=settings.deepseek_chat_model,
    )


def answer_question(question: str, retriever, chat_model) -> tuple[str, list[dict[str, str]]]:
    documents = retriever.invoke(question)
    if not documents:
        return "I could not find enough evidence in the indexed documents.", []

    context = "\n\n".join(doc.page_content for doc in documents)
    prompt = (
        "Answer the question using only the provided context. "
        "If the context is insufficient, say so clearly.\n\n"
        f"Question: {question}\n\nContext:\n{context}"
    )
    answer = chat_model.invoke(prompt).content
    return answer, build_citations(documents)
```

`app/api/chat.py`
```python
from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.rag.agent import answer_question, build_chat_model
from app.rag.embeddings import build_embeddings
from app.rag.retriever import build_retriever
from app.rag.vectorstore import load_vectorstore
from app.schemas.chat import ChatRequest, ChatResponse


router = APIRouter()


def has_index(chroma_dir) -> bool:
    return chroma_dir.exists() and any(chroma_dir.iterdir())


def load_retriever(settings):
    embeddings = build_embeddings(settings)
    vectorstore = load_vectorstore(settings.chroma_dir, embeddings)
    return build_retriever(vectorstore)


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    settings = get_settings()
    if not has_index(settings.chroma_dir):
        raise HTTPException(status_code=400, detail="Knowledge base is empty. Run ingestion first.")

    retriever = load_retriever(settings)
    chat_model = build_chat_model(settings)
    answer, citations = answer_question(payload.question, retriever, chat_model)
    return ChatResponse(answer=answer, citations=citations)
```

`app/main.py`
```python
from fastapi import FastAPI

from app.api.chat import router as chat_router
from app.api.health import router as health_router
from app.api.ingest import router as ingest_router
from app.core.logging import configure_logging


configure_logging()
app = FastAPI(title="RAG Agent System")
app.include_router(health_router, prefix="/api")
app.include_router(ingest_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_chat.py::test_chat_endpoint_returns_answer_and_citations -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/main.py app/api/chat.py app/rag/agent.py tests/test_chat.py
git commit -m "feat: add retrieval-backed chat endpoint"
```

### Task 8: Serve static frontend and wire browser chat flow

**Files:**
- Modify: `app/main.py`
- Create: `web/index.html`
- Create: `web/style.css`
- Create: `web/app.js`
- Modify: `tests/test_health.py`

- [ ] **Step 1: Write the failing frontend availability test**

Append to `tests/test_health.py`:

```python
def test_root_serves_chat_page():
    response = client.get("/")

    assert response.status_code == 200
    assert "RAG Agent System" in response.text
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_health.py::test_root_serves_chat_page -v`
Expected: FAIL with 404 for `/`

- [ ] **Step 3: Write minimal implementation**

`web/index.html`
```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>RAG Agent System</title>
    <link rel="stylesheet" href="/web/style.css">
  </head>
  <body>
    <main class="app-shell">
      <section class="panel">
        <h1>RAG Agent System</h1>
        <p class="subhead">DeepSeek-powered retrieval question answering with citations.</p>
        <div class="toolbar">
          <button id="use-samples">Build Sample KB</button>
          <button id="use-docs">Build Local KB</button>
        </div>
        <div id="status" class="status"></div>
      </section>
      <section class="panel">
        <div id="messages" class="messages"></div>
        <form id="chat-form" class="chat-form">
          <textarea id="question" placeholder="Ask a question about the indexed documents"></textarea>
          <button type="submit">Ask</button>
        </form>
      </section>
      <section class="panel">
        <h2>Sources</h2>
        <div id="sources" class="sources"></div>
      </section>
    </main>
    <script src="/web/app.js"></script>
  </body>
</html>
```

`web/style.css`
```css
:root {
  --bg: #f2efe8;
  --surface: #fffdf9;
  --ink: #1f2933;
  --accent: #0f766e;
  --accent-2: #d97706;
  --border: #d8d2c6;
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: "Segoe UI", sans-serif;
  color: var(--ink);
  background:
    radial-gradient(circle at top left, rgba(15, 118, 110, 0.14), transparent 30%),
    radial-gradient(circle at bottom right, rgba(217, 119, 6, 0.14), transparent 28%),
    var(--bg);
}

.app-shell {
  width: min(1100px, calc(100vw - 32px));
  margin: 24px auto;
  display: grid;
  gap: 16px;
}

.panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 20px;
  padding: 20px;
  box-shadow: 0 10px 30px rgba(31, 41, 51, 0.08);
}
```

`web/app.js`
```javascript
const statusEl = document.querySelector("#status");
const messagesEl = document.querySelector("#messages");
const sourcesEl = document.querySelector("#sources");
const formEl = document.querySelector("#chat-form");
const questionEl = document.querySelector("#question");

async function ingest(useSamples) {
  statusEl.textContent = "Building knowledge base...";
  const response = await fetch("/api/ingest", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ use_samples: useSamples }),
  });
  const data = await response.json();
  statusEl.textContent = `Indexed ${data.indexed_files} files into ${data.chunk_count} chunks.`;
}

async function askQuestion(question) {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
  const data = await response.json();
  messagesEl.innerHTML = `<article class="message answer">${data.answer}</article>`;
  sourcesEl.innerHTML = data.citations
    .map((item) => `<article class="source"><strong>${item.filename}</strong><p>${item.excerpt}</p></article>`)
    .join("");
}

document.querySelector("#use-samples").addEventListener("click", () => ingest(true));
document.querySelector("#use-docs").addEventListener("click", () => ingest(false));
formEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  await askQuestion(questionEl.value.trim());
});
```

`app/main.py`
```python
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.chat import router as chat_router
from app.api.health import router as health_router
from app.api.ingest import router as ingest_router
from app.core.logging import configure_logging


configure_logging()
app = FastAPI(title="RAG Agent System")
app.include_router(health_router, prefix="/api")
app.include_router(ingest_router, prefix="/api")
app.include_router(chat_router, prefix="/api")

WEB_DIR = Path(__file__).resolve().parents[1] / "web"
app.mount("/web", StaticFiles(directory=WEB_DIR), name="web")


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_health.py::test_root_serves_chat_page -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/main.py web/index.html web/style.css web/app.js tests/test_health.py
git commit -m "feat: add static web ui for rag chat"
```

### Task 9: Improve ingestion and chat error handling

**Files:**
- Modify: `app/rag/loader.py`
- Modify: `app/api/ingest.py`
- Modify: `app/api/chat.py`
- Modify: `tests/test_ingest.py`
- Modify: `tests/test_chat.py`

- [ ] **Step 1: Write the failing skipped-file test**

Append to `tests/test_ingest.py`:

```python
def test_ingest_reports_skipped_unsupported_files(monkeypatch, tmp_path):
    from app.core.config import Settings

    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "ignored.csv").write_text("a,b,c", encoding="utf-8")

    settings = Settings(
        deepseek_api_key="test-key",
        deepseek_base_url="https://api.deepseek.com",
        deepseek_chat_model="deepseek-chat",
        embedding_api_key="embed-key",
        embedding_base_url="https://api.deepseek.com",
        embedding_model="text-embedding-3-small",
    )

    monkeypatch.setattr(settings, "docs_dir", docs_dir)
    monkeypatch.setattr(settings, "chroma_dir", tmp_path / "chroma")
    monkeypatch.setattr("app.api.ingest.get_settings", lambda: settings)
    monkeypatch.setattr("app.api.ingest.build_embeddings", lambda _: FakeEmbeddings())

    response = client.post("/api/ingest", json={"use_samples": False})

    assert response.status_code == 200
    assert response.json()["skipped_files"] == ["ignored.csv"]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_ingest.py::test_ingest_reports_skipped_unsupported_files -v`
Expected: FAIL because skipped files are not reported

- [ ] **Step 3: Write minimal implementation**

Update `app/rag/loader.py`
```python
from pathlib import Path

from langchain_core.documents import Document


TEXT_SUFFIXES = {".md", ".txt"}
OPTIONAL_SUFFIXES = {".pdf"}


def load_documents(directory: Path) -> tuple[list[Document], list[str]]:
    documents: list[Document] = []
    skipped_files: list[str] = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in TEXT_SUFFIXES:
            documents.append(
                Document(
                    page_content=path.read_text(encoding="utf-8"),
                    metadata={"source": str(path), "filename": path.name},
                )
            )
            continue
        if suffix in OPTIONAL_SUFFIXES:
            skipped_files.append(path.name)
            continue
        skipped_files.append(path.name)
    return documents, skipped_files
```

Update `app/api/ingest.py`
```python
@router.post("/ingest", response_model=IngestResponse)
def ingest_documents(payload: IngestRequest) -> IngestResponse:
    settings = get_settings()
    source_dir = settings.samples_dir if payload.use_samples else settings.docs_dir
    documents, skipped_files = load_documents(source_dir)
    chunks = split_documents(documents)
    if chunks:
        embeddings = build_embeddings(settings)
        build_vectorstore(chunks, settings.chroma_dir, embeddings)
    return IngestResponse(
        indexed_files=len(documents),
        chunk_count=len(chunks),
        skipped_files=skipped_files,
    )
```

Update `app/api/chat.py`
```python
@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    settings = get_settings()
    if not has_index(settings.chroma_dir):
        raise HTTPException(status_code=400, detail="Knowledge base is empty. Run ingestion first.")

    retriever = load_retriever(settings)
    chat_model = build_chat_model(settings)
    answer, citations = answer_question(payload.question, retriever, chat_model)
    return ChatResponse(answer=answer, citations=citations)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_ingest.py::test_ingest_reports_skipped_unsupported_files -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/rag/loader.py app/api/ingest.py app/api/chat.py tests/test_ingest.py tests/test_chat.py
git commit -m "feat: improve ingest and chat error handling"
```

### Task 10: Write README and final verification

**Files:**
- Create: `README.md`
- Modify: `requirements.txt`

- [ ] **Step 1: Write the failing documentation check**

Manually verify that the project is still missing setup and run instructions.

- [ ] **Step 2: Run verification to confirm missing docs**

Run: `Get-Content README.md`
Expected: file missing or incomplete instructions

- [ ] **Step 3: Write minimal implementation**

`README.md`
```md
# RAG Agent System

## Features

- DeepSeek-backed question answering
- Local document ingestion
- Chroma vector persistence
- Static browser chat UI
- Citation display

## Setup

1. Create a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` values into your shell environment or a local `.env`.

## Run

```bash
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Use

1. Put `.md` or `.txt` files into `data/docs/`, or click the sample data button.
2. Build the knowledge base from the UI.
3. Ask a question and review returned citations.

## Test

```bash
pytest -v
```
```

- [ ] **Step 4: Run final verification**

Run: `pytest -v`
Expected: all tests PASS

Run: `uvicorn app.main:app --reload`
Expected: server starts and `http://127.0.0.1:8000` serves the chat UI

- [ ] **Step 5: Commit**

```bash
git add README.md requirements.txt
git commit -m "docs: add setup and usage instructions"
```

## Self-Review

### Spec coverage

- FastAPI backend: Tasks 1, 5, 7, 8
- Static web frontend: Task 8
- Local document ingestion: Tasks 3, 5, 9
- Sample document support: Tasks 2, 5
- Chroma persistence: Task 4
- DeepSeek-backed answer flow: Task 7
- Citations: Tasks 6, 7, 8
- Basic tests: Tasks 1, 3, 4, 5, 6, 7, 8, 9
- README and environment documentation: Tasks 2 and 10

### Placeholder scan

- No `TODO`, `TBD`, or deferred implementation markers remain.
- Each code-producing task names exact files, test commands, and minimal code.

### Type consistency

- `IngestRequest` uses `use_samples` consistently in schema, frontend payload, and tests.
- `ChatRequest` uses `question` consistently in schema, frontend payload, and tests.
- Citation objects consistently use `source`, `filename`, and `excerpt`.
