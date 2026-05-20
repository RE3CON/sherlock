#!/usr/bin/env python3
"""Robust, idempotent license-header rewriter for repository source files.

Safe defaults:
  * dry-run unless --apply is supplied
  * preserves shebangs, Python encoding cookies, and UTF-8 BOMs
  * skips binary, generated, vendored, cache, lock, and artifact files
  * updates existing SPDX/copyright header blocks instead of duplicating them
  * supports line-comment and block-comment syntaxes
  * writes backups when --backup is supplied

Typical use:
  python tools/fix_license_headers.py --check .
  python tools/fix_license_headers.py --apply .
"""

from __future__ import annotations

import argparse
import dataclasses
import fnmatch
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Iterable

YEAR_RANGE = "2019-2026"
COPYRIGHT_HOLDER = "Sherlock Project"
SPDX_ID = "MIT"
PROJECT_LINE = "This file is part of RE3CON/sherlock."

BINARY_CHUNK_SIZE = 4096
HEADER_SCAN_LIMIT = 4096

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".idea", ".vscode", ".mypy_cache", ".nox", ".pytest_cache",
    ".ruff_cache", ".tox", ".venv", "venv", "env", "node_modules", "vendor", "vendors",
    "third_party", "third-party", "site-packages", "dist", "build", "coverage", "htmlcov",
    "__pycache__", ".cache", ".parcel-cache", ".next", ".turbo",
}

SKIP_NAMES = {
    "LICENSE", "LICENSE.txt", "LICENSE.md", "COPYING", "NOTICE", "CHANGELOG", "CHANGELOG.md",
    "poetry.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Pipfile.lock",
}

SKIP_GLOBS = (
    "*.min.js", "*.min.css", "*.map", "*.lock", "*.sum", "*.pem", "*.crt", "*.key", "*.p12",
    "*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp", "*.ico", "*.svgz", "*.pdf", "*.zip", "*.gz",
    "*.bz2", "*.xz", "*.7z", "*.tar", "*.rar", "*.bin", "*.exe", "*.dll", "*.so", "*.dylib",
    "*.pyc", "*.pyo", "*.class", "*.jar", "*.whl", "*.egg", "*.db", "*.sqlite", "*.sqlite3",
)

LINE_COMMENT_EXTS = {
    ".py": "#", ".sh": "#", ".bash": "#", ".zsh": "#", ".fish": "#", ".ps1": "#",
    ".rb": "#", ".pl": "#", ".pm": "#", ".r": "#", ".yaml": "#", ".yml": "#",
    ".toml": "#", ".ini": "#", ".cfg": "#", ".conf": "#", ".properties": "#",
    ".tf": "#", ".tfvars": "#", ".dockerignore": "#", ".gitignore": "#",
}

BLOCK_COMMENT_EXTS = {
    ".js", ".jsx", ".ts", ".tsx", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".java",
    ".go", ".rs", ".cs", ".css", ".scss", ".less", ".php", ".kt", ".kts", ".swift",
}

MARKDOWN_EXTS = {".md", ".mdx", ".rst"}
XML_EXTS = {".xml", ".html", ".htm", ".xhtml", ".svg"}

SPECIAL_NAMES = {
    "Dockerfile": "#",
    "Containerfile": "#",
    "Makefile": "#",
    "Rakefile": "#",
}

HEADER_RE = re.compile(
    r"(?is)\A(?P<prefix>(?:\ufeff)?(?:#![^\n]*\n)?(?:#.*coding[:=]\s*[-\w.]+.*\n)?)"
    r"(?P<header>\s*(?:(?:/\*.*?\*/)|(?:<!--.*?-->)|(?:(?:#|//)\s?.*\n){1,30}))?"
)

MARKER_RE = re.compile(r"(?i)(SPDX-License-Identifier|Copyright \(c\)|MIT License|Apache License|GPL|BSD)")
CODING_RE = re.compile(r"^#.*coding[:=]\s*[-\w.]+")


@dataclasses.dataclass(frozen=True)
class Style:
    kind: str
    token: str | None = None


def is_binary(path: Path) -> bool:
    try:
        chunk = path.read_bytes()[:BINARY_CHUNK_SIZE]
    except OSError:
        return True
    return b"\0" in chunk


def should_skip(path: Path, root: Path, include_hidden: bool) -> bool:
    rel = path.relative_to(root)
    parts = set(rel.parts[:-1])
    if parts & SKIP_DIRS:
        return True
    if not include_hidden and any(part.startswith(".") and part not in {".github"} for part in rel.parts[:-1]):
        return True
    if path.name in SKIP_NAMES:
        return True
    return any(fnmatch.fnmatch(path.name, pattern) for pattern in SKIP_GLOBS)


def detect_style(path: Path) -> Style | None:
    if path.name in SPECIAL_NAMES:
        return Style("line", SPECIAL_NAMES[path.name])
    suffix = path.suffix.lower()
    if suffix in LINE_COMMENT_EXTS:
        return Style("line", LINE_COMMENT_EXTS[suffix])
    if suffix in BLOCK_COMMENT_EXTS:
        return Style("block")
    if suffix in MARKDOWN_EXTS:
        return Style("markdown")
    if suffix in XML_EXTS:
        return Style("xml")
    return None


def header_lines() -> list[str]:
    return [
        "MIT License",
        f"Copyright (c) {YEAR_RANGE} {COPYRIGHT_HOLDER}",
        f"SPDX-License-Identifier: {SPDX_ID}",
        PROJECT_LINE,
    ]


def render_header(style: Style) -> str:
    lines = header_lines()
    if style.kind == "line":
        token = style.token or "#"
        return "\n".join(f"{token} {line}" if line else token for line in lines) + "\n\n"
    if style.kind == "block":
        body = "\n".join(f" * {line}" for line in lines)
        return f"/*\n{body}\n */\n\n"
    if style.kind in {"markdown", "xml"}:
        body = "\n".join(lines)
        return f"<!--\n{body}\n-->\n\n"
    raise ValueError(f"unsupported style: {style}")


def split_prefix(text: str) -> tuple[str, str]:
    prefix = ""
    rest = text
    if rest.startswith("\ufeff"):
        prefix += "\ufeff"
        rest = rest[1:]
    lines = rest.splitlines(keepends=True)
    idx = 0
    if lines and lines[0].startswith("#!"):
        idx = 1
    if idx < len(lines) and CODING_RE.match(lines[idx]):
        idx += 1
    prefix += "".join(lines[:idx])
    return prefix, "".join(lines[idx:])


def strip_existing_header(rest: str) -> str:
    scan = rest[:HEADER_SCAN_LIMIT]
    candidates = []
    patterns = [
        r"\A\s*/\*.*?\*/\s*\n*",
        r"\A\s*<!--.*?-->\s*\n*",
        r"\A(?:(?:#|//)\s?.*\n){1,40}\s*",
    ]
    for pattern in patterns:
        match = re.match(pattern, scan, flags=re.S)
        if match and MARKER_RE.search(match.group(0)):
            candidates.append(match.end())
    if not candidates:
        return rest
    return rest[max(candidates):].lstrip("\n")


def rewrite_text(text: str, style: Style) -> str:
    prefix, rest = split_prefix(text)
    rest = strip_existing_header(rest)
    return prefix + render_header(style) + rest


def iter_files(root: Path, include_hidden: bool) -> Iterable[Path]:
    for dirpath, dirnames, filenames in os.walk(root):
        current = Path(dirpath)
        dirnames[:] = [
            name for name in dirnames
            if name not in SKIP_DIRS and (include_hidden or not name.startswith(".") or name == ".github")
        ]
        for filename in filenames:
            path = current / filename
            if should_skip(path, root, include_hidden):
                continue
            if detect_style(path) is None:
                continue
            if is_binary(path):
                continue
            yield path


def process_file(path: Path, root: Path, apply: bool, backup: bool) -> bool:
    style = detect_style(path)
    if style is None:
        return False
    original = path.read_text(encoding="utf-8")
    rewritten = rewrite_text(original, style)
    if rewritten == original:
        return False
    if apply:
        if backup:
            backup_path = path.with_suffix(path.suffix + ".bak")
            shutil.copy2(path, backup_path)
        path.write_text(rewritten, encoding="utf-8", newline="")
    print(f"{'updated' if apply else 'would update'}: {path.relative_to(root)}")
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rewrite license headers across supported source files.")
    parser.add_argument("root", nargs="?", default=".", type=Path)
    parser.add_argument("--apply", action="store_true", help="Write changes. Default is dry-run.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if any file would change.")
    parser.add_argument("--backup", action="store_true", help="Create .bak files before writing.")
    parser.add_argument("--include-hidden", action="store_true", help="Include hidden directories except hard skips.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    if not root.exists():
        print(f"root does not exist: {root}", file=sys.stderr)
        return 2
    changed = 0
    for path in iter_files(root, include_hidden=args.include_hidden):
        try:
            changed += int(process_file(path, root, apply=args.apply, backup=args.backup))
        except UnicodeDecodeError:
            print(f"skipped non-utf8: {path.relative_to(root)}", file=sys.stderr)
        except OSError as exc:
            print(f"error: {path.relative_to(root)}: {exc}", file=sys.stderr)
            return 3
    mode = "updated" if args.apply else "would update"
    print(f"{mode} {changed} file(s)")
    if args.check and changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
