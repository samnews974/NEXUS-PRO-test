"""live/run.py: the hourly loop. Plain code, NO AI calls. PAPER ACCOUNT ONLY.

    python live/run.py --once            # one hourly step
    python live/run.py --replay          # replay the demo data hour by hour (paper)

Cron (every hour, from the article):
    5 * * * * cd ~/trading-desk && uv run python live/run.py >> logs/live.log 2>&1

It runs the ACCEPTED champion rule, sizes it through the risk gate, applies the kill
switches, and writes the paper trade log the Coach reads. There is no exchange client
and no key handling in this file on purpose.
"""
import argparse, csv, datetime, json, os, sys
import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
from backtests.run import RULES  # noqa: E402
from risk.gate import pre_trade, kill_switches  # noqa: E402

STATE = os.path.join(ROOT, "reports", "paper_state.json")
LOG = os.path.join(ROOT, "reports", "paper_trades.csv")
FEE = 0.001


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"cash": 10000.0, "units": 0.0, "entry": 0.0, "stop": 0.0, "peak": 10000.0,
            "day": None, "day_start_equity": 10000.0, "expected_fill": 0.0, "worst": 0.0, "best": 0.0,
            "opened_at": None, "last_heartbeat": None, "risk_usd": 0.0}


def equity(st, px):
    return st["cash"] + st["units"] * px


def step(st, hist, ts, rule="trend50"):
    px = float(hist["close"].iloc[-1])
    sig = int(RULES[rule](hist).iloc[-1])
    eq = equity(st, px)
    st["peak"] = max(st["peak"], eq)
    day = str(ts.date())
    if st["day"] != day:
        st["day"], st["day_start_equity"] = day, eq
    day_pnl = eq / st["day_start_equity"] - 1
    rets = hist["close"].pct_change().dropna().tail(24)
    daily_range = float(rets.std() * (24 ** 0.5) * px) if len(rets) > 2 else px * 0.03
    events = []
    tripped = kill_switches(day_pnl, 0, 0, 1, 0)

    if st["units"] > 0:
        r = (px - st["entry"]) / max(st["entry"] - st["stop"], 1e-9)
        st["worst"], st["best"] = min(st["worst"], r), max(st["best"], r)
        if sig == 0 or px <= st["stop"]:
            proceeds = st["units"] * px * (1 - FEE)
            pnl = proceeds - st["units"] * st["expected_fill"] * (1 + FEE)
            st["cash"] += proceeds
            events.append({"closed_at": ts, "symbol": "ETH", "side": "long", "expected_fill": st["expected_fill"],
                           "actual_fill": px, "costs": st["units"] * px * FEE * 2, "worst_point_r": st["worst"],
                           "best_point_r": st["best"], "pnl_r": pnl / max(st["risk_usd"], 1e-9),
                           "funding_pct_rank": float(hist["funding"].rank(pct=True).iloc[-1] * 100) if "funding" in hist else 50.0,
                           "vol_at_entry": round(daily_range, 2), "rule_followed": True, "pnl_usd": pnl})
            st.update({"units": 0.0, "entry": 0.0, "stop": 0.0})
    elif sig == 1:
        if tripped:
            events.append({"note": "blocked: " + "; ".join(tripped)})
        else:
            stop = px - 2 * daily_range
            size, why = pre_trade(eq, st["peak"], px, stop, spread_bps=2.0, data_age_ms=0)
            size = min(size, st["cash"] / (px * (1 + FEE)))
            if why:
                events.append({"note": "gate: " + why})
            elif size > 0:
                st["cash"] -= size * px * (1 + FEE)
                st.update({"units": size, "entry": px, "stop": stop, "expected_fill": px, "worst": 0.0, "best": 0.0,
                           "opened_at": str(ts), "risk_usd": size * (px - stop)})
                events.append({"note": "PAPER BUY %.4f ETH @ %.2f stop %.2f" % (size, px, stop)})
    st["last_heartbeat"] = str(ts)
    return st, events, equity(st, px)


def write_log(events):
    rows = [e for e in events if "closed_at" in e]
    if not rows:
        return
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        if new:
            w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "demo_ETHUSDT_1h.csv"))
    ap.add_argument("--rule", default="trend50", choices=list(RULES))
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--replay", action="store_true")
    ap.add_argument("--hours", type=int, default=24 * 14)
    a = ap.parse_args()
    df = pd.read_csv(a.data, index_col=0, parse_dates=True)
    st = load_state()
    idx = range(len(df) - (a.hours if a.replay else 1), len(df))
    closed = 0
    eq = equity(st, float(df["close"].iloc[-1]))
    for i in idx:
        if i < 60:
            continue
        st, ev, eq = step(st, df.iloc[: i + 1], df.index[i], a.rule)
        write_log(ev)
        closed += sum(1 for e in ev if "closed_at" in e)
        for e in ev:
            if "note" in e:
                print(df.index[i], e["note"])
    json.dump(st, open(STATE, "w"), indent=2, default=str)
    print("PAPER equity $%.2f | open units %.4f | closed trades this run %d | peak $%.2f" % (eq, st["units"], closed, st["peak"]))


if __name__ == "__main__":
    main()
