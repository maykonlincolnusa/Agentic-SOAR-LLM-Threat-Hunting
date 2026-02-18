from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "agentic-soar"
    environment: str = "dev"
    log_level: str = "INFO"

    api_key: str = "change-me"
    openai_api_key: str | None = None
    model_name: str = "gpt-4.1-mini"

    knowledge_dir: Path = Path("data/knowledge")
    mitre_mapping_file: Path = Path("data/mitre_techniques.yml")
    playbooks_file: Path = Path("data/playbooks.yml")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

