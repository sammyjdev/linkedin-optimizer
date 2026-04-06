PYTHON   := .venv/Scripts/python
PIP      := .venv/Scripts/pip
PYTEST   := .venv/Scripts/pytest
FILE     ?= output/questionnaire.md

.PHONY: setup install init analyze serve test test-e2e test-all clean

## First-time setup: create .env and install dependencies
setup:
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example — edit it and add your OPENROUTER_API_KEY.")
	@test -d .venv || python -m venv .venv
	$(PIP) install -r requirements.txt
	@echo ""
	@echo "Setup complete. Run: make init"

## Install/update Python dependencies
install:
	$(PIP) install -r requirements.txt

## Generate the questionnaire template in output/
init:
	$(PYTHON) main.py init

## Run the analysis pipeline (default: output/questionnaire.md)
## Override with: make analyze FILE=output/re-analysis_input.json
analyze:
	$(PYTHON) main.py analyze $(FILE)

## Start the React dashboard at http://localhost:3000
serve:
	$(PYTHON) main.py serve

## Run unit tests (Playwright excluded)
test:
	$(PYTEST) tests/ -v

## Run Playwright E2E browser tests
test-e2e:
	$(PYTEST) tests/test_dashboard_playwright.py -m playwright -v

## Run all tests: unit + Playwright
test-all:
	$(PYTEST) tests/ -v
	$(PYTEST) tests/test_dashboard_playwright.py -m playwright -v

## Remove generated files and caches
clean:
	rm -rf output/ .pytest_cache
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleaned."
