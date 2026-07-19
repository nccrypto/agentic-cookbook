# Structured Output Validator

Validate a model-or-agent style JSON result against a small explicit contract and
return readable findings.

## Why it is interesting

Agent systems often fail at the boundary between free-form text and structured
machine contracts. This recipe demonstrates a tiny validation layer that reports
which records are valid, which are invalid, and why.

## Run it

```bash
python3 scripts/run_recipe.py structured-output-validator
```

## Safety boundary

Uses checked-in synthetic fixtures. No network, credentials, external writes, or
model calls are required.
