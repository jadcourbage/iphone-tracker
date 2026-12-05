import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from . import DATA_DIR, Result

STATE_DIR = DATA_DIR / "state"


def now() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def _read(path: Path, default):
    if path.exists():
        return json.loads(path.read_text())
    return default


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    tmp.replace(path)


def append(site: str, label: str, result: Result) -> None:
    """Ajoute un point à data/<site>.json (lu par la page web)."""
    path = DATA_DIR / f"{site}.json"
    data = _read(path, {"site": site, "label": label, "points": []})
    data["label"] = label
    point = {"ts": now().isoformat()} | {k: v for k, v in asdict(result).items() if v is not None}
    data["points"].append(point)
    _write(path, data)


def load_state(site: str) -> dict:
    return _read(STATE_DIR / f"{site}.json", {})


def save_state(site: str, state: dict) -> None:
    _write(STATE_DIR / f"{site}.json", state)
