from fastapi import APIRouter
import json

from app.core.config import get_settings


router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/status")
def health_status() -> dict[str, int | bool]:
    settings = get_settings()
    if not settings.lexical_store_path.exists():
        return {
            "ready": False,
            "indexed_files": 0,
            "chunk_count": 0,
        }

    payload = json.loads(settings.lexical_store_path.read_text(encoding="utf-8"))
    sources = {
        item.get("metadata", {}).get("source")
        for item in payload
        if item.get("metadata", {}).get("source")
    }
    return {
        "ready": bool(payload),
        "indexed_files": len(sources),
        "chunk_count": len(payload),
    }
