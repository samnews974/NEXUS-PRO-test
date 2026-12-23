# Go live 24/7 (Part 6)

Most AI trading setups die the moment the AI decides how much to risk. So we build a wall. **Opus proposes. Code decides.**

## Step 1: Size every trade
Never risk more than 0.5% of your account on one trade. Put the stop-loss where normal daily noise can't hit it.

$10,000 paper account. BTC buy at 44,000. BTC moves about 1,500 on a normal day, so the stop goes 2x that away: 41,000.
Risk per coin: 3,000. Max loss allowed: $50. Position = 50 ÷ 3,000 = **0.0167 BTC**.

## Step 2: The drawdown brake
| Drawdown | Position size |
|---|---|
| 0 to 5% | full |
| 5 to 10% | half |
| 10 to 15% | quarter |
| 15% or more | stop. YOU review before anything restarts |

## Step 3: The risk gate
[risk/src/lib.rs](../risk/src/lib.rs) (Rust) and [risk/gate.py](../risk/gate.py) (Python mirror): stale data or a suddenly huge spread → no trade. Otherwise size with the 0.5% rule and shrink with the drawdown brake.

## Step 4: Put it on a clock
See [schedule.md](schedule.md).

## Step 5: Climb, don't jump
| Rung | Stage | Requirement |
|---|---|---|
| 1 | PRACTICE | the Skeptic accepted |
| 2 | EXAM | passes on data after the cutoff |
| 3 | PAPER, 30 DAYS | every order through the gate |
| 4 | LIVE, 10% SIZE | real money, tiny size |
| 5 | FULL SIZE | only after weeks of clean logs |

Every promoted challenger starts again at rung 1. Every rung is signed by YOU.

## Step 6: The kill switches. All in code.
```
DAILY LOSS   down 2% today → no new trades
HEARTBEAT    live loop silent for 2 hours → cancel all orders + alert
FAT FINGER   order 3x bigger than normal → reject it
COACH LOCK   more than 1 promotion in a week → freeze + alert
```

## The Honest Contract
**This setup CAN:** research every night & kill bad ideas before they cost you · get better week after week, in files you can read & undo · execute in nanoseconds from next to your exchange.

**This setup CANNOT:** predict the future (that's why the AI never forecasts prices) · out-run the biggest HFT firms on raw speed · guarantee profit or turn a weak idea into an edge.
