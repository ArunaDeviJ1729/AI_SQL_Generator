
"""
Application Core Configuration using Pydantic Settings.
Loads and validates settings from environment variables or .env file.
Safely constructs database connection URLs using SQLAlchemy URL.create().
"""

from pathlib import Path
from typing import List, Union, Optional

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DOTENV_PATH = ROOT_DIR / ".env"
BACKEND_DOTENV = ROOT_DIR / "backend" / ".env"


class Settings(BaseSettings):
    PROJECT_NAME: str = "AI SQL Assistant API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    API_V1_STR: str = "/api/v1"

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS Settings
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://localhost:8000",
    ]
    BACKEND_CORS_ORIGINS: Optional[List[str]] = None

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(
        cls, v: Union[str, List[str]]
    ) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, list):
            return v
        return []

    # Database Settings (PostgreSQL)
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_USER: str = "postgres"
    DATABASE_PASSWORD: str = "postgres"
    DATABASE_NAME: str = "ai_sql_assistant"
    DATABASE_URL: Optional[str] = None

    # Backward compatibility aliases for POSTGRES_*
    POSTGRES_SERVER: Optional[str] = None
    POSTGRES_PORT: Optional[int] = None
    POSTGRES_USER: Optional[str] = None
    POSTGRES_PASSWORD: Optional[str] = None
    POSTGRES_DB: Optional[str] = None

    def get_sqlalchemy_url(self) -> URL:
        """Construct a safe SQLAlchemy URL."""
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DATABASE_USER,
            password=self.DATABASE_PASSWORD,
            host=self.DATABASE_HOST,
            port=self.DATABASE_PORT,
            database=self.DATABASE_NAME,
        )

    @model_validator(mode="before")
    @classmethod
    def reconcile_environment(cls, data: dict) -> dict:
        if isinstance(data, dict):

            # Prioritize DATABASE_* variables,
            # fallback to POSTGRES_* variables
            host = (
                data.get("DATABASE_HOST")
                or data.get("POSTGRES_SERVER")
                or "localhost"
            )

            port = (
                data.get("DATABASE_PORT")
                or data.get("POSTGRES_PORT")
                or 5432
            )

            user = (
                data.get("DATABASE_USER")
                or data.get("POSTGRES_USER")
                or "postgres"
            )

            password = (
                data.get("DATABASE_PASSWORD")
                if data.get("DATABASE_PASSWORD") is not None
                else (
                    data.get("POSTGRES_PASSWORD")
                    if data.get("POSTGRES_PASSWORD") is not None
                    else "postgres"
                )
            )

            name = (
                data.get("DATABASE_NAME")
                or data.get("POSTGRES_DB")
                or "ai_sql_assistant"
            )

            data["DATABASE_HOST"] = str(host)
            data["DATABASE_PORT"] = int(port)
            data["DATABASE_USER"] = str(user)
            data["DATABASE_PASSWORD"] = str(password)
            data["DATABASE_NAME"] = str(name)

            # Safely create PostgreSQL SQLAlchemy URL
            if not data.get("DATABASE_URL"):
                safe_url = URL.create(
                    drivername="postgresql+psycopg",
                    username=str(user),
                    password=str(password),
                    host=str(host),
                    port=int(port),
                    database=str(name),
                )

                data["DATABASE_URL"] = safe_url.render_as_string(
                    hide_password=False
                )

            else:
                db_url = str(data["DATABASE_URL"])

                if db_url.startswith("postgresql+psycopg2://"):
                    data["DATABASE_URL"] = db_url.replace(
                        "postgresql+psycopg2://",
                        "postgresql+psycopg://",
                        1,
                    )

                elif db_url.startswith("postgresql://"):
                    data["DATABASE_URL"] = db_url.replace(
                        "postgresql://",
                        "postgresql+psycopg://",
                        1,
                    )

            # Sync CORS_ORIGINS from BACKEND_CORS_ORIGINS
            if (
                data.get("BACKEND_CORS_ORIGINS")
                and not data.get("CORS_ORIGINS")
            ):
                data["CORS_ORIGINS"] = data["BACKEND_CORS_ORIGINS"]

            # Fallback for OPENAI_API_KEY to GROQ_API_KEY if needed
            if data.get("OPENAI_API_KEY") and not data.get("GROQ_API_KEY"):
                data["GROQ_API_KEY"] = data["OPENAI_API_KEY"]

        return data

    # ==========================================================
    # Groq AI Settings
    # ==========================================================
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    GROQ_MAX_TOKENS: int = 1000
    GROQ_TEMPERATURE: float = 0.1



    # ==========================================================
    # Query Execution & Safety Constraints
    # ==========================================================
    MAX_QUERY_LIMIT: int = 100
    QUERY_TIMEOUT_SECONDS: int = 10

    # ==========================================================
    # Pydantic Settings Configuration
    # ==========================================================
    model_config = SettingsConfigDict(
        env_file=(
            DOTENV_PATH,
            BACKEND_DOTENV,
            ".env",
            "../.env",
        ),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
