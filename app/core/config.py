"""
Application configuration module.
Loads settings from environment variables with validation via Pydantic.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = "MailMind"
    app_version: str = "1.0.0"
    debug: bool = False
    secret_key: str = Field(..., alias="SECRET_KEY")

    # Database
    database_url: str = Field(..., alias="DATABASE_URL")

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_project_id: str = ""
    google_auth_uri: str = "https://accounts.google.com/o/oauth2/auth"
    google_token_uri: str = "https://oauth2.googleapis.com/token"
    google_redirect_uri: str = "http://localhost:8000/auth/callback"
    google_scopes: list[str] = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/userinfo.profile",
    ]

    # Groq AI
    groq_api_key: str = Field(..., alias="GROQ_API_KEY")
    groq_model: str = "llama-3.3-70b-versatile"

    # Telegram
    telegram_bot_token: str = Field(..., alias="TELEGRAM_BOT_TOKEN")
    telegram_webhook_url: str = ""

    # Scheduler
    email_scan_interval_minutes: int = 3
    digest_hour_utc: int = 8
    token_refresh_interval_minutes: int = 30

    # Security
    encryption_key: str = ""  # Will be derived from SECRET_KEY if not set

    # Rate Limiting
    rate_limit_requests: int = 60
    rate_limit_window_seconds: int = 60

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
