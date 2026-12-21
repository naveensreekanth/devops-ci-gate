"""CLI entrypoint for devops-ci-gate."""

import argparse
import json
import sys
from pathlib import Path

from gate.deps_check import check_pinned_deps
from gate.dockerfile_check import CheckResult, check_dockerfile
from gate.env_check import check_env_parity
from gate.probe import probe_url


def run_audit(root: Path, probe: str | None = None) -> list[CheckResult]:
    results: list[CheckResult] = []
    results.extend(check_dockerfile(root / "Dockerfile"))
    results.extend(check_env_parity(root / ".env.example", root / ".env"))
    results.extend(check_pinned_deps(root / "requirements.txt"))
    if probe:
        results.extend(probe_url(probe))
    return results


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="CI/CD pre-deploy readiness gate")
    p.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("--probe", help="Base URL of running service (e.g. http://127.0.0.1:8080)")
    p.add_argument("--json", action="store_true", help="Output JSON report")
    p.add_argument("--markdown", action="store_true", help="Output Markdown summary table")
    args = p.parse_args(argv)

    results = run_audit(args.root, args.probe)
    passed = all(r.passed for r in results)

    if args.json:
        print(
            json.dumps(
                {
                    "passed": passed,
                    "checks": [r.__dict__ for r in results],
                },
                indent=2,
            )
        )
    elif args.markdown:
        print("| Check | Status | Detail |")
        print("|---|---|---|")
        for r in results:
            status = "PASS" if r.passed else "FAIL"
            print(f"| `{r.name}` | {status} | {r.detail} |")
    else:
        for r in results:
            tag = "PASS" if r.passed else "FAIL"
            print(f"[{tag}] {r.name:24s} {r.detail}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
