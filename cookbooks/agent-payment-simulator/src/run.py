#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]

def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--output", required=True); args = parser.parse_args()
    job = json.loads((ROOT / "cookbooks/agent-payment-simulator/inputs/job.json").read_text())
    events = [
        {"step":1,"state":"quote_requested","actor":job["buyer"]},
        {"step":2,"state":"quote_issued","actor":job["provider"],"amount":job["quote"]["amount"],"currency":job["quote"]["currency"]},
        {"step":3,"state":"quote_accepted","actor":job["buyer"]},
        {"step":4,"state":"work_delivered","actor":job["provider"],"artifact":job["delivery"]["artifact"]},
        {"step":5,"state":"receipt_accepted","actor":job["buyer"],"quality_score":job["delivery"]["quality_score"]},
    ]
    output = {"recipe":"agent-payment-simulator","external_effects":"none","final_state":"settled_simulated","happy_path":True,"events":events,"dispute_available":True,"safety_note":"Simulation only: no wallet, payment, signing, broadcast, or network operation occurred."}
    Path(args.output).write_text(json.dumps(output, indent=2, sort_keys=True)+"\n")
    return 0
if __name__ == "__main__": raise SystemExit(main())
