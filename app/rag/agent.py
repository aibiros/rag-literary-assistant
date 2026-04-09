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
