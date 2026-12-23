# PatchLens

PatchLens is a small, explainable pull-request diff reviewer. It inspects **added lines** in a Git diff, reports potential risk patterns with stable rule IDs and line numbers, and exports Markdown or JSON. It is designed as a portfolio project demonstrating code review thinking, test design, CLI engineering, and containerized execution.

> Scope: this is a heuristic helper, not an AI reviewer, security scanner, or substitute for human review. A finding needs context; no finding does not prove code is correct.

## Checks

| Rule | Severity | What it flags |
|---|---|---|
| SEC001 | High | `eval(...)` |
| SEC002 | High | `exec(...)` and `os.system(...)` |
| BUG001 | Medium | Bare `except:` |
| DBG001 | Low | `print(...)` in changed lines |
| TODO001 | Low | TODO/FIXME markers |

## Run locally

Requires Python 3.10+ and Git.

```bash
python -m unittest discover -s tests -v
pip install -e .
patchlens --base main --head HEAD
patchlens --base main --head HEAD --format json --output review.json
```

If your default branch is `master`, replace `main` with `master`. The compared revisions must exist locally.

## Run with Docker

Build the image:

```bash
docker build -t patchlens .
```

Run against the current directory (mount your repository into `/repo`):

```bash
docker run --rm -v "${PWD}:/repo" -w /repo patchlens --base main --head HEAD
```

PowerShell users can use `${PWD}` as shown in current PowerShell versions.

## Exit codes

- `0`: no high-severity finding (low/medium findings may still exist)
- `1`: at least one high-severity finding
- `2`: Git or file execution error

## Design decisions

- Only added lines are inspected to reduce noise from unchanged legacy code.
- Rules have stable IDs so CI systems can process reports consistently.
- Findings include severity, line number, message, and a short snippet.
- JSON output supports future integrations; Markdown is convenient for human review.
- Tests cover line tracking, removed-line exclusion, multiple rules, and report limitations.

## Roadmap

1. Add configurable rules and severity thresholds.
2. Add language-aware parsing to reduce regex false positives.
3. Add SARIF output for code-scanning platforms.
4. Add fixtures from deliberately vulnerable and clean sample diffs.
5. Add integration tests against temporary Git repositories.

## Responsible use

Do not treat heuristic matches as confirmed vulnerabilities. Review the surrounding code, tests, threat model, and project conventions before making a decision.

## License

MIT. See `LICENSE`.
