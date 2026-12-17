.PHONY: help setup doctor lint format format-check typecheck test test-pytest modularity security-baseline supply-chain audit-sync

PNPM := corepack pnpm@11.15.0
PRODUCT_PYTHON := contexts apps infra platform tests workers
UV_RUN := uv run --no-sync --python 3.12.10 --no-python-downloads --no-managed-python

help:
	@echo "Available targets:"
	@echo "  setup         Install exactly from the Python and pnpm lockfiles."
	@echo "  doctor        Verify runtimes, manifests, locks, configs, and fixtures."
	@echo "  lint          Run Ruff and ESLint against explicit targets."
	@echo "  format        Format explicit Python and TypeScript targets."
	@echo "  format-check  Check formatting without modifying files."
	@echo "  typecheck     Run mypy strict and TypeScript noEmit."
	@echo "  test          Run the architecture, roadmap cutover, security and audit unittest suites and the architecture docs doctor."
	@echo "  test-pytest   Run unit, API contract and database integration tests."
	@echo "  audit-sync    Regenerate derived 10-audit records from file plans, issues and test plans."
	@echo "  modularity    Run the canonical full modularity scan."
	@echo "  security-baseline  Scan the tracked working tree for secrets offline."
	@echo "  supply-chain  Generate the SBOM and validate pinning and licences offline."

setup:
	corepack pnpm@11.15.0 --config.verify-deps-before-run=false run setup

doctor:
	$(PNPM) run doctor

lint:
	$(PNPM) run lint
	$(UV_RUN) ruff check $(PRODUCT_PYTHON)

format:
	$(PNPM) run format
	$(UV_RUN) ruff format $(PRODUCT_PYTHON)

format-check:
	$(PNPM) run format-check
	$(UV_RUN) ruff format --check $(PRODUCT_PYTHON)

typecheck:
	$(PNPM) run typecheck
	$(UV_RUN) mypy --strict $(PRODUCT_PYTHON)

test:
	$(UV_RUN) python -m unittest discover -s tools/architecture/tests -p 'test_*.py'
	$(UV_RUN) python -m unittest discover -s tools/roadmap_cutover -p 'test_*.py'
	$(UV_RUN) python -m unittest discover -s platform/security/tests -p 'test_*.py'
	$(UV_RUN) python -m unittest discover -s platform/contracts-kernel/tests -p 'test_*.py'
	$(UV_RUN) python -m unittest discover -s 10-audit/tests -p 'test_*.py'
	$(UV_RUN) python -m unittest discover -s tests/bootstrap -p 'test_*.py'
	$(UV_RUN) python 10-audit/validate_architecture_docs.py --check

test-pytest:
	# GDAL nativo/PostGIS ainda fora do CI (diferido): testes geo antigos ignorados.
	$(UV_RUN) python -m pytest -m "unit or contract_api or integration_database or ai_conformance or geo" --ignore=tests/geo/test_geo_2705_harness_de_captura_exportacao.py --ignore=platform/test-harness/tests/geo/test_geo_0202_configurar_postgresql_postgis.py $(PYTEST_ARGS)

audit-sync:
	$(UV_RUN) python 10-audit/validate_traceability.py --update
	$(UV_RUN) python 10-audit/validate_architecture_docs.py --sync
	$(UV_RUN) python 10-audit/validate_phase_f.py

security-baseline:
	$(UV_RUN) --offline python platform/security/check_secrets.py

supply-chain:
	sh platform/security/generate_sbom.sh

modularity:
	$(PNPM) run modularity
