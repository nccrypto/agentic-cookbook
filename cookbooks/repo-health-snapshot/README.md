# Repository Health Snapshot

Summarize open-source repository health from a public-style metadata fixture.

## Why it is interesting

Maintainers and agents both need compact project intelligence: license, release
activity, CI status, docs coverage, and issue load. This recipe demonstrates a
small deterministic snapshot without calling GitHub.

## Run it

```bash
python3 scripts/run_recipe.py repo-health-snapshot
```

## Safety boundary

Uses a synthetic public-repository fixture. No network, credentials, or GitHub
mutations are performed.
