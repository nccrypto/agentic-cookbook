#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]

def grade(repo: dict) -> list[str]:
    findings = []
    if repo["ci_status"] == "passing": findings.append("ci-passing")
    if repo["latest_release_days_ago"] <= 30: findings.append("recent-release")
    if repo["has_readme"] and repo["has_security_policy"]: findings.append("basic-docs-present")
    if not repo["has_contributing"]: findings.append("missing-contributing-guide")
    if repo["open_issues"] > 10: findings.append("moderate-issue-load")
    return findings

def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--output", required=True); args = parser.parse_args()
    repo = json.loads((ROOT / "cookbooks/repo-health-snapshot/inputs/repo.json").read_text())
    findings = grade(repo)
    output = {"recipe":"repo-health-snapshot","repository":repo["name"],"summary":{"license":repo["license"],"ci_status":repo["ci_status"],"open_work_items":repo["open_issues"]+repo["open_prs"],"stars":repo["stars"]},"signals":findings,"recommended_next_step":"Add a CONTRIBUTING.md guide before scaling community intake."}
    Path(args.output).write_text(json.dumps(output, indent=2, sort_keys=True)+"\n")
    return 0
if __name__ == "__main__": raise SystemExit(main())
