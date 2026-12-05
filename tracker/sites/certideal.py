import json
import re

from .. import Result
from ..http import fetch


def _extract_js_object(html: str, var_name: str) -> dict:
    """Extrait `var <name>={...};` en équilibrant les accolades (hors chaînes)."""
    m = re.search(r"var\s+" + re.escape(var_name) + r"\s*=\s*\{", html)
    if not m:
        raise ValueError(f"{var_name} introuvable")
    start = m.end() - 1
    depth, in_str, esc = 0, False, False
    for i in range(start, len(html)):
        c = html[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return json.loads(html[start : i + 1])
    raise ValueError(f"{var_name} non terminé")


def parse(html: str, cfg: dict) -> Result:
    products = _extract_js_object(html, "combinationProducts")
    feat, value = str(cfg["grade_feature"]), int(cfg["grade_value"])
    matches = [p for p in products.values() if int(p.get(feat, -1) or -1) == value]
    if not matches:
        return Result(status="unavailable", url=cfg["url"], detail="variante Premium absente")
    p = matches[0]
    available = bool(p.get("available_for_order")) and int(p.get("availableQty") or 0) > 0
    return Result(
        status="ok" if available else "unavailable",
        price=float(p["price"]),
        available=available,
        url=p.get("link") or cfg["url"],
    )


def scrape(cfg: dict) -> Result:
    return parse(fetch(cfg["url"]), cfg)
