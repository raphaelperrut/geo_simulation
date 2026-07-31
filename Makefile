.PHONY: help setup doctor lint format format-check typecheck modularity

PNPM := corepack pnpm@11.15.0

help:
	@echo "Available targets:"
	@echo "  setup         Install exactly from the Python and pnpm lockfiles."
	@echo "  doctor        Verify runtimes, manifests, locks, configs, and fixtures."
	@echo "  lint          Run Ruff and ESLint against explicit targets."
	@echo "  format        Format explicit Python and TypeScript targets."
	@echo "  format-check  Check formatting without modifying files."
	@echo "  typecheck     Run mypy strict and TypeScript noEmit."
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

modularity:
	$(PNPM) run modularity
