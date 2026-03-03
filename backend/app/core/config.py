"""
Configuration management using Pydantic Settings.

Loads environment variables with validation.
"""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable validation."""

    # Google Cloud
    google_cloud_project: str = Field(..., alias="GOOGLE_CLOUD_PROJECT")
    google_cloud_region: str = Field("us-central1", alias="GOOGLE_CLOUD_REGION")
    google_application_credentials: Optional[str] = Field(
        None, alias="GOOGLE_APPLICATION_CREDENTIALS"
    )

    # Gemini API
    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")
    gemini_model_presence: str = Field(
        "gemini-2.5-flash-live", alias="GEMINI_MODEL_PRESENCE"
    )
    gemini_model_chronicle: str = Field(
        "gemini-2.5-pro", alias="GEMINI_MODEL_CHRONICLE"
    )
    gemini_model_conductor: str = Field(
        "gemini-2.5-flash", alias="GEMINI_MODEL_CONDUCTOR"
    )

    # Redis
    redis_dsn: RedisDsn = Field(..., alias="REDIS_DSN")
    redis_host: str = Field(..., alias="REDIS_HOST")
    redis_port: int = Field(6379, alias="REDIS_PORT")
    redis_password: Optional[str] = Field(None, alias="REDIS_PASSWORD")

    # Firestore
    firestore_emulator_host: Optional[str] = Field(
        None, alias="FIRESTORE_EMULATOR_HOST"
    )

    # Cloud Storage
    gcs_bucket_name: str = Field(..., alias="GCS_BUCKET_NAME")

    # Pub/Sub
    pubsub_topic_presence: str = Field("presence-events", alias="PUBSUB_TOPIC_PRESENCE")
    pubsub_topic_chronicle: str = Field(
        "chronicle-output", alias="PUBSUB_TOPIC_CHRONICLE"
    )
    pubsub_topic_conductor: str = Field(
        "conductor-actions", alias="PUBSUB_TOPIC_CONDUCTOR"
    )

    # ElevenLabs
    elevenlabs_api_key: Optional[str] = Field(None, alias="ELEVENLABS_API_KEY")
    elevenlabs_voice_id: Optional[str] = Field(None, alias="ELEVENLABS_VOICE_ID")

    # Application
    app_env: str = Field("development", alias="APP_ENV")
    app_debug: bool = Field(True, alias="APP_DEBUG")
    log_level: str = Field("INFO", alias="APP_LOG_LEVEL")
    session_timeout_seconds: int = Field(3600, alias="SESSION_TIMEOUT_SECONDS")
    max_concurrent_sessions: int = Field(1000, alias="MAX_CONCURRENT_SESSIONS")

    # CORS
    cors_origins: List[str] = Field(default_factory=list, alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, v: str | List[str]) -> List[str]:
        """Split comma-separated CORS origins."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env == "development"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.app_env == "testing"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Uses lru_cache to avoid re-reading environment on every call.
    """
    return Settings()
