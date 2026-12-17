from pathlib import Path

from pydantic import AnyHttpUrl, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(Path(__file__).resolve().parents[3] / ".env", ".env"),
        case_sensitive=True,
        extra="ignore",
        env_ignore_empty=True,
        hide_input_in_errors=True,
    )
    PROJECT_NAME: str = "AI Workflow Automation Platform"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: SecretStr = Field(min_length=32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, gt=0)
    WEBHOOK_SECRET: SecretStr | None = Field(default=None, min_length=32)
    CORS_ORIGINS: list[str] = []
    N8N_WEBHOOKS: dict[str, dict[str, AnyHttpUrl]] = {}

    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: SecretStr | None = None
    POSTGRES_DB: str = "workflow_platform"
    DATABASE_URL: str | None = None

    @property
    def database_url(self) -> str | URL:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return URL.create(
            "postgresql",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD.get_secret_value()
            if self.POSTGRES_PASSWORD
            else None,
            host=self.POSTGRES_SERVER,
            database=self.POSTGRES_DB,
        )


settings = Settings()
