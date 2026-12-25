#!/usr/bin/env bash
# Run the automatic tests of rusty-pi. Extra arguments go to pytest. See qa.md.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../dev/rusti-pi"
if [ ! -f .venv/installed ] || ! cat requirements.txt requirements-dev.txt | cmp -s - .venv/installed; then
  python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' \
    || { echo "ERROR: needs Python 3.9 or later" >&2; exit 1; }
  python3 -m venv --clear .venv
  .venv/bin/python -m pip install -q --disable-pip-version-check -r requirements-dev.txt
  cat requirements.txt requirements-dev.txt > .venv/installed
fi
exec .venv/bin/python -m pytest -q -p no:cacheprovider tests "$@"
