# coach/next_focus.py: pick what the Coach works on this week (Thompson sampling, a simple cousin of RD-Agent-Quant's scheduler)
import json, os, random, sys

AREAS = ["new ideas", "entries", "exits", "costs"]
FILE = "reports/bandit.json"


def pick(stats):
    # draw a believable win rate for each area from its record so far, then work on the highest draw
    draws = {a: random.betavariate(1 + stats[a]["wins"], 1 + stats[a]["losses"]) for a in AREAS}
    return max(draws, key=draws.get)


def update(stats, area, promoted):
    stats[area]["wins" if promoted else "losses"] += 1


if __name__ == "__main__":
    stats = json.load(open(FILE)) if os.path.exists(FILE) else {a: {"wins": 0, "losses": 0} for a in AREAS}
    if sys.argv[1] == "pick":
        print("this week, work on:", pick(stats))
    else:  # update <area> <1 if promoted else 0>
        update(stats, sys.argv[2], sys.argv[3] == "1")
        os.makedirs("reports", exist_ok=True)
        json.dump(stats, open(FILE, "w"), indent=2)
