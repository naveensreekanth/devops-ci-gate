"""Dependency pinning auditor for requirements.txt."""

from pathlib import Path

from gate.dockerfile_check import CheckResult


def check_pinned_deps(req_path: Path) -> list[CheckResult]:
    if not req_path.is_file():
        return [CheckResult("deps.exists", False, f"Missing {req_path}")]
    unpinned = []
    total = 0
    for raw in req_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "-")):
            continue
        total += 1
        if "==" not in line:
            unpinned.append(line)
    if unpinned:
        return [
            CheckResult(
                "deps.pinned",
                False,
                f"Unpinned packages ({len(unpinned)}/{total}): {', '.join(unpinned[:5])}",
            )
        ]
    return [CheckResult("deps.pinned", True, f"All {total} packages pinned with ==")]
