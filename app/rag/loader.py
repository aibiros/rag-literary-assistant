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
