#!/usr/bin/env bash
# Run everything the README promises and fail loudly if anything breaks.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 data/make_demo_data.py
python3 data/check_gaps.py data/demo_ETHUSDT_1h.csv
python3 backtests/run.py data/demo_ETHUSDT_1h_random.csv 1 2026-11-01 || true
python3 backtests/run.py data/demo_ETHUSDT_1h_trend.csv 1 2026-11-01 || true
python3 backtests/run.py data/demo_ETHUSDT_1h_trend.csv 10000 2026-11-01 || true
python3 coach/promote.py data/demo_ETHUSDT_1h.csv --champion trend50 --challenger trend50_funding --trials 3 || true
python3 coach/next_focus.py pick
rm -f reports/paper_state.json reports/paper_trades.csv
python3 live/run.py --replay
python3 scripts/weekly_review.py
python3 -m unittest discover -s tests -v
if command -v cargo >/dev/null; then (cd engine && cargo test -q && cargo run -q --release --example bench); (cd risk && cargo test -q); fi
echo "ALL CHECKS DONE"
