from fastapi import APIRouter

from app.core.config import get_settings
from app.rag.embeddings import build_embeddings
from app.rag.lexical import persist_lexical_store
from app.rag.loader import load_documents
from app.rag.splitter import split_documents
from app.rag.vectorstore import build_vectorstore
from app.schemas.ingest import IngestRequest, IngestResponse


router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
def ingest_documents(payload: IngestRequest) -> IngestResponse:
    settings = get_settings()
    source_dir = settings.samples_dir if payload.use_samples else settings.docs_dir
    documents, skipped_files = load_documents(source_dir)
    chunks = split_documents(documents)
    if chunks:
        persist_lexical_store(chunks, settings.lexical_store_path)
    if chunks:
        if settings.has_embedding_config:
            embeddings = build_embeddings(settings)
            build_vectorstore(chunks, settings.chroma_dir, embeddings)
    return IngestResponse(
        indexed_files=len(documents),
        chunk_count=len(chunks),
        skipped_files=skipped_files,
    )
