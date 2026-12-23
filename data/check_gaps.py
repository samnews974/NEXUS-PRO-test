"""data/check_gaps.py: print every missing bar and mark the exam line.

    python data/check_gaps.py data/demo_ETHUSDT_1h.csv --freq 1h --exam 2026-11-01
"""
import argparse
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("csv")
ap.add_argument("--freq", default="1h")
ap.add_argument("--exam", default="2026-11-01")
a = ap.parse_args()
df = pd.read_csv(a.csv, index_col=0, parse_dates=True).sort_index()
full = pd.date_range(df.index[0], df.index[-1], freq=a.freq)
missing = full.difference(df.index)
print(f"rows={len(df)} expected={len(full)} missing={len(missing)} duplicates={int(df.index.duplicated().sum())}")
for m in missing[:200]:
    print("MISSING", m)
exam = pd.Timestamp(a.exam)
print(f"PRACTICE: {df.index[0]} -> before {exam.date()}  ({int((df.index < exam).sum())} bars)")
print(f"EXAM:     {exam.date()} onward (data the model has never seen)  ({int((df.index >= exam).sum())} bars)")
