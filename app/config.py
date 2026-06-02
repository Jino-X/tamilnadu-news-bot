from functools import lru_cache
from typing import Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # App
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    secret_key: str

    # NewsData.io
    newsdata_api_key: str
    newsdata_base_url: str = "https://newsdata.io/api/1/news"
    news_country: str = "in"
    news_language: str = "ta,en"
    news_query: str = "Tamil Nadu"
    news_max_results: int = 5

    # Twilio
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_whatsapp_from: str = "whatsapp:+14155238886"
    twilio_whatsapp_to: str

    # Scheduler
    news_interval_hours: int = 1

    # Database
    database_url: str = "sqlite+aiosqlite:///./news_bot.db"

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if not v or v == "your-secret-key-here":
            raise ValueError("SECRET_KEY must be set to a secure value")
        return v

    @field_validator("newsdata_api_key")
    @classmethod
    def validate_newsdata_api_key(cls, v: str) -> str:
        if not v or v == "your_newsdata_api_key":
            raise ValueError("NEWSDATA_API_KEY must be set")
        return v

    @field_validator("twilio_account_sid")
    @classmethod
    def validate_twilio_account_sid(cls, v: str) -> str:
        if not v or v == "your_twilio_account_sid":
            raise ValueError("TWILIO_ACCOUNT_SID must be set")
        return v

    @field_validator("twilio_auth_token")
    @classmethod
    def validate_twilio_auth_token(cls, v: str) -> str:
        if not v or v == "your_twilio_auth_token":
            raise ValueError("TWILIO_AUTH_TOKEN must be set")
        return v

    @field_validator("twilio_whatsapp_to")
    @classmethod
    def validate_twilio_whatsapp_to(cls, v: str) -> str:
        if not v or "XXXXXXXXXX" in v:
            raise ValueError("TWILIO_WHATSAPP_TO must be set with a valid phone number")
        return v

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
