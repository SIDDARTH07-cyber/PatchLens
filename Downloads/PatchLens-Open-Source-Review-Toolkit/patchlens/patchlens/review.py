from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    severity: str
    rule: str
    line: int
    message: str
    snippet: str


RULES = (
    ("SEC001", "high", re.compile(r"\beval\s*\("), "Avoid eval(); it can execute untrusted input."),
    ("SEC002", "high", re.compile(r"\b(exec|os\.system)\s*\("), "Review dynamic command execution and validate all input."),
    ("BUG001", "medium", re.compile(r"except\s*:\s*$"), "Bare except can hide unexpected failures; catch specific exceptions."),
    ("DBG001", "low", re.compile(r"\bprint\s*\("), "Check whether debug output should be replaced with structured logging."),
    ("TODO001", "low", re.compile(r"\b(TODO|FIXME)\b", re.IGNORECASE), "Unresolved TODO/FIXME marker found in changed code."),
)


def review_diff(diff: str) -> list[Finding]:
    """Inspect added diff lines and return deterministic, explainable findings."""
    findings: list[Finding] = []
    new_line_number = 0
    for raw_line in diff.splitlines():
        if raw_line.startswith("+++") or raw_line.startswith("---"):
            continue
        if raw_line.startswith("@@"):
            match = re.search(r"\+(\d+)(?:,\d+)?", raw_line)
            if match:
                new_line_number = int(match.group(1)) - 1
            continue
        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            new_line_number += 1
            content = raw_line[1:]
            for rule, severity, pattern, message in RULES:
                if pattern.search(content):
                    findings.append(Finding(severity, rule, new_line_number, message, content.strip()[:180]))
        elif not raw_line.startswith("-") and not raw_line.startswith("\\"):
            new_line_number += 1
    return findings


def git_diff(base: str, head: str, repo: Path = Path(".")) -> str:
    """Return a unified diff between two revisions; fail clearly on Git errors."""
    result = subprocess.run(
        ["git", "-C", str(repo), "diff", "--unified=0", f"{base}...{head}"],
        check=False, capture_output=True, text=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Git diff failed")
    return result.stdout


def render_markdown(findings: Iterable[Finding]) -> str:
    items = list(findings)
    if not items:
        return "# PatchLens review\n\nNo configured rule violations found. This is not proof that the change is correct.\n"
    lines = ["# PatchLens review", "", f"Found **{len(items)}** potential issue(s).", ""]
    for item in items:
        lines.extend([
            f"## [{item.severity.upper()}] {item.rule} — line {item.line}",
            item.message,
            f"`{item.snippet.replace('`', '\u0060\u0060')}`",
            "",
        ])
    lines.append("_Automated findings are suggestions; a human reviewer must verify context._")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run explainable checks against a Git diff.")
    parser.add_argument("--base", default="main", help="Base Git revision (default: main)")
    parser.add_argument("--head", default="HEAD", help="Head Git revision (default: HEAD)")
    parser.add_argument("--repo", type=Path, default=Path("."), help="Git repository path")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path, help="Write report to this path instead of stdout")
    args = parser.parse_args(argv)
    try:
        findings = review_diff(git_diff(args.base, args.head, args.repo))
    except (RuntimeError, OSError) as exc:
        print(f"patchlens: {exc}", file=sys.stderr)
        return 2
    content = (json.dumps([asdict(item) for item in findings], indent=2) + "\n"
               if args.format == "json" else render_markdown(findings))
    if args.output:
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")
    return 1 if any(item.severity == "high" for item in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
