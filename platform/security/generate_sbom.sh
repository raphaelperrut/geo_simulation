#!/bin/sh
# Offline SBOM generation and policy validation. Exit != 0 on missing tool, failure or violation.
set -eu
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT"
command -v uv >/dev/null 2>&1 || { echo "ERROR tool missing: uv" >&2; exit 127; }
[ -f platform/security/supply_chain.py ] || { echo "ERROR tool missing: platform/security/supply_chain.py" >&2; exit 127; }
exec uv run --offline --no-sync --python 3.12.10 --no-python-downloads --no-managed-python \
  python platform/security/supply_chain.py --root "$ROOT" "$@"
