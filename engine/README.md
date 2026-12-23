# engine/ : the low-latency hot path (Rust)

```
WEBSOCKET → ORDER BOOK → MICROPRICE → GATE → ORDER GATEWAY → EXCHANGE
                                            ↓
                                   logs (separate thread)
```

**Opus is never in the hot path.** The hot path is everything between "data arrives" and "order leaves". Opus designs it, writes it and tests it, then steps out of the way.

- `microprice`: size-weighted mid. With ASK 100.10 × 1 and BID 100.00 × 9, the mid says 100.05 but the microprice says **100.09**: the price is leaning up.
- `gate`: two guards in one. `SpreadTooWide` (spread > 5x normal: market makers are running, you run too) and `Throttled` (token bucket so you never break the exchange's order-rate cap).

```bash
cd engine
cargo test
cargo run --release --example bench
```

Then make Opus grind (use `/effort ultracode`): see `.claude/commands/engine-grind.md`.

Your bottleneck is almost never your code. It's distance: rent your server in the same cloud region as your exchange, and play where milliseconds are enough (trends over hours, funding dislocations, order book pressure over seconds to minutes). Testnet only.
