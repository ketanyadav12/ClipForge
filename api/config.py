from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: Literal["development", "production"] = "development"
    secret_key: str = "dev-secret-key-change-in-prod"
    frontend_url: str = "http://localhost:3000"
    allowed_origins: str = "http://localhost:3000"

    database_url: str = "sqlite:///./data/clipforge.db"
    redis_url: str = "redis://redis:6379/0"

    storage_backend: Literal["local", "s3"] = "local"
    local_storage_path: str = "./data/uploads"
    s3_bucket: str = ""
    s3_endpoint_url: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"

    llm_provider: Literal["gemini", "claude"] = "gemini"
    gemini_api_key: str = ""
    anthropic_api_key: str = ""

    whisper_model_size: str = "small"
    whisper_device: str = "cpu"
    use_hosted_transcription: bool = False
    hosted_transcription_api_key: str = ""

    max_upload_size_mb: int = 500
    max_video_duration_seconds: int = 3600
    default_user_credits: int = 10
    max_clips_per_project: int = 10

    @property
    def cors_origins(self) -> list[str]:
        origins = [o.strip() for o in self.allowed_origins.split(",") if o.strip()]
        # Always allow localhost for local dev
        for port in ("3000", "3001"):
            o = f"http://localhost:{port}"
            if o not in origins:
                origins.append(o)
        return origins


settings = Settings()
