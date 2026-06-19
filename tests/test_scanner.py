from __future__ import annotations

import json
from pathlib import Path

import pytest

from repo_ready.cli import main
from repo_ready.scanner import Severity, scan_repository


def _basic_project(tmp_path: Path) -> Path:
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(
        ".env\n.venv/\n__pycache__/\n", encoding="utf-8"
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_demo.py").write_text("def test_ok(): pass\n", encoding="utf-8")
    return tmp_path


def test_detects_sensitive_filename_without_reading_value(tmp_path: Path) -> None:
    root = _basic_project(tmp_path)
    secret_value = "do-not" + "-print-this"
    (root / ".env").write_text(f"PASSWORD='{secret_value}'\n", encoding="utf-8")

    report = scan_repository(root)

    finding = next(item for item in report.findings if item.code == "secret.filename")
    assert finding.severity == Severity.ERROR
    assert finding.path == ".env"
    assert secret_value not in finding.message


def test_detects_large_file_with_custom_threshold(tmp_path: Path) -> None:
    root = _basic_project(tmp_path)
    (root / "payload.bin").write_bytes(b"x" * 2048)

    report = scan_repository(root, large_mb=0.001)

    assert any(item.code == "file.large" and item.path == "payload.bin" for item in report.findings)


def test_ignored_directories_are_not_scanned(tmp_path: Path) -> None:
    root = _basic_project(tmp_path)
    secret = root / ".venv" / "private.key"
    secret.parent.mkdir()
    secret.write_text("not scanned", encoding="utf-8")

    report = scan_repository(root)

    assert not any(item.path.startswith(".venv/") for item in report.findings)


def test_missing_basics_and_tests_are_reported(tmp_path: Path) -> None:
    report = scan_repository(tmp_path)
    codes = {item.code for item in report.findings}

    assert "repo.readme_missing" in codes
    assert "repo.gitignore_missing" in codes
    assert "tests.missing" in codes


def test_json_cli_output_and_error_exit(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / ".env").write_text("VALUE=1\n", encoding="utf-8")

    exit_code = main(["check", str(tmp_path), "--json"])
    payload = json.loads(capsys.readouterr().out)

    assert exit_code == 1
    assert payload["summary"]["error"] >= 1
    assert payload["root"] == str(tmp_path.resolve())


def test_strict_mode_fails_on_warning(tmp_path: Path) -> None:
    root = _basic_project(tmp_path)

    assert main(["check", str(root)]) == 0
    assert main(["check", str(root), "--strict"]) == 1


def test_invalid_path_returns_two(tmp_path: Path) -> None:
    assert main(["check", str(tmp_path / "missing")]) == 2


def test_non_positive_large_threshold_returns_two(tmp_path: Path) -> None:
    assert main(["check", str(tmp_path), "--large-mb", "0"]) == 2
