"""data/make_demo_data.py: synthetic hourly data so every script runs offline.

These files are SIMULATED, not market data. They exist so the desk can be checked
before real data is downloaded (see scripts/fetch_data.py). Three files:

  demo_ETHUSDT_1h_random.csv  random-walk prices (a tester should REJECT)
  demo_ETHUSDT_1h_trend.csv   a planted trend: regimes that persist for days (should PASS)
  demo_ETHUSDT_1h.csv         planted trend + funding spikes that flush crowded buyers
                              (the Coach's lesson: "step aside when funding is extreme")

Hourly bars from 2024-11-01 to 2027-03-01 (the simulated history runs past the
article date so the exam window holds enough trades to judge), exam line 2026-11-01.
"""
import os
import numpy as np
import pandas as pd

EXAM = pd.Timestamp("2026-11-01")
START = pd.Timestamp("2024-11-01 00:00")
END = pd.Timestamp("2027-03-01 00:00")  # simulated history continues past "today" so the exam has enough trades to judge
N = int((END - START) / pd.Timedelta("1h")) + 1
START_PX = 1500.0


def index():
    return pd.date_range(start=START, periods=N, freq="h")


def random_walk(seed=1, vol=0.006):
    rng = np.random.default_rng(seed)
    return START_PX * np.exp(np.cumsum(rng.normal(0, vol, N)))


def regime_trend(seed=2, vol=0.005, drift=0.0011, switch=1 / 72):
    """Hidden +1/-1 regime that flips on average every ~4 days: a planted, persistent trend."""
    rng = np.random.default_rng(seed)
    s = np.ones(N)
    for i in range(1, N):
        s[i] = -s[i - 1] if rng.random() < switch else s[i - 1]
    r = drift * s + rng.normal(0, vol, N)
    return START_PX * np.exp(np.cumsum(r))


def funding_with_flushes(close, seed=4, spike_p=0.02, depth=0.003, hold=24, recover=24):
    """Funding spikes during up-trends, followed by a flush of crowded buyers
    (a drop over the next `hold` hours, then a slow recovery)."""
    rng = np.random.default_rng(seed)
    lr = np.diff(np.log(close), prepend=np.log(close[0]))
    trend = pd.Series(lr).rolling(48).sum().shift(1).fillna(0).values
    f = rng.normal(0.0001, 0.00006, N)
    spikes, last = [], -999
    for i in np.where((trend > 0) & (rng.random(N) < spike_p))[0]:
        if i - last > hold + recover + 2:
            spikes.append(i)
            last = i
    f[spikes] += rng.uniform(0.0005, 0.0009, len(spikes))
    flush = np.zeros(N)
    for i in spikes:
        flush[i + 1:i + 1 + hold] -= depth
        flush[i + 1 + hold:i + 1 + hold + recover] += depth * hold / recover
    return f, close[0] * np.exp(np.cumsum(lr + flush))


def save(name, close, funding, out="data"):
    pd.DataFrame({"close": close, "funding": funding}, index=index()).rename_axis("time").to_csv(os.path.join(out, name))


def main(out="data"):
    plain_funding = np.random.default_rng(3).normal(0.0001, 0.00006, N)
    save("demo_ETHUSDT_1h_random.csv", random_walk(), plain_funding, out)
    save("demo_ETHUSDT_1h_trend.csv", regime_trend(), plain_funding, out)
    f, px = funding_with_flushes(regime_trend(seed=4))
    save("demo_ETHUSDT_1h.csv", px, f, out)
    print("wrote 3 simulated hourly files to", out, "| exam line:", EXAM.date())


if __name__ == "__main__":
    main()
