from fastapi.testclient import TestClient
import json

from app.main import app


client = TestClient(app)


def test_health_endpoint_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_settings_compute_project_paths():
    from app.core.config import Settings

    settings = Settings(
        DEEPSEEK_API_KEY="test-key",
        DEEPSEEK_BASE_URL="https://api.deepseek.com",
        DEEPSEEK_CHAT_MODEL="deepseek-chat",
        EMBEDDING_API_KEY="embed-key",
        EMBEDDING_BASE_URL="https://api.deepseek.com",
        EMBEDDING_MODEL="text-embedding-3-small",
    )

    assert settings.docs_dir.name == "docs"
    assert settings.chroma_dir.name == "chroma"
    assert settings.samples_dir.name == "samples"


def test_root_serves_chat_page():
    response = client.get("/")

    assert response.status_code == 200
    assert "红楼问答台" in response.text


def test_root_serves_workspace_shell():
    response = client.get("/")

    assert response.status_code == 200
    assert 'class="workspace-shell"' in response.text
    assert 'id="kb-panel"' in response.text
    assert 'id="conversation-panel"' in response.text


def test_settings_allow_minimal_deepseek_configuration():
    from app.core.config import Settings

    settings = Settings(DEEPSEEK_API_KEY="test-key")

    assert settings.deepseek_base_url == "https://api.deepseek.com"
    assert settings.deepseek_chat_model == "deepseek-chat"
    assert settings.has_embedding_config is False


def test_health_status_reports_existing_local_index(monkeypatch, tmp_path):
    lexical_store = tmp_path / "lexical_chunks.json"
    lexical_store.write_text(
        json.dumps(
            [
                {"page_content": "a", "metadata": {"source": "one.txt", "filename": "one.txt"}},
                {"page_content": "b", "metadata": {"source": "one.txt", "filename": "one.txt"}},
                {"page_content": "c", "metadata": {"source": "two.txt", "filename": "two.txt"}},
            ]
        ),
        encoding="utf-8",
    )

    class FakeSettings:
        lexical_store_path = lexical_store

    monkeypatch.setattr("app.api.health.get_settings", lambda: FakeSettings())

    response = client.get("/api/health/status")

    assert response.status_code == 200
    assert response.json() == {
        "ready": True,
        "indexed_files": 2,
        "chunk_count": 3,
    }
