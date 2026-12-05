from pathlib import Path

from tracker import load_config
from tracker.sites import certideal, recommerce

FIX = Path(__file__).parent / "fixtures"
CFG = load_config()["sites"]


def test_certideal_premium():
    r = certideal.parse((FIX / "certideal.html").read_text(), CFG["certideal"])
    assert r.price == 1142.99
    assert r.url.endswith("-21351")


def test_recommerce_tres_bon_batterie_neuve():
    r = recommerce.parse((FIX / "recommerce.html").read_text(), CFG["recommerce"])
    assert r.price == 1109.90
    assert r.available
