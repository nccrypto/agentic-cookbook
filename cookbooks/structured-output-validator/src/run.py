#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ALLOWED_STATUS = {"succeeded", "failed", "partial"}


def validate(record: dict) -> list[str]:
    errors: list[str] = []
    for key in ["id", "status", "summary", "confidence", "sources"]:
        if key not in record:
            errors.append(f"missing required field: {key}")
    status = record.get("status")
    if not isinstance(status, str) or status not in ALLOWED_STATUS:
        errors.append("status must be one of failed, partial, succeeded")
    confidence = record.get("confidence")
    if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
        errors.append("confidence must be a number between 0 and 1")
    sources = record.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty list")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    records = json.loads((ROOT / "cookbooks/structured-output-validator/inputs/results.json").read_text())
    validations = []
    for record in records:
        errors = validate(record)
        validations.append({"id": record.get("id", "<missing>"), "valid": not errors, "errors": errors})
    output = {"recipe": "structured-output-validator", "records_checked": len(records), "valid_records": sum(1 for item in validations if item["valid"]), "validations": validations}
    Path(args.output).write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    return 0
if __name__ == "__main__": raise SystemExit(main())
