"""Loader for shared/seed JSON files (single source of truth)."""

import json
from pathlib import Path

from app.core.config import get_settings


def seed_dir() -> Path:
    settings = get_settings()
    if settings.seed_path:
        return Path(settings.seed_path)
    # backend/app/seed -> repo root/shared/seed
    return Path(__file__).resolve().parents[3] / "shared" / "seed"


def load_json(name: str) -> dict | list | None:
    path = seed_dir() / name
    if not path.exists():
        raise FileNotFoundError(f"Seed file not found: {path}")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)
