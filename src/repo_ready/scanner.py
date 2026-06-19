from __future__ import annotations

import re
import subprocess
from dataclasses import asdict, dataclass
from enum import IntEnum
from pathlib import Path
from typing import Iterable


class Severity(IntEnum):
    INFO = 1
    WARNING = 2
    ERROR = 3


@dataclass(frozen=True)
class Finding:
    severity: Severity
    code: str
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        data = asdict(self)
        data["severity"] = self.severity.name
        return data


@dataclass(frozen=True)
class ScanReport:
    root: str
    findings: tuple[Finding, ...]

    @property
    def counts(self) -> dict[str, int]:
        return {
            severity.name.lower(): sum(
                finding.severity == severity for finding in self.findings
            )
            for severity in Severity
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "root": self.root,
            "summary": self.counts,
            "findings": [finding.to_dict() for finding in self.findings],
        }


IGNORED_DIRECTORIES = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    "dist",
    "build",
}

SENSITIVE_FILENAMES = {
    ".env",
    "credentials.json",
    "service-account.json",
    "id_rsa",
    "id_ed25519",
}

SENSITIVE_SUFFIXES = {".pem", ".pfx", ".p12", ".key"}

CONTENT_PATTERNS = (
    ("secret.aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("secret.github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("secret.google_api_key", re.compile(r"AIza[A-Za-z0-9_-]{30,}")),
    (
        "secret.private_key",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ),
    (
        "secret.assignment",
        re.compile(
            r"(?i)(?:api[_-]?key|secret|password|auth[_-]?token)\s*[=:]\s*"
            r"['\"][A-Za-z0-9_./+\-=]{12,}['\"]"
        ),
    ),
)


def _relative(path: Path, root: Path) -> str:
    value = path.relative_to(root).as_posix()
    return value or "."


def _iter_files(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*")):
        if any(part in IGNORED_DIRECTORIES for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            yield path


def _read_text(path: Path, limit: int = 1_000_000) -> str | None:
    try:
        data = path.read_bytes()[: limit + 1]
    except OSError:
        return None
    if len(data) > limit or b"\x00" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=10,
    )


def _check_repository_basics(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not any((root / name).is_file() for name in ("README.md", "README.rst", "README.txt")):
        findings.append(
            Finding(Severity.ERROR, "repo.readme_missing", ".", "README file is missing")
        )
    if not (root / ".gitignore").is_file():
        findings.append(
            Finding(Severity.WARNING, "repo.gitignore_missing", ".", ".gitignore is missing")
        )
    return findings


def _check_git(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    try:
        inside = _run_git(root, "rev-parse", "--is-inside-work-tree")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return [Finding(Severity.WARNING, "git.unavailable", ".", "Git is not available")]

    if inside.returncode != 0 or inside.stdout.strip() != "true":
        return [Finding(Severity.WARNING, "git.not_repository", ".", "Directory is not a Git repository")]

    branch = _run_git(root, "branch", "--show-current").stdout.strip()
    findings.append(
        Finding(Severity.INFO, "git.branch", ".", f"Current branch: {branch or '(detached)'}")
    )

    status = _run_git(root, "status", "--porcelain")
    if status.stdout.strip():
        findings.append(
            Finding(Severity.WARNING, "git.dirty", ".", "Working tree has uncommitted changes")
        )
    else:
        findings.append(Finding(Severity.INFO, "git.clean", ".", "Working tree is clean"))

    remotes = _run_git(root, "remote").stdout.split()
    if remotes:
        findings.append(
            Finding(Severity.INFO, "git.remote", ".", f"Configured remotes: {', '.join(sorted(remotes))}")
        )
    else:
        findings.append(
            Finding(Severity.WARNING, "git.remote_missing", ".", "No Git remote is configured")
        )
    return findings


def _check_gitignore(root: Path) -> list[Finding]:
    path = root / ".gitignore"
    if not path.is_file():
        return []
    text = _read_text(path)
    if text is None:
        return [Finding(Severity.WARNING, "gitignore.unreadable", ".gitignore", "Could not read .gitignore")]

    required = {
        "gitignore.env": ".env",
        "gitignore.venv": ".venv",
        "gitignore.pycache": "__pycache__",
    }
    findings: list[Finding] = []
    active_lines = {
        line.strip().rstrip("/")
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("#") and not line.lstrip().startswith("!")
    }
    for code, expected in required.items():
        if expected.rstrip("/") not in active_lines:
            findings.append(
                Finding(
                    Severity.WARNING,
                    code,
                    ".gitignore",
                    f"Consider ignoring {expected}",
                )
            )
    return findings


def _check_files(root: Path, large_bytes: int) -> list[Finding]:
    findings: list[Finding] = []
    for path in _iter_files(root):
        relative = _relative(path, root)
        lower_name = path.name.lower()

        if lower_name in SENSITIVE_FILENAMES or path.suffix.lower() in SENSITIVE_SUFFIXES:
            findings.append(
                Finding(
                    Severity.ERROR,
                    "secret.filename",
                    relative,
                    "Sensitive filename should not be published",
                )
            )

        try:
            size = path.stat().st_size
        except OSError:
            findings.append(
                Finding(Severity.WARNING, "file.unreadable", relative, "Could not inspect file")
            )
            continue

        if size > large_bytes:
            findings.append(
                Finding(
                    Severity.WARNING,
                    "file.large",
                    relative,
                    f"File is {size / (1024 * 1024):.1f} MiB",
                )
            )

        text = _read_text(path)
        if text is None:
            continue
        for code, pattern in CONTENT_PATTERNS:
            if pattern.search(text):
                findings.append(
                    Finding(
                        Severity.ERROR,
                        code,
                        relative,
                        "Possible credential detected; value was not printed",
                    )
                )
    return findings


def _check_tests(root: Path) -> list[Finding]:
    has_tests = (root / "tests").is_dir() or any(root.glob("test_*.py"))
    if has_tests:
        return [Finding(Severity.INFO, "tests.present", ".", "Test files are present")]
    return [Finding(Severity.WARNING, "tests.missing", ".", "No test suite was detected")]


def scan_repository(root: Path, large_mb: float = 10.0) -> ScanReport:
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    if large_mb <= 0:
        raise ValueError("large_mb must be greater than zero")

    findings = [
        *_check_repository_basics(root),
        *_check_git(root),
        *_check_gitignore(root),
        *_check_files(root, int(large_mb * 1024 * 1024)),
        *_check_tests(root),
    ]
    findings.sort(key=lambda item: (-int(item.severity), item.path, item.code))
    return ScanReport(str(root), tuple(findings))

