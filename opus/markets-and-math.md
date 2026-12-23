# How markets actually pay you (Part 2) and the math that tells skill from luck

## Two shapes of edge
- **Trend**: the past 12 months of returns predicted the next month in every one of 58 markets (Moskowitz, Ooi & Pedersen, 2012). After about a year, the effect partly reversed.
- **Snap-back**: the short-horizon reversal.

The same chart can pay you twice. Trend on the slow timeframe. Snap-back on the fast one.

## Four tolls on every trade
Fees, spread, slippage and **impact**. Impact is the silent killer:

```
impact ≈ daily volatility × √(your size ÷ daily volume)
```

On a market that moves 3% a day, trading 1% of a day's volume costs about 0.3%. Trade 10% of a day's volume and it's about 0.95%. Grow your size 100x and your cost per trade grows 10x.

## Sharpe ratio
Return divided by how bumpy that return is.

| Sharpe | Chance of a losing year |
|---|---|
| 0.5 | 31% |
| 1.0 | 16% |
| 2.0 | 2.3% |
| 3.0 | 0.1% |

A Sharpe 1 strategy loses money about one year in six. And that's a GOOD strategy.

## Luck bar (multiple testing)
With 5 years of data, try more than 45 versions of a strategy and the best one will likely show a Sharpe of 1 or more by pure luck (Bailey, Borwein, López de Prado & Zhu, 2014).

| Ideas tested | Years of data before luck stops faking Sharpe 1 |
|---|---|
| 10 | 2.5 |
| 45 | 5.0 |
| 100 | 6.4 |
| 1,000 | 10.6 |
| 10,000 | 14.9 |

`luck_bar(trials)` in [backtests/run.py](../backtests/run.py) computes how good the luckiest of your worthless ideas would look. A real edge has to beat THAT, not just beat zero. This is the core of the Deflated Sharpe Ratio.

## Memorization risk
A 2025 study from the University of Florida found that AI models can recall exact market numbers from before their training cutoff. That's why the exam only uses data after October 2026 (the article places Opus 5.6's training cutoff there): from **2026-11-01**.
