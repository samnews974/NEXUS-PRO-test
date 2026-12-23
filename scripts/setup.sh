#!/usr/bin/env bash
# Set up the desk locally. Paper / research only.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
python3 data/make_demo_data.py
echo "Ready. Try: python3 backtests/run.py data/demo_ETHUSDT_1h_random.csv 1 2026-11-01"
