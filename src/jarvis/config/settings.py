from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field


class AppSettings(BaseModel):
    model_config = ConfigDict(extra="ignore")

    provider: str = "openai"
    model: str = "gpt-4o-mini"
    endpoint: str = "https://api.openai.com/v1"
    language: Literal["it", "en"] = "it"
    theme: Literal["dark", "light"] = "dark"
    notifications_enabled: bool = True


class SettingsManager:
    def __init__(self, base_dir: Path | None = None) -> None:
        load_dotenv()
        self.base_dir = base_dir or Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "JARVIS"
        self.file_path = self.base_dir / "settings.json"
        self._settings = self._load()

    @property
    def settings(self) -> AppSettings:
        return self._settings

    def _load(self) -> AppSettings:
        data: dict[str, object] = {}
        if self.file_path.exists():
            try:
                data = json.loads(self.file_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                data = {}

        data.setdefault("provider", os.getenv("JARVIS_AI_PROVIDER", "openai"))
        data.setdefault("model", os.getenv("JARVIS_AI_MODEL", "gpt-4o-mini"))
        data.setdefault("endpoint", os.getenv("JARVIS_AI_ENDPOINT", "https://api.openai.com/v1"))
        data.setdefault("language", os.getenv("JARVIS_LANGUAGE", "it"))
        data.setdefault("theme", os.getenv("JARVIS_THEME", "dark"))
        return AppSettings.model_validate(data)

    def save(self, settings: AppSettings) -> None:
        self.base_dir.mkdir(parents=True, exist_ok=True)
        payload = settings.model_dump()
        temporary = self.file_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.file_path)
        self._settings = settings

    def api_key_is_configured(self) -> bool:
        return bool(os.getenv("JARVIS_AI_API_KEY"))
