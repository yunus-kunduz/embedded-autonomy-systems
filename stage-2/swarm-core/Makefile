PYTHON ?= python3
RUFF ?= ruff
MYPY ?= mypy

.PHONY: check scenarios test lint typecheck

check: scenarios test

scenarios:
	PYTHONPATH=src $(PYTHON) -m swarm_core

test:
	$(PYTHON) -m pytest tests -q

lint:
	$(RUFF) check src tests
	$(RUFF) format --check src tests

typecheck:
	$(MYPY) --strict src
