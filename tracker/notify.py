import os
from datetime import datetime, timedelta
from pathlib import Path

import requests

from . import Result

ENV_FILE = Path.home() / ".iphone-tracker" / ".env"
REMIND_AFTER = timedelta(hours=24)


def _topic() -> str | None:
    if os.environ.get("NTFY_TOPIC"):
        return os.environ["NTFY_TOPIC"]
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            if line.startswith("NTFY_TOPIC="):
                return line.split("=", 1)[1].strip()
    return None


def fmt_eur(x: float) -> str:
    return f"{x:,.2f} €".replace(",", " ").replace(".", ",")


def send(title: str, message: str, click: str | None = None, priority: int = 4, tags=("iphone",)) -> bool:
    topic = _topic()
    if not topic:
        print("  [ntfy] NTFY_TOPIC absent, notification non envoyée :", title)
        return False
    payload = {"topic": topic, "title": title, "message": message, "priority": priority, "tags": list(tags)}
    if click:
        payload["click"] = click
        payload["actions"] = [{"action": "view", "label": "Voir l'offre", "url": click}]
    r = requests.post("https://ntfy.sh/", json=payload, timeout=15)
    r.raise_for_status()
    print("  [ntfy] envoyé :", title)
    return True


def maybe_alert_price(label: str, result: Result, threshold: float, state: dict, now: datetime) -> None:
    """Alerte si l'offre est dispo et ≤ seuil : nouveau passage sous le seuil,
    nouvelle baisse, ou rappel au plus une fois par 24 h."""
    hit = result.status == "ok" and result.available and result.price is not None and result.price <= threshold
    if not hit:
        state.pop("alert_price", None)
        state.pop("alert_ts", None)
        return
    last_price = state.get("alert_price")
    last_ts = datetime.fromisoformat(state["alert_ts"]) if state.get("alert_ts") else None
    if last_price is None or result.price < last_price or (last_ts and now - last_ts >= REMIND_AFTER):
        ok = send(
            title=f"{label} : {fmt_eur(result.price)}",
            message=f"iPhone 17 Pro 256 Go Argent à {fmt_eur(result.price)} (seuil {fmt_eur(threshold)})\n{result.url}",
            click=result.url,
            priority=5,
            tags=("iphone", "moneybag"),
        )
        if ok:
            state["alert_price"] = result.price
            state["alert_ts"] = now.isoformat()
