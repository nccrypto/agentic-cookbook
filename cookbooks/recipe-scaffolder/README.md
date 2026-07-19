# Recipe Scaffolder

Turn an experiment idea into a reproducible cookbook plan.

## Why it is interesting

The repo should grow through repeatable, testable recipes rather than one-off
scripts. This meta-recipe demonstrates the minimum metadata and files a new
cookbook should include.

## Run it

```bash
python3 scripts/run_recipe.py recipe-scaffolder
```

## Safety boundary

The default path only emits a scaffold plan as JSON. It does not create files,
call a model, use network access, or write outside the generated output path.
