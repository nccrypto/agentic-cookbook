PYTHON ?= python3
RECIPE ?= structured-output-validator

.PHONY: run smoke test clean

run:
	$(PYTHON) scripts/run_recipe.py $(RECIPE)

smoke:
	$(PYTHON) scripts/check_expected_outputs.py
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) scripts/check_public_safety.py

test: smoke

clean:
	rm -rf outputs
