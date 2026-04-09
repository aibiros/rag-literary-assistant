from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient
from langchain_core.documents import Document

from app.main import app
from app.rag.loader import load_documents
from app.rag.splitter import split_documents
from app.rag.vectorstore import build_vectorstore


client = TestClient(app)


def test_load_and_split_documents_from_directory(tmp_path: Path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "notes.md").write_text("# Notes\n\nRAG systems use retrieved context.", encoding="utf-8")
    (docs_dir / "faq.txt").write_text("Agents should cite their sources.", encoding="utf-8")

    documents, skipped_files = load_documents(docs_dir)
    chunks = split_documents(documents)

    assert len(documents) == 2
    assert skipped_files == []
    assert len(chunks) >= 2
    assert all("source" in chunk.metadata for chunk in chunks)


class FakeEmbeddings:
    def embed_documents(self, texts):
        vectors = []
        for text in texts:
            lowered = text.lower()
            vectors.append(
                [
                    1.0 if "retrieval" in lowered else 0.0,
                    1.0 if "citation" in lowered or "citations" in lowered else 0.0,
                    0.0,
                    0.0,
                ]
            )
        return vectors

    def embed_query(self, text):
        lowered = text.lower()
        return [
            1.0 if "retrieval" in lowered else 0.0,
            1.0 if "citation" in lowered or "citations" in lowered else 0.0,
            0.0,
            0.0,
        ]


def test_build_vectorstore_persists_chunks(tmp_path: Path):
    chunks = [
        Document(page_content="RAG systems use retrieval.", metadata={"source": "sample-1"}),
        Document(page_content="Agents should include citations.", metadata={"source": "sample-2"}),
    ]

    store = build_vectorstore(chunks, tmp_path / "chroma", FakeEmbeddings())
    results = store.similarity_search("citations", k=1)

    assert len(results) == 1
    assert results[0].metadata["source"] == "sample-2"


def test_ingest_endpoint_indexes_sample_documents(monkeypatch, tmp_path: Path):
    sample_dir = tmp_path / "samples"
    docs_dir = tmp_path / "docs"
    sample_dir.mkdir()
    docs_dir.mkdir()
    (sample_dir / "sample.md").write_text("The product supports citations.", encoding="utf-8")

    settings = SimpleNamespace(
        samples_dir=sample_dir,
        docs_dir=docs_dir,
        chroma_dir=tmp_path / "chroma",
        lexical_store_path=tmp_path / "chroma" / "lexical_chunks.json",
        embedding_api_key="embed-key",
        embedding_base_url="https://api.deepseek.com",
        embedding_model="text-embedding-3-small",
        has_embedding_config=True,
    )

    monkeypatch.setattr("app.api.ingest.get_settings", lambda: settings)
    monkeypatch.setattr("app.api.ingest.build_embeddings", lambda _: FakeEmbeddings())

    response = client.post("/api/ingest", json={"use_samples": True})

    assert response.status_code == 200
    assert response.json()["indexed_files"] == 1
    assert response.json()["chunk_count"] >= 1


def test_ingest_reports_skipped_unsupported_files(monkeypatch, tmp_path: Path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / "ignored.csv").write_text("a,b,c", encoding="utf-8")

    settings = SimpleNamespace(
        samples_dir=tmp_path / "samples",
        docs_dir=docs_dir,
        chroma_dir=tmp_path / "chroma",
        embedding_api_key="embed-key",
        embedding_base_url="https://api.deepseek.com",
        embedding_model="text-embedding-3-small",
    )

    monkeypatch.setattr("app.api.ingest.get_settings", lambda: settings)
    monkeypatch.setattr("app.api.ingest.build_embeddings", lambda _: FakeEmbeddings())

    response = client.post("/api/ingest", json={"use_samples": False})

    assert response.status_code == 200
    assert response.json()["skipped_files"] == ["ignored.csv"]


def test_ingest_persists_lexical_store_without_embedding_config(monkeypatch, tmp_path: Path):
    sample_dir = tmp_path / "samples"
    sample_dir.mkdir()
    (sample_dir / "sample.md").write_text("林黛玉与贾宝玉情感深厚。", encoding="utf-8")

    settings = SimpleNamespace(
        samples_dir=sample_dir,
        docs_dir=tmp_path / "docs",
        chroma_dir=tmp_path / "chroma",
        lexical_store_path=tmp_path / "chroma" / "lexical_chunks.json",
        has_embedding_config=False,
    )

    monkeypatch.setattr("app.api.ingest.get_settings", lambda: settings)
    monkeypatch.setattr(
        "app.api.ingest.build_embeddings",
        lambda *_: (_ for _ in ()).throw(AssertionError("should not build embeddings")),
    )

    response = client.post("/api/ingest", json={"use_samples": True})

    assert response.status_code == 200
    assert settings.lexical_store_path.exists()


def test_build_vectorstore_batches_large_document_sets(monkeypatch, tmp_path: Path):
    batches: list[int] = []

    class FakeChroma:
        def __init__(self, persist_directory, embedding_function, collection_name):
            self.persist_directory = persist_directory
            self.embedding_function = embedding_function
            self.collection_name = collection_name

        def add_documents(self, documents):
            batches.append(len(documents))

    monkeypatch.setattr("app.rag.vectorstore.Chroma", FakeChroma)

    documents = [
        Document(page_content=f"chunk {index}", metadata={"source": f"sample-{index}"})
        for index in range(130)
    ]

    store = build_vectorstore(documents, tmp_path / "chroma", FakeEmbeddings())

    assert isinstance(store, FakeChroma)
    assert batches == [64, 64, 2]
