from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document


COLLECTION_NAME = "rag_chunks"
EMBEDDING_BATCH_SIZE = 64


def build_vectorstore(documents: list[Document], persist_dir: Path, embeddings) -> Chroma:
    persist_dir.mkdir(parents=True, exist_ok=True)
    vectorstore = Chroma(
        persist_directory=str(persist_dir),
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
    )
    for start in range(0, len(documents), EMBEDDING_BATCH_SIZE):
        batch = documents[start : start + EMBEDDING_BATCH_SIZE]
        vectorstore.add_documents(batch)
    return vectorstore


def load_vectorstore(persist_dir: Path, embeddings) -> Chroma:
    return Chroma(
        persist_directory=str(persist_dir),
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
    )
