"""Relevé des prix. Usage :
    python -m tracker.run --sites certideal,recommerce
Options : --no-jitter, --threshold 2000 (pour tester l'alerte)
"""

import argparse
import random
import time
from datetime import datetime, timedelta

from . import Blocked, Result, load_config
from . import notify, store

FAILING_ALERT_AFTER = timedelta(hours=24)


def scrape(site: str, cfg: dict, args) -> Result:
    if site == "certideal":
        from .sites import certideal
        return certideal.scrape(cfg)
    if site == "recommerce":
        from .sites import recommerce
        return recommerce.scrape(cfg)
    raise ValueError(f"site inconnu : {site}")


def run_site(site: str, cfg: dict, threshold: float, args) -> None:
    label = cfg["label"]
    state = store.load_state(site)
    now = store.now()

    if not args.force and state.get("skip_until") and now < datetime.fromisoformat(state["skip_until"]):
        print(f"{label}: en pause (backoff) jusqu'à {state['skip_until']}")
        return

    try:
        result = scrape(site, cfg, args)
    except Blocked as e:
        result = Result(status="blocked", url=cfg["url"], detail=str(e))
    except Exception as e:  # un site en panne ne doit pas bloquer les autres
        result = Result(status="error", url=cfg["url"], detail=f"{type(e).__name__}: {e}"[:300])

    print(f"{label}: {result.status} {result.price} {result.detail or ''}")
    store.append(site, label, result)

    # Backoff exponentiel sur blocage (403/429) : on saute 1, 2 puis 4 passages horaires.
    if result.status == "blocked":
        n = state.get("blocks", 0) + 1
        state["blocks"] = n
        skip_hours = min(2 ** (n - 1), 4)
        state["skip_until"] = (now + timedelta(hours=skip_hours, minutes=-10)).isoformat()
    else:
        state.pop("blocks", None)
        state.pop("skip_until", None)

    # Prévenir une seule fois si le site échoue depuis plus de 24 h.
    if result.status in ("blocked", "error"):
        since = state.setdefault("failing_since", now.isoformat())
        if not state.get("failing_notified") and now - datetime.fromisoformat(since) >= FAILING_ALERT_AFTER:
            hint = "Le site bloque ou a changé : le parseur doit peut-être être mis à jour."
            if notify.send(f"Suivi {label} en échec depuis 24 h", f"{result.detail}\n{hint}", priority=3, tags=("warning",)):
                state["failing_notified"] = True
    else:
        state.pop("failing_since", None)
        state.pop("failing_notified", None)

    notify.maybe_alert_price(label, result, threshold, state, now)
    store.save_state(site, state)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites", default="certideal,recommerce")
    ap.add_argument("--jitter", type=int, default=600, help="délai aléatoire max avant le relevé (s)")
    ap.add_argument("--no-jitter", action="store_true")
    ap.add_argument("--force", action="store_true", help="ignorer le backoff")
    ap.add_argument("--threshold", type=float)
    args = ap.parse_args()

    config = load_config()
    threshold = args.threshold if args.threshold is not None else config["threshold"]
    sites = [s.strip() for s in args.sites.split(",") if s.strip()]

    if not args.no_jitter and args.jitter > 0:
        delay = random.randint(0, args.jitter)
        print(f"Attente de {delay} s avant le relevé")
        time.sleep(delay)

    for i, site in enumerate(sites):
        if i:
            time.sleep(random.uniform(5, 20))  # espacer les sites
        run_site(site, config["sites"][site], threshold, args)


if __name__ == "__main__":
    main()
