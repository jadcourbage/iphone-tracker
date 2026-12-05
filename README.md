# Suivi de prix : iPhone 17 Pro 256 Go Argent reconditionné

Ce projet relève environ toutes les heures, via GitHub Actions, le prix de :
- **Certideal** : Premium ;
- **Recommerce** : Très bon état avec batterie neuve.

Quand une offre disponible est à **970 € ou moins**, une notification push ntfy arrive avec le prix et le lien. La page `index.html`, servie par GitHub Pages, affiche l'historique des prix.

Back Market n'est pas suivi : sa protection Cloudflare bloque tout navigateur automatisé. La page web affiche un lien pour vérifier à la main.

## Installation

1. **ntfy** : installe l'appli ntfy (iOS ou Android) et abonne-toi au sujet secret défini dans le secret GitHub `NTFY_TOPIC`.
2. **GitHub** : secret `NTFY_TOPIC`, Pages sur `main` / racine, et le workflow « Relevé des prix » (cron horaire, lançable à la main avec un seuil de test).

## En local

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m tracker.run --no-jitter                 # relevé immédiat
NTFY_TOPIC=... .venv/bin/python -m tracker.run --no-jitter --threshold 2000   # tester l'alerte
.venv/bin/pytest
```

## Comportement

- Une seule page vue par site et par passage, avec un délai aléatoire de 0 à 10 min et aucune nouvelle tentative immédiate.
- En cas de 403 ou 429 : backoff (on saute 1, 2 puis 4 heures). Une notification prévient si un site échoue depuis 24 h.
- Alertes : nouveau passage sous le seuil, nouvelle baisse, ou rappel au plus une fois par 24 h.
- Données : `data/<site>.json` (historique) et `data/state/<site>.json` (backoff et alertes).
