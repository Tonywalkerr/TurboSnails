from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    secret_key: str
    session_cookies: str = "turbo_session"
    session_max_age: int = 60 * 60 * 24 * 14 
    session_https_only: bool = False

settings = Settings()