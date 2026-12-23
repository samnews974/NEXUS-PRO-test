"""backtests/trials.py: the trial log. Every idea and every change is counted, forever.

    python backtests/trials.py count
    python backtests/trials.py add --idea "ETH close > 50h avg" --area "new ideas" --by scout --verdict REJECT
"""
import argparse, csv, datetime, os, sys

FILE = os.environ.get("TRIALS_FILE", "reports/trials.csv")
COLS = ["trial", "timestamp_utc", "idea", "area", "by", "verdict", "notes"]


def rows(path=None):
    path = path or FILE
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def count(path=None):
    return len(rows(path))


def add(idea, area="new ideas", by="quant", verdict="PENDING", notes="", path=None):
    path = path or FILE
    n = count(path) + 1
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerow({"trial": n, "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "idea": idea, "area": area, "by": by, "verdict": verdict, "notes": notes})
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["count", "add", "list"])
    ap.add_argument("--idea", default="")
    ap.add_argument("--area", default="new ideas", choices=["new ideas", "entries", "exits", "costs"])
    ap.add_argument("--by", default="quant")
    ap.add_argument("--verdict", default="PENDING")
    ap.add_argument("--notes", default="")
    a = ap.parse_args()
    if a.cmd == "count":
        print(count())
    elif a.cmd == "add":
        if not a.idea:
            sys.exit("--idea is required")
        print("logged trial", add(a.idea, a.area, a.by, a.verdict, a.notes))
    else:
        for r in rows():
            print(r)
