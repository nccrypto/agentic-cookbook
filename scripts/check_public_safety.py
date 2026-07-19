#!/usr/bin/env python3
"""Lightweight public-safety scanner for committed cookbook files.

This is intentionally conservative and local-only. It catches common accidental
leaks such as absolute local paths, private-key blocks, dotenv files, and likely
credential assignments. It is not a substitute for human review.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "outputs", "dist", "build"}
BANNED_FILENAMES = {".env", ".env.local", ".npmrc", ".pypirc", "id_rsa", "id_ed25519"}
ABSOLUTE_PATH_PATTERN = "/" + "Users" + r"/[^\s'\"]+|/" + "home" + r"/[^\s'\"]+"
PATTERNS = [
    ("absolute-user-path", re.compile(ABSOLUTE_PATH_PATTERN)),
    ("private-key-block", re.compile(r"BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY")),
    ("likely-secret-assignment", re.compile(r"(?i)\b(?:api[_-]?key|secret|token|cookie|password)\b\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{16,}")),
]
ALLOWLIST_SNIPPETS = [
    "requires_api_key",
    "requires_api_key\": false",
    "tokens, account data",
    "private-key blocks",
]


def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def is_allowed(line: str) -> bool:
    return any(snippet in line for snippet in ALLOWLIST_SNIPPETS)


def main() -> int:
    findings: list[str] = []
    for path in sorted(ROOT.rglob("*")):
        if should_skip(path.relative_to(ROOT)) or not path.is_file():
            continue
        if path.name in BANNED_FILENAMES:
            findings.append(f"{path.relative_to(ROOT)}: banned filename")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.splitlines(), 1):
            if is_allowed(line):
                continue
            for name, pattern in PATTERNS:
                if pattern.search(line):
                    findings.append(f"{path.relative_to(ROOT)}:{line_no}: {name}")
    if findings:
        print("Public-safety scan failed:", file=sys.stderr)
        print("\n".join(findings), file=sys.stderr)
        return 1
    print("public-safety scan ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
