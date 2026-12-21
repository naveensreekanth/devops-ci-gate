from fastapi.testclient import TestClient

from app.main import app
from gate.probe import probe_url


def test_health_and_metrics():
    c = TestClient(app)
    r = c.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    m = c.get("/metrics")
    assert m.status_code == 200
    assert m.json()["requests_total"] >= 1


def test_readyz_checks_required_env(monkeypatch):
    c = TestClient(app)
    monkeypatch.setenv("REQUIRED_ENV", "MISSING_SECRET_KEY")
    monkeypatch.delenv("MISSING_SECRET_KEY", raising=False)
    assert c.get("/readyz").status_code == 503

    monkeypatch.setenv("MISSING_SECRET_KEY", "ok")
    assert c.get("/readyz").status_code == 200


def test_probe_unreachable():
    res = probe_url("http://127.0.0.1:59999", timeout=0.3)
    assert all(not r.passed for r in res)
