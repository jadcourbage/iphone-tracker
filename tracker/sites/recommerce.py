import json
import re

from .. import Result
from ..http import fetch


def parse(html: str, cfg: dict) -> Result:
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        if data.get("@type") != "Product":
            continue
        offers = data.get("offers", {}).get("offers", [])
        for o in offers:
            if cfg["sku_marker"] in o.get("sku", ""):
                available = o.get("availability", "").endswith("InStock")
                return Result(
                    status="ok" if available else "unavailable",
                    price=round(float(o["price"]), 2),
                    available=available,
                    url=cfg["url"],
                )
        return Result(status="unavailable", url=cfg["url"], detail="SKU absent")
    raise ValueError("JSON-LD Product introuvable")


def scrape(cfg: dict) -> Result:
    return parse(fetch(cfg["url"]), cfg)
