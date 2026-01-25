from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    cors_origins: list[str]
    artifacts_dir: str


def get_settings() -> Settings:
    cors_origins_raw = os.getenv("CORS_ORIGINS", "http://localhost:5173")
    cors_origins = [o.strip() for o in cors_origins_raw.split(",") if o.strip()]
    repo_root = Path(__file__).resolve().parents[2]
    default_artifacts_dir = str(repo_root / "backend" / "artifacts")
    artifacts_dir = os.getenv("ARTIFACTS_DIR", default_artifacts_dir)
    return Settings(cors_origins=cors_origins, artifacts_dir=artifacts_dir)

