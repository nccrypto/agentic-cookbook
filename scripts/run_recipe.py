#!/usr/bin/env python3
"""Run a cookbook recipe and write its deterministic output."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_recipe(slug: str) -> dict:
    path = ROOT / "cookbooks" / slug / "recipe.json"
    if not path.exists():
        raise SystemExit(f"unknown recipe: {slug}")
    return json.loads(path.read_text(encoding="utf-8"))


def run(slug: str) -> Path:
    recipe = load_recipe(slug)
    script = ROOT / "cookbooks" / slug / "src" / "run.py"
    output = ROOT / "outputs" / slug / "actual.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(script), "--output", str(output)], cwd=ROOT, check=True)
    if not output.exists():
        raise SystemExit(f"recipe did not write expected output: {output}")
    print(json.dumps({"recipe": slug, "output": str(output.relative_to(ROOT)), "status": "ok"}, indent=2))
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("recipe")
    args = parser.parse_args()
    run(args.recipe)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
