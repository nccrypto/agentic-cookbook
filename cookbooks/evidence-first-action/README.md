# Evidence-first action

A print service accepts a request for revision 3 of a job. Can the agent tell
the customer it is scheduled? This offline example compares the request with
a separate status record from a fictional scheduler.

## Try it

Run from the repository root.

```sh
python3 scripts/run_recipe.py evidence-first-action
python3 scripts/check_expected_outputs.py
```

Open `outputs/evidence-first-action/actual.json`. Of the 15 cases, two support
`verified_scheduled` and 13 return `hold` with a reason. The runner's `ok`
means the example wrote its output. Check each job's decision separately.

| Case | What the agent can report |
| --- | --- |
| `clean` | The scheduler lists the requested job, revision and upcoming print time. |
| `accepted_only` | The service acknowledged the request. Scheduling remains unconfirmed. |
| `exact_boundary` | The observation is exactly 15 minutes old and still qualifies. |
| `echoed_impossible_date` | Both records say February 30. Even an exact match needs a valid date. |
| `due_at_cutoff` | The print time has arrived. Check execution separately before claiming completion. |

## Decision rule

For this example, the service must accept the request. The job ID, revision
and scheduled time must be nonblank strings and match exactly. The scheduler
must report `scheduled`. All times use UTC whole seconds in
`YYYY-MM-DDTHH:MM:SSZ` format.

The observation must fall between the request and the reporting cutoff,
inclusive. It can be at most 15 minutes old. The print time must still be in
the future at that cutoff. These are choices for the example. A hold calls
for better evidence and never triggers a retry.

Compare [the inputs](inputs/cases.json) with [the expected decisions](expected/output.example.json).
The fixture supplies a fixed clock and synthetic records. The example makes
no external calls. A real application would need an authoritative readback
and separate evidence of printing or delivery.
