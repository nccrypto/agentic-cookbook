#!/usr/bin/env python3
"""Check whether a fictional print job is still scheduled at the reporting cutoff."""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "cookbooks" / "evidence-first-action/inputs/cases.json"
FRESHNESS = timedelta(minutes=15)


def utc(value: object) -> datetime:
    """Accept only the fixture's UTC format, with whole seconds and a trailing Z."""
    if not isinstance(value, str) or len(value) != 20:
        raise ValueError("expected YYYY-MM-DDTHH:MM:SSZ")
    parsed = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    if parsed.isoformat() + "Z" != value:
        raise ValueError("noncanonical timestamp")
    return parsed


def decide(case: dict, as_of: str | None) -> tuple[str, str]:
    """Return the first reason that prevents a positive scheduling claim."""
    if case.get("acknowledgment") != "accepted":
        return "hold", "acknowledgment_not_accepted"
    request = case.get("request")
    readback = case.get("readback")
    if not isinstance(request, dict):
        return "hold", "missing_request"
    if not isinstance(readback, dict):
        return "hold", "missing_readback"
    for field in ("job_id", "revision", "scheduled_for"):
        value = request.get(field)
        if not isinstance(value, str) or not value.strip():
            return "hold", "invalid_field:" + field
        if readback.get(field) != value:
            return "hold", "request_mismatch:" + field
    if readback.get("state") != "scheduled":
        return "hold", "state_not_scheduled"

    try:
        requested = utc(request.get("requested_at"))
        observed = utc(readback.get("observed_at"))
        cutoff = utc(as_of)
        scheduled = utc(request["scheduled_for"])
    except ValueError:
        return "hold", "invalid_timestamp"
    if observed < requested:
        return "hold", "readback_predates_request"
    if observed > cutoff:
        return "hold", "future_readback"
    if cutoff - observed > FRESHNESS:
        return "hold", "stale_readback"
    if scheduled <= cutoff:
        return "hold", "schedule_due"
    return "verified_scheduled", "exact_fresh_readback"


def evaluate(fixture: dict) -> dict:
    decisions = []
    for case in fixture["cases"]:
        decision, reason = decide(case, fixture.get("as_of"))
        decisions.append({"case": case["case"], "decision": decision, "reason": reason})
    return {
        "recipe": "evidence-first-action",
        "scope": "synthetic scheduling evidence only",
        "cases": decisions,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    fixture = json.loads(INPUT.read_text(encoding="utf-8"))
    args.output.write_text(json.dumps(evaluate(fixture), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
