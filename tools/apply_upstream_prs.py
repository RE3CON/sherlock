#!/usr/bin/env python3
# Copyright (c) 2024-2026 RE3CON
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
#
# This file is part of RE3CON/sherlock.

"""Safely merge compatible upstream Sherlock pull requests into this fork.

The helper intentionally skips upstream PRs that modify .github/workflows because
GitHub's default Actions token cannot push workflow-file changes unless the app
has explicit workflow permission. Skipping them prevents a full run from failing
at the final push after many successful merges.
"""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
from pathlib import Path

UPSTREAM_REPO = "sherlock-project/sherlock"


def run(cmd: list[str], *, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=check, text=True, capture_output=capture)


def out(cmd: list[str]) -> str:
    return run(cmd, capture=True).stdout.strip()


def add_report_header(path: Path, title: str, body: str) -> None:
    path.write_text(f"# {title}\n\n{body}\n\n", encoding="utf-8")


def append(path: Path, line: str) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def pr_files(number: int) -> list[str]:
    raw = out(["gh", "pr", "view", str(number), "--repo", UPSTREAM_REPO, "--json", "files"])
    data = json.loads(raw)
    return [item["path"] for item in data.get("files", [])]


def list_prs(limit: int) -> list[dict[str, object]]:
    raw = out([
        "gh",
        "pr",
        "list",
        "--repo",
        UPSTREAM_REPO,
        "--state",
        "open",
        "--limit",
        str(limit),
        "--json",
        "number,title,isDraft",
    ])
    return [pr for pr in json.loads(raw) if not pr.get("isDraft")]


def safe_title(title: str) -> str:
    return title.replace("|", " ").replace("\n", " ").replace("\r", " ").strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--include-docs", action="store_true", default=True)
    args = parser.parse_args()

    base_sha = out(["git", "rev-parse", "HEAD"])
    report = Path("UPSTREAM_PR_MERGE_REPORT.md")
    skipped_workflows = Path("UPSTREAM_PR_WORKFLOW_SKIPS.md")

    add_report_header(
        report,
        "Upstream PR Merge Report",
        "Source: `sherlock-project/sherlock`\n\nTarget: `RE3CON/sherlock`\n\n"
        "A PR is applied only if it does not modify `.github/workflows`, merges cleanly, "
        "and passes local smoke checks.\n\n| PR | Title | Result |\n|---:|---|---|",
    )
    add_report_header(
        skipped_workflows,
        "Upstream PRs skipped because they modify workflow files",
        "These PRs require manual review because the default GitHub Actions token cannot "
        "push workflow-file changes without extra workflow permission.\n\n"
        "| PR | Title | Workflow files |\n|---:|---|---|",
    )

    merged = 0
    skipped = 0
    workflow_skipped = 0

    for pr in list_prs(args.limit):
        number = int(pr["number"])
        title = safe_title(str(pr["title"]))
        before = out(["git", "rev-parse", "HEAD"])
        print(f"Inspecting upstream PR #{number}: {title}")

        files = pr_files(number)
        workflow_files = [path for path in files if path.startswith(".github/workflows/")]
        if workflow_files:
            append(skipped_workflows, f"| #{number} | {title} | {', '.join(workflow_files)} |")
            append(report, f"| #{number} | {title} | skipped: workflow files require manual review |")
            workflow_skipped += 1
            skipped += 1
            continue

        fetched = run(["git", "fetch", "upstream", f"pull/{number}/head:upstream-pr-{number}"], check=False)
        if fetched.returncode != 0:
            append(report, f"| #{number} | {title} | skipped: fetch failed |")
            skipped += 1
            continue

        merged_result = run(["git", "merge", "--no-ff", "--no-edit", f"upstream-pr-{number}"], check=False)
        if merged_result.returncode != 0:
            run(["git", "merge", "--abort"], check=False)
            run(["git", "reset", "--hard", before])
            append(report, f"| #{number} | {title} | skipped: conflict or merge failure |")
            skipped += 1
            continue

        changed = out(["git", "diff", "--name-only", f"{before}..HEAD"])
        if any(line.startswith(".github/workflows/") for line in changed.splitlines()):
            run(["git", "reset", "--hard", before])
            append(report, f"| #{number} | {title} | skipped: workflow change detected after merge |")
            skipped += 1
            continue

        if run(["python", "-m", "compileall", "-q", "sherlock_project"], check=False).returncode != 0:
            run(["git", "reset", "--hard", before])
            append(report, f"| #{number} | {title} | skipped: Python compile failed |")
            skipped += 1
            continue

        if Path("package.json").exists() and run(["npm", "run", "check"], check=False).returncode != 0:
            run(["git", "reset", "--hard", before])
            append(report, f"| #{number} | {title} | skipped: webapp check failed |")
            skipped += 1
            continue

        append(report, f"| #{number} | {title} | merged |")
        merged += 1

    if workflow_skipped == 0:
        append(skipped_workflows, "| — | — | none |")

    append(report, "")
    append(report, "## Summary")
    append(report, "")
    append(report, f"- Merged: {merged}")
    append(report, f"- Skipped: {skipped}")
    append(report, f"- Skipped because of workflow-file permission limits: {workflow_skipped}")
    append(report, f"- Base SHA: {base_sha}")
    append(report, f"- Final SHA before report commit: {out(['git', 'rev-parse', 'HEAD'])}")

    run(["git", "add", str(report), str(skipped_workflows)])
    if run(["git", "diff", "--staged", "--quiet"], check=False).returncode != 0:
        run(["git", "commit", "-m", "docs: record upstream PR merge attempt"])

    if args.dry_run:
        print("Dry run requested; resetting to base and not pushing.")
        run(["git", "reset", "--hard", base_sha])
        return 0

    changed_since_base = out(["git", "diff", "--name-only", f"{base_sha}..HEAD"])
    blocked = [line for line in changed_since_base.splitlines() if line.startswith(".github/workflows/")]
    if blocked:
        print("Refusing final push because workflow files changed unexpectedly:")
        for item in blocked:
            print(f" - {item}")
        return 1

    if out(["git", "rev-parse", "HEAD"]) != base_sha:
        run(["git", "push", "origin", f"HEAD:{out(['git', 'branch', '--show-current'])}"])
    else:
        print("No mergeable upstream PRs were applied.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
