# Put it on a clock (Part 6, Step 4)

Your laptop sleeps. Markets don't.

| When | Who | Where |
|---|---|---|
| every hour | the live loop | your server, plain code |
| every night | Scout + trade autopsy | cloud scheduled task |
| every Sunday | Coach + Skeptic | cloud scheduled task |

Claude Code's cloud scheduled tasks run even when your computer is off. Create them by typing `/schedule`.
They work on a fresh copy of your project, and your exchange key was never in it.

Hourly paper loop on a small always-on server near your exchange, with **no AI calls**:

```bash
# every hour: run the ACCEPTED strategies, size them, send them through the gate (paper account)
5 * * * * cd ~/trading-desk && uv run python live/run.py >> logs/live.log 2>&1
```

Nightly (scheduled task prompt):
```
Run the Scout night shift (/scout-night-shift ETH, BTC, SOL), then the trade autopsy
(/trade-autopsy) on reports/paper_trades.csv. Commit results to a branch. Paper only.
```

Sunday (scheduled task prompt): see [.claude/commands/weekly-review.md](../.claude/commands/weekly-review.md).
Run it on a copy of the project, never your live folder.

The team thinks at night. Code trades all day.
