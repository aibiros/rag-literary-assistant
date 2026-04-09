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
