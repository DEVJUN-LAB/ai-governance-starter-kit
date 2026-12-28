"""Zero-dependency CLI (`ai-gov`) for registry validation and checklist scoring.

Exit codes:
    validate-registry: 0 when the registry has no policy violations,
        1 on violations or on file/JSON errors.
    score-checklist: 0 when every required item is done, 1 when a required
        item is unmet (including ``partial``) or on file/JSON errors.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from ai_governance_kit.checklist import score_checklist_file
from ai_governance_kit.registry import validate_registry_file


def _run_validate_registry(args: argparse.Namespace) -> int:
    try:
        report = validate_registry_file(Path(args.path))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error validating registry: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        payload = {
            "passed": report.passed,
            "server_count": report.server_count,
            "findings": [
                {
                    "code": f.code,
                    "server": f.server,
                    "tool": f.tool,
                    "message": f.message,
                }
                for f in report.findings
            ],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if report.passed else "FAIL"
        print(f"[{status}] servers={report.server_count} findings={len(report.findings)}")
        for f in report.findings:
            scope = f.server if f.tool is None else f"{f.server}/{f.tool}"
            print(f"  - [{f.code}] {scope}: {f.message}")
    return 0 if report.passed else 1


def _run_score_checklist(args: argparse.Namespace) -> int:
    try:
        report = score_checklist_file(Path(args.path))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Error scoring checklist: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        payload = {
            "passed": report.passed,
            "overall_percent": report.overall_percent,
            "areas": [
                {
                    "id": a.area_id,
                    "title": a.title,
                    "applicable_count": a.applicable_count,
                    "percent": a.percent,
                }
                for a in report.areas
            ],
            "missing_required": [
                {
                    "area_id": m.area_id,
                    "item_id": m.item_id,
                    "title": m.title,
                    "status": m.status,
                }
                for m in report.missing_required
            ],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if report.passed else "FAIL"
        print(f"[{status}] overall={report.overall_percent:.1f}%")
        for a in report.areas:
            print(f"  - {a.area_id} ({a.title}): {a.percent:.1f}% of {a.applicable_count} items")
        if report.missing_required:
            print("  Unmet required items:")
            for m in report.missing_required:
                print(f"    - [{m.area_id}] {m.item_id}: {m.title} (status={m.status})")
    return 0 if report.passed else 1


def build_parser() -> argparse.ArgumentParser:
    """Build argument parser for the `ai-gov` CLI."""
    parser = argparse.ArgumentParser(
        prog="ai-gov",
        description=(
            "Validate an MCP server approval registry and score an AI governance checklist."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    registry_cmd = sub.add_parser(
        "validate-registry",
        help="Validate an MCP server approval registry JSON file (exit 1 on violations).",
    )
    registry_cmd.add_argument("path", help="Path to registry JSON file")
    registry_cmd.add_argument(
        "--format", choices=("text", "json"), default="text", help="Output format"
    )

    checklist_cmd = sub.add_parser(
        "score-checklist",
        help="Score a governance checklist JSON file (exit 1 if a required item is unmet).",
    )
    checklist_cmd.add_argument("path", help="Path to checklist JSON file")
    checklist_cmd.add_argument(
        "--format", choices=("text", "json"), default="text", help="Output format"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint returning process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "validate-registry":
        return _run_validate_registry(args)
    if args.command == "score-checklist":
        return _run_score_checklist(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
