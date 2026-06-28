"""Application configuration — the boundary between the outside world and our code.

Environment variables and the local `.env` file enter here, get validated and typed,
and leave as a single shared `settings` object that the rest of the app imports:

    from invoices.core.config import settings

Construct once, validate up front, trust the types everywhere downstream.
"""

from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# config.py lives at <root>/src/invoices/core/config.py, so parents[3] is <root>.
# Anchoring .env to this absolute path makes config load regardless of the current
# working directory (CLI from any folder, PyCharm, pytest, Docker).
PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Typed, validated application settings.

    Field names map (case-insensitively) to env var names, e.g.
    `database_url` <- `DATABASE_URL`. Each value resolves in priority order:
    real environment variable  ->  `.env` file  ->  the default written below.
    """

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",  # absolute path, independent of CWD
        extra="ignore",        # ignore env/.env keys that don't match a field
        case_sensitive=False,  # DATABASE_URL and database_url are the same
    )

    # --- Database (Phase 3) ---
    # Required: no default, so the app refuses to start if it's missing.
    database_url: str

    # --- Azure Document Intelligence (Phase 1/2) ---
    # Optional *for now* — not provisioned yet. We tighten these to required in Phase 1.
    documentintelligence_endpoint: str | None = None
    documentintelligence_key: str | None = None

    # --- Azure AI Search (Phase 1/4) ---
    azure_search_endpoint: str | None = None
    azure_search_key: str | None = None
    azure_search_index: str = "invoices"

    # --- App ---
    # Literal constrains the allowed values: anything else fails validation at startup.
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


# The one shared, validated instance. Imported everywhere; not re-read per use.
settings = Settings()
