"""Live HTTP readiness and health probe."""

import httpx

from gate.dockerfile_check import CheckResult


def probe_url(base_url: str, timeout: float = 3.0) -> list[CheckResult]:
    base = base_url.rstrip("/")
    results = []
    for path in ("/healthz", "/readyz"):
        try:
            res = httpx.get(base + path, timeout=timeout)
            ok = res.status_code == 200
            results.append(CheckResult(f"probe.{path.strip('/')}", ok, f"HTTP {res.status_code}"))
        except httpx.HTTPError as exc:
            results.append(CheckResult(f"probe.{path.strip('/')}", False, str(exc)))
    return results
