# risk/ : the wall. Opus proposes. Code decides.

**Locked by design.** `.claude/settings.json` denies `Edit(./risk/**)`. Opus writes this once, you approve it, and the deny rules lock it.

- `src/lib.rs`: Roan's Rust risk gate: sizing (0.5% risk per trade), the drawdown brake and two safety checks (stale data, spread too wide). `cargo test` in this folder.
- `gate.py`: the same logic in Python, used by the paper loop, plus the four kill switches.

## Sizing (article example)

$10,000 paper account. BTC buy at 44,000. BTC moves about 1,500 on a normal day, so the stop goes 2x that away: 41,000.
Risk per coin: 3,000. Max loss allowed: $50. Position = 50 / 3,000 = **0.0167 BTC**.

## Drawdown brake

| Drawdown | Position size |
|---|---|
| 0 to 5% | full |
| 5 to 10% | half |
| 10 to 15% | quarter |
| 15% or more | stop. YOU review before anything restarts |

## Kill switches (all in code)

| Switch | Trigger | Action |
|---|---|---|
| DAILY LOSS | down 2% today | no new trades |
| HEARTBEAT | live loop silent for 2 hours | cancel all orders + alert |
| FAT FINGER | order 3x bigger than normal | reject it |
| COACH LOCK | more than 1 promotion in a week | freeze + alert |
