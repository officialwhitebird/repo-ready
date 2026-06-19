from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .scanner import ScanReport, Severity, scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-ready",
        description="Read-only GitHub publication preflight checks",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    check = subparsers.add_parser("check", help="scan a project directory")
    check.add_argument("path", nargs="?", default=".", help="project directory")
    check.add_argument(
        "--large-mb",
        type=float,
        default=10.0,
        metavar="MB",
        help="warn for files larger than this size (default: 10)",
    )
    check.add_argument("--json", action="store_true", help="emit JSON")
    check.add_argument(
        "--strict",
        action="store_true",
        help="return exit code 1 when warnings are present",
    )
    return parser


def _render_text(report: ScanReport) -> str:
    lines = []
    for finding in report.findings:
        lines.append(
            f"{finding.severity.name:<7} {finding.code:<24} "
            f"{finding.path}  {finding.message}"
        )
    counts = report.counts
    lines.append("")
    lines.append(
        f"Summary: {counts['error']} error, "
        f"{counts['warning']} warning, {counts['info']} info"
    )
    return "\n".join(lines)


def _exit_code(report: ScanReport, strict: bool) -> int:
    counts = report.counts
    if counts["error"] or (strict and counts["warning"]):
        return 1
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "check":
        parser.error("unknown command")

    try:
        report = scan_repository(Path(args.path), large_mb=args.large_mb)
    except (NotADirectoryError, PermissionError, ValueError) as exc:
        print(f"repo-ready: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(_render_text(report))
    return _exit_code(report, args.strict)


if __name__ == "__main__":
    raise SystemExit(main())

