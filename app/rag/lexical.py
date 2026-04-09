import json
import re
from collections import Counter
from pathlib import Path

from langchain_core.documents import Document


TOKEN_PATTERN = re.compile(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+")


def persist_lexical_store(documents: list[Document], target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [
        {
            "page_content": doc.page_content,
            "metadata": doc.metadata,
        }
        for doc in documents
    ]
    target_path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def load_lexical_store(source_path: Path) -> list[Document]:
    if not source_path.exists():
        return []
    payload = json.loads(source_path.read_text(encoding="utf-8"))
    return [
        Document(page_content=item["page_content"], metadata=item.get("metadata", {}))
        for item in payload
    ]


def _tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


class LexicalRetriever:
    def __init__(self, documents: list[Document], k: int = 4):
        self.documents = documents
        self.k = k

    def invoke(self, query: str) -> list[Document]:
        query_counts = Counter(_tokenize(query))
        scored: list[tuple[int, Document]] = []
        for document in self.documents:
            doc_counts = Counter(_tokenize(document.page_content))
            score = sum(min(query_counts[token], doc_counts[token]) for token in query_counts)
            if score > 0:
                scored.append((score, document))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [document for _, document in scored[: self.k]]


def build_lexical_retriever(source_path: Path, k: int = 4) -> LexicalRetriever:
    return LexicalRetriever(load_lexical_store(source_path), k=k)
