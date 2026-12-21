from pathlib import Path

from gate.cli import main
from gate.deps_check import check_pinned_deps
from gate.dockerfile_check import check_dockerfile
from gate.env_check import check_env_parity


def test_dockerfile_passes(tmp_path: Path):
    df = tmp_path / "Dockerfile"
    df.write_text(
        "FROM python:3.12-slim\nUSER appuser\nHEALTHCHECK CMD true\n",
        encoding="utf-8",
    )
    res = check_dockerfile(df)
    assert all(r.passed for r in res)


def test_dockerfile_flags_latest_and_root(tmp_path: Path):
    df = tmp_path / "Dockerfile"
    df.write_text("FROM python:latest\n", encoding="utf-8")
    res = {r.name: r.passed for r in check_dockerfile(df)}
    assert not res["dockerfile.from"]
    assert not res["dockerfile.non_root"]
    assert not res["dockerfile.healthcheck"]


def test_env_parity(tmp_path: Path, monkeypatch):
    ex = tmp_path / ".env.example"
    ex.write_text("FOO=1\nBAR=2\n", encoding="utf-8")
    monkeypatch.setenv("FOO", "x")
    monkeypatch.delenv("BAR", raising=False)
    assert not check_env_parity(ex)[0].passed
    monkeypatch.setenv("BAR", "y")
    assert check_env_parity(ex)[0].passed


def test_pinned_deps(tmp_path: Path):
    req = tmp_path / "requirements.txt"
    req.write_text("fastapi==0.115.6\nuvicorn>=0.32.0\n", encoding="utf-8")
    assert not check_pinned_deps(req)[0].passed
    req.write_text("fastapi==0.115.6\nuvicorn==0.34.0\n", encoding="utf-8")
    assert check_pinned_deps(req)[0].passed


def test_cli_on_repo(monkeypatch, capsys):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("LOG_LEVEL", "info")
    monkeypatch.setenv("REQUIRED_ENV", "APP_ENV,LOG_LEVEL")
    code = main(["--root", ".", "--json"])
    assert code == 0
    assert '"passed": true' in capsys.readouterr().out


def test_cli_markdown(monkeypatch, capsys):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("LOG_LEVEL", "info")
    monkeypatch.setenv("REQUIRED_ENV", "APP_ENV,LOG_LEVEL")
    code = main(["--root", ".", "--markdown"])
    assert code == 0
    out = capsys.readouterr().out
    assert "| Check | Status | Detail |" in out
    assert "`dockerfile.from`" in out
