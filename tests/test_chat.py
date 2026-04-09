from fastapi.testclient import TestClient
from langchain_core.documents import Document
from types import SimpleNamespace
import json

from app.main import app
from app.rag.chains import build_citations


client = TestClient(app)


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


class FakeRetriever:
    def invoke(self, question):
        return [
            Document(
                page_content="Acme AI builds retrieval-based assistants for small teams.",
                metadata={"source": "data/samples/company_overview.md", "filename": "company_overview.md"},
            )
        ]


class FakeChatModel:
    def invoke(self, prompt):
        return type("Message", (), {"content": "Acme AI builds retrieval-based assistants for small teams."})()


def test_chat_endpoint_returns_answer_and_citations(monkeypatch):
    settings = SimpleNamespace(chroma_dir="unused")

    monkeypatch.setattr("app.api.chat.get_settings", lambda: settings)
    monkeypatch.setattr("app.api.chat.has_index", lambda *_: True)
    monkeypatch.setattr("app.api.chat.load_retriever", lambda *_: FakeRetriever())
    monkeypatch.setattr("app.api.chat.build_chat_model", lambda *_: FakeChatModel())

    response = client.post("/api/chat", json={"question": "What does Acme AI build?"})

    assert response.status_code == 200
    assert response.json()["answer"].startswith("Acme AI builds")
    assert response.json()["citations"][0]["filename"] == "company_overview.md"


def test_chat_endpoint_uses_lexical_retriever_without_embedding_config(monkeypatch, tmp_path):
    lexical_store_path = tmp_path / "chroma" / "lexical_chunks.json"
    lexical_store_path.parent.mkdir(parents=True)
    lexical_store_path.write_text(
        json.dumps(
            [
                {
                    "page_content": "林黛玉住进贾府后，深得贾母怜爱，与宝玉十分亲厚。",
                    "metadata": {
                        "source": "data/samples/hongloumeng-03.txt",
                        "filename": "hongloumeng-03.txt",
                    },
                }
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    settings = SimpleNamespace(
        chroma_dir=tmp_path / "chroma",
        lexical_store_path=lexical_store_path,
        has_embedding_config=False,
    )

    monkeypatch.setattr("app.api.chat.get_settings", lambda: settings)
    monkeypatch.setattr("app.api.chat.build_chat_model", lambda *_: FakeChatModel())

    response = client.post("/api/chat", json={"question": "林黛玉和宝玉关系如何？"})

    assert response.status_code == 200
    assert response.json()["citations"][0]["filename"] == "hongloumeng-03.txt"
