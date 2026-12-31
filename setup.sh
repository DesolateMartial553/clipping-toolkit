#!/usr/bin/env bash
# Only needed if you don't use uv. Makes .venv/ with pip, then checks everything.
# After this, write `.venv/bin/python tools/...` wherever the docs say `uv run tools/...`.
set -euo pipefail
cd "$(dirname "$0")"
if command -v uv >/dev/null; then
  exec uv run tools/doctor.py
fi
py=python3
"$py" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null || {
  echo "This needs Python 3.11 or newer. The easiest way is uv, which brings its own:"
  echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
  exit 1
}
"$py" -m venv .venv || { echo "Can't make .venv. On Debian/Ubuntu: sudo apt install python3-venv"; exit 1; }
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install -q -r requirements.txt
exec .venv/bin/python tools/doctor.py
