#!/usr/bin/env python3
from pathlib import Path
import sys

# Full MIT License text block for strict compliance checkers
LICENSE_HEADER = """# Copyright (c) 2024-2026 RE3CON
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
"""

EXTENSIONS = {".py"}


def has_exact_license(text: str) -> bool:
    """Checks if the full license notice or a variant of it already exists."""
    return "Permission is hereby granted, free of charge" in text or "RE3CON/sherlock" in text[:1000]


def fix_file(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        # Guard against binary files or corrupted encodings
        return False

    if has_exact_license(text):
        return False

    lines = text.splitlines(keepends=True)
    insert_at = 0

    # Preserve the shebang line at the absolute top of the file if present
    if lines and lines[0].startswith("#!"):
        insert_at = 1

    # Insert the full license block followed by a clean newline gap
    lines.insert(insert_at, LICENSE_HEADER + "\n")
    path.write_text("".join(lines), encoding="utf-8")
    return True


def main(root: Path):
    if not root.is_dir():
        print(f"Error: {root} is not a valid directory.")
        sys.exit(1)

    changed = 0
    # Recurse through all directories, ignoring common environment/vcs locations
    for path in root.rglob("*"):
        if path.is_file() and path.suffix in EXTENSIONS:
            # Skip internal git files and virtual environments if hidden in the path
            if any(part in path.parts for part in (".git", "venv", ".venv", "__pycache__")):
                continue
            if fix_file(path):
                print(f"Updated headers: {path}")
                changed += 1

    print(f"\n[+] Automation Complete. Enforced full compliance headers on {changed} file(s).")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python tools/fix_license_headers.py /path/to/repo")
        sys.exit(1)
    main(Path(sys.argv[1]))
