from datetime import datetime, timedelta, timezone

from tracker import Result, notify

T0 = datetime(2026, 12, 5, tzinfo=timezone.utc)


def run(monkeypatch, seq):
    sent, state = [], {}
    monkeypatch.setattr(notify, "send", lambda **kw: sent.append(kw["title"]) or True)
    for hours, price, ok in seq:
        r = Result(status="ok" if ok else "unavailable", price=price, available=ok, url="u")
        notify.maybe_alert_price("X", r, 950, state, T0 + timedelta(hours=hours))
    return sent


def test_alert_once_then_on_drop_then_daily(monkeypatch):
    sent = run(monkeypatch, [(0, 1000, True), (1, 940, True), (2, 940, True), (3, 930, True), (27, 930, True)])
    assert len(sent) == 3  # 940, 930, rappel 24 h


def test_unavailable_never_alerts_and_resets(monkeypatch):
    sent = run(monkeypatch, [(0, 900, False), (1, 900, True), (2, 900, False), (3, 900, True)])
    assert len(sent) == 2
