# devops-ci-gate

![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?logo=docker&logoColor=white)

Pre-deployment CI/CD readiness gate, configuration auditor, and live container health probe.

---

## Architecture

```mermaid
flowchart LR
    PR["Push / Pull Request"] --> CI["GitHub Actions"]
    CI --> Lint["ruff check"]
    CI --> Tests["pytest"]
    CI --> Gate["ci-gate CLI"]
    Gate --> D["Dockerfile Audit"]
    Gate --> E[".env Parity"]
    Gate --> P["Pinned Deps"]
    Tests --> Build["Docker Build"]
    Build --> Smoke["Live /healthz + /readyz Probe"]
```

---

## Demo

### 1. Run Pre-Deploy Gate
```bash
python -m gate.cli --root .
```
```text
[PASS] dockerfile.from          Pinned base image
[PASS] dockerfile.non_root      Non-root USER configured
[PASS] dockerfile.healthcheck   HEALTHCHECK instruction present
[PASS] env.parity               All 3 env keys present
[PASS] deps.pinned              All 4 packages pinned with ==
```

### 2. JSON Output (for CI Pipelines)
```bash
python -m gate.cli --root . --probe http://127.0.0.1:8080 --json
```
```json
{
  "passed": true,
  "checks": [
    { "name": "dockerfile.from", "passed": true, "detail": "Pinned base image" },
    { "name": "probe.healthz", "passed": true, "detail": "HTTP 200" },
    { "name": "probe.readyz", "passed": true, "detail": "HTTP 200" }
  ]
}
```

### 3. Run Service & Container
```bash
docker compose up --build
```

| Endpoint | Purpose |
|---|---|
| `GET /healthz` | Liveness & uptime |
| `GET /readyz` | Validates `REQUIRED_ENV` (`200` / `503`) |
| `GET /metrics` | Request counter & uptime |

---

## Local Test
```bash
pip install -r requirements.txt
pytest -v
```
