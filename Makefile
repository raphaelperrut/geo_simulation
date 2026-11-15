.PHONY: help setup doctor lint format format-check typecheck test modularity

PNPM := corepack pnpm@11.15.0
UV_RUN := uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python

help:
	@echo "Available targets:"
	@echo "  setup         Install exactly from the Python and pnpm lockfiles."
	@echo "  doctor        Verify runtimes, manifests, locks, configs, and fixtures."
	@echo "  lint          Run Ruff and ESLint against explicit targets."
	@echo "  format        Format explicit Python and TypeScript targets."
	@echo "  format-check  Check formatting without modifying files."
	@echo "  typecheck     Run mypy strict and TypeScript noEmit."
	@echo "  test          Run the CI unittest suites (architecture and roadmap cutover)."
	@echo "  modularity    Run the canonical full modularity scan."

setup:
	corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup

doctor:
	$(PNPM) run doctor

lint:
	$(PNPM) run lint

format:
	$(PNPM) run format

format-check:
	$(PNPM) run format-check

typecheck:
	$(PNPM) run typecheck

test:
	$(UV_RUN) python -m unittest discover -s tools/architecture/tests -p 'test_*.py'
	$(UV_RUN) python -m unittest discover -s tools/roadmap_cutover -p 'test_*.py'

modularity:
	$(PNPM) run modularity
