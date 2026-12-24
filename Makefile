.PHONY: help setup lint format test check all

help:  ## Show this help
	@grep -E '^[a-z]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-8s %s\n", $$1, $$2}'

setup:  ## Install the dev tools (ruff) and the git hook
	python3 -m pip install -r requirements-dev.txt
	@command -v pre-commit >/dev/null && pre-commit install || echo "pre-commit not installed; skipping the git hook"

lint:  ## ruff check (lint) and format check
	ruff check .
	ruff format --check .

format:  ## Fix lint findings and format the code
	ruff check --fix .
	ruff format .

test:  ## Run the unit tests
	python3 -m unittest discover -s plugins/taskmonster/tests -v

check:  ## Manifests, skills, shared copies and install.sh
	plugins/taskmonster/scripts/check.sh

all: lint test check  ## Everything CI runs
