#!/usr/bin/env bash
set -e
# Go to this script's directory
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "❌ Python3 not found. Install from https://www.python.org/downloads/"
  exit 1
fi

# Create venv if missing
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

# Activate venv
source .venv/bin/activate

# Install deps
python -m pip install --upgrade pip
pip install -r requirements.txt

# Run app
streamlit run app.py
