"""Environment template parity checker (.env.example vs environment / .env)."""

import os
from pathlib import Path

from gate.dockerfile_check import CheckResult


def parse_env_keys(path: Path) -> list[str]:
    keys = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        keys.append(line.split("=", 1)[0].strip())
    return keys


def check_env_parity(example_path: Path, env_path: Path | None = None) -> list[CheckResult]:
    if not example_path.is_file():
        return [CheckResult("env.example_exists", False, f"Missing {example_path}")]
    required = parse_env_keys(example_path)
    if not required:
        return [CheckResult("env.keys", True, "No required keys declared")]

    present = set(os.environ.keys())
    if env_path and env_path.is_file():
        present.update(parse_env_keys(env_path))

    missing = [k for k in required if k not in present]
    if missing:
        return [CheckResult("env.parity", False, f"Missing keys: {', '.join(missing)}")]
    return [CheckResult("env.parity", True, f"All {len(required)} env keys present")]
