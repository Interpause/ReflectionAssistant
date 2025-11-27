"""Type declaration for .env file."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Type declaration for .env file."""

    telegram_bot_token: str = Field(..., description="Telegram Bot Token")
    telegram_chat_id: int = Field(..., description="Telegram Chat ID to ping")
    storage_path: Path = Field(
        default=Path("reflections"), description="Path to store reflection files"
    )
    lancedb_path: Path = Field(
        default=Path("lancedb_data"), description="Path to store LanceDB data"
    )
    google_api_key: str = Field(..., description="Google API Key for Gemini")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
