from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.rag.agent import answer_question, build_chat_model
from app.rag.embeddings import build_embeddings
from app.rag.lexical import build_lexical_retriever
from app.rag.retriever import build_retriever
from app.rag.vectorstore import load_vectorstore
from app.schemas.chat import ChatRequest, ChatResponse


router = APIRouter()


def has_index(settings) -> bool:
    has_lexical_store = settings.lexical_store_path.exists()
    has_vector_store = settings.chroma_dir.exists() and any(settings.chroma_dir.iterdir())
    return has_lexical_store or has_vector_store


def load_retriever(settings):
    if settings.has_embedding_config:
        embeddings = build_embeddings(settings)
        vectorstore = load_vectorstore(settings.chroma_dir, embeddings)
        return build_retriever(vectorstore)
    return build_lexical_retriever(settings.lexical_store_path)


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    settings = get_settings()
    if not has_index(settings):
        raise HTTPException(status_code=400, detail="Knowledge base is empty. Run ingestion first.")

    retriever = load_retriever(settings)
    chat_model = build_chat_model(settings)
    answer, citations = answer_question(payload.question, retriever, chat_model)
    return ChatResponse(answer=answer, citations=citations)
