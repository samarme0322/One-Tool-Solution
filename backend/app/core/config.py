from __future__ import annotations

import os
import platform
from pathlib import Path
from urllib.parse import quote

from pydantic import Field
from pydantic_settings import BaseSettings


def _get_app_data_dir() -> Path:
    """Return platform-aware application data directory."""
    system = platform.system().lower()
    if system == "windows":
        base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
    elif system == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:  # Linux / other POSIX
        base = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    app_dir = base / "UAT"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


_APP_DATA = _get_app_data_dir()


class Settings(BaseSettings):
    app_name: str = "UAT"

    database_url: str = Field(
        default_factory=lambda: "sqlite:///" + str(_APP_DATA / "uat.db"),
        alias="DATABASE_URL",
    )
    upload_dir: str = Field(
        default_factory=lambda: str(_APP_DATA / "uploads"),
        alias="UPLOAD_DIR",
    )
    output_dir: str = Field(
        default_factory=lambda: str(_APP_DATA / "outputs"),
        alias="OUTPUT_DIR",
    )

    ollama_model: str = Field(default="llama3.1:8b", alias="OLLAMA_MODEL")
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

# Ensure directories exist at import time
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.output_dir).mkdir(parents=True, exist_ok=True)
