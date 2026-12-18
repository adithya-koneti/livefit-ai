from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "LiveFit AI"
    app_env: str = "local"
    database_url: str = "sqlite:///./livefit.db"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    beyond_presence_api_key: str = ""
    beyond_presence_agent_id: str = ""
    beyond_presence_enabled: bool = False
    max_upload_mb: int = 100
    max_clip_seconds: int = 90


@lru_cache
def get_settings() -> Settings:
    return Settings()

