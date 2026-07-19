#!/usr/bin/env python3
"""Run every cookbook and compare actual output with the checked-in expected output."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def canonical_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    failures: list[str] = []
    recipes = sorted(p.name for p in (ROOT / "cookbooks").iterdir() if (p / "recipe.json").exists())
    for slug in recipes:
        subprocess.run([sys.executable, "scripts/run_recipe.py", slug], cwd=ROOT, check=True)
        actual = canonical_json(ROOT / "outputs" / slug / "actual.json")
        expected = canonical_json(ROOT / "cookbooks" / slug / "expected" / "output.example.json")
        if actual != expected:
            failures.append(slug)
            print(f"FAIL {slug}: actual output differs from expected", file=sys.stderr)
        else:
            print(f"PASS {slug}")
    if failures:
        return 1
    print(json.dumps({"recipes_checked": recipes, "status": "ok"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
