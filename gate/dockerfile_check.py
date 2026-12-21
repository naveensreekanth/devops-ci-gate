"""Dockerfile best-practice and security auditor."""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def check_dockerfile(path: Path) -> list[CheckResult]:
    if not path.is_file():
        return [CheckResult("dockerfile.exists", False, f"Missing {path}")]
    text = path.read_text(encoding="utf-8")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    upper = "\n".join(lines).upper()

    has_from = any(ln.upper().startswith("FROM ") for ln in lines)
    has_latest = any(ln.upper().startswith("FROM ") and ":LATEST" in ln.upper() for ln in lines)
    has_user = any(ln.upper().startswith("USER ") and "ROOT" not in ln.upper() for ln in lines)
    has_health = "HEALTHCHECK " in upper

    return [
        CheckResult("dockerfile.from", has_from and not has_latest, "Pinned base image" if has_from and not has_latest else "Missing FROM or uses :latest"),
        CheckResult("dockerfile.non_root", has_user, "Non-root USER configured" if has_user else "Add non-root USER"),
        CheckResult("dockerfile.healthcheck", has_health, "HEALTHCHECK instruction present" if has_health else "Missing HEALTHCHECK instruction"),
    ]
