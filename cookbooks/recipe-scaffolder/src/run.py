#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]

def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--output", required=True); args = parser.parse_args()
    idea = json.loads((ROOT / "cookbooks/recipe-scaffolder/inputs/idea.json").read_text())
    slug = idea["slug"]
    files = [f"cookbooks/{slug}/README.md", f"cookbooks/{slug}/recipe.json", f"cookbooks/{slug}/inputs/example.json", f"cookbooks/{slug}/expected/output.example.json", f"cookbooks/{slug}/src/run.py"]
    output = {"recipe":"recipe-scaffolder","mode":"plan-only","new_recipe":{"slug":slug,"area":idea["area"],"idea":idea["idea"],"one_command":f"python3 scripts/run_recipe.py {slug}","default_network":False,"default_credentials":False,"files_to_create":files},"next_step":"Review the plan, then intentionally create the files in a separate change."}
    Path(args.output).write_text(json.dumps(output, indent=2, sort_keys=True)+"\n")
    return 0
if __name__ == "__main__": raise SystemExit(main())
