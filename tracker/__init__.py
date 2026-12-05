import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def load_config() -> dict:
    with open(ROOT / "config.toml", "rb") as f:
        return tomllib.load(f)


@dataclass
class Result:
    """Résultat d'un relevé pour un site."""

    status: str  # "ok" | "unavailable" | "blocked" | "error"
    price: float | None = None
    available: bool = False
    url: str | None = None
    detail: str | None = None


class Blocked(Exception):
    """Le site a refusé la requête (403, défi anti-bot...)."""
