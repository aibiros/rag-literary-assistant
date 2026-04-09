from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    deepseek_api_key: str = Field(..., alias="DEEPSEEK_API_KEY")
    deepseek_base_url: str = Field("https://api.deepseek.com", alias="DEEPSEEK_BASE_URL")
    deepseek_chat_model: str = Field("deepseek-chat", alias="DEEPSEEK_CHAT_MODEL")
    embedding_api_key: str | None = Field(None, alias="EMBEDDING_API_KEY")
    embedding_base_url: str | None = Field(None, alias="EMBEDDING_BASE_URL")
    embedding_model: str | None = Field(None, alias="EMBEDDING_MODEL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )

    @property
    def docs_dir(self) -> Path:
        return ROOT_DIR / "data" / "docs"

    @property
    def chroma_dir(self) -> Path:
        return ROOT_DIR / "data" / "chroma"

    @property
    def samples_dir(self) -> Path:
        return ROOT_DIR / "data" / "samples"

    @property
    def lexical_store_path(self) -> Path:
        return self.chroma_dir / "lexical_chunks.json"

    @property
    def has_embedding_config(self) -> bool:
        return all(
            self._is_real_value(value)
            for value in (self.embedding_api_key, self.embedding_base_url, self.embedding_model)
        )

    @staticmethod
    def _is_real_value(value: str | None) -> bool:
        return bool(value and not value.startswith("your-"))


def get_settings() -> Settings:
    return Settings()
