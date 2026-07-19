# Design

## Purpose

Agentic Cookbook is a public portfolio lab for executable, small-scale experiments
in agents, evaluation, protocols, provenance, developer automation, and
agent-native commerce.

## Principles

1. **Executable over aspirational.** A recipe should run with one command.
2. **Fixture-first.** Default paths use synthetic or public checked-in inputs.
3. **Expected output is part of the recipe.** CI compares actual output with a
   committed example.
4. **No credentials by default.** Network and live-provider modes are optional,
   explicit, and absent from smoke tests.
5. **Public-safe artifacts.** Do not commit private account data, wallet material,
   local runtime state, internal communications, or unpublished research.
6. **Portfolio readability.** Each recipe explains what it demonstrates, why it is
   interesting, and what it deliberately does not do.

## Standard layout

```text
cookbooks/<slug>/
  README.md
  recipe.json
  inputs/
  expected/output.example.json
  src/run.py
  tests/
```

## Shared commands

- `python3 scripts/run_recipe.py <slug>` writes `outputs/<slug>/actual.json`.
- `python3 scripts/check_expected_outputs.py` runs every recipe and compares the
  actual output to the expected output.
- `python3 scripts/check_public_safety.py` catches common accidental public-boundary
  issues before publication.
- `make smoke` is the CI entry point.
