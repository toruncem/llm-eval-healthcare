#!/usr/bin/env bash
set -euo pipefail

MODE=${1:-lite}  # lite or bert

# Find python3.11
if command -v python3.11 >/dev/null 2>&1; then
  PY_BIN=python3.11
else
  echo "python3.11 not found."
  echo "macOS:  brew install python@3.11"
  echo "Ubuntu: sudo apt-get update && sudo apt-get install -y python3.11 python3.11-venv"
  exit 1
fi

# Create venv with 3.11
$PY_BIN -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

if [ "$MODE" = "bert" ]; then
  if [ ! -f requirements-bert.txt ]; then
    echo "requirements-bert.txt not found."
    exit 1
  fi
  pip install -r requirements-bert.txt
fi

echo "Python version: $(python -V)"
echo "Installed packages:"
pip freeze | sed -n '1,20p'
echo "Done. Activate your venv with: source .venv/bin/activate"
