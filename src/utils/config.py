"""Configuration management"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Database
    database_url: str = "postgresql://localhost/food_tracker"

    # API Keys
    slack_webhook_url: Optional[str] = None
    sendgrid_api_key: Optional[str] = None

    # Email
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_use_tls: bool = True
    sender_email: Optional[str] = None
    sender_password: Optional[str] = None
    default_email_recipients: str = ""

    # Scheduler
    schedule_hour: int = 9
    schedule_minute: int = 0
    timezone: str = "Europe/London"

    # NLP
    nlp_model: str = "en_core_web_sm"
    confidence_threshold: float = 0.5

    # Application
    debug: bool = False
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Feature flags
    enable_email: bool = True
    enable_slack: bool = True
    enable_rss: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
