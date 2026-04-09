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
