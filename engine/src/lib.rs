#[derive(Clone, Copy)]
pub struct Top { pub bid_px: f64, pub bid_sz: f64, pub ask_px: f64, pub ask_sz: f64 }

/// Size-weighted mid: leans toward the side about to get eaten (simple form of Stoikov's micro-price, 2018)
#[inline]
pub fn microprice(t: &Top) -> f64 {
    (t.bid_px * t.ask_sz + t.ask_px * t.bid_sz) / (t.bid_sz + t.ask_sz)
}

/// Token bucket: max `rate` orders per second, bursts up to `cap`. No allocation, no system calls.
pub struct Throttle { pub tokens: f64, pub cap: f64, pub rate: f64, pub last_ns: u64 }

#[derive(Debug, PartialEq)]
pub enum Gate { Send, SpreadTooWide, Throttled }

/// Every order passes here: the book must look normal and we must not spam the exchange
#[inline]
pub fn gate(t: &Top, normal_spread_bps: f64, th: &mut Throttle, now_ns: u64) -> Gate {
    let spread_bps = (t.ask_px - t.bid_px) / ((t.ask_px + t.bid_px) * 0.5) * 1e4;
    if spread_bps > 5.0 * normal_spread_bps { return Gate::SpreadTooWide; }
    let dt = now_ns.saturating_sub(th.last_ns) as f64 * 1e-9;
    th.last_ns = now_ns;
    th.tokens = (th.tokens + dt * th.rate).min(th.cap);
    if th.tokens < 1.0 { return Gate::Throttled; }
    th.tokens -= 1.0;
    Gate::Send
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn article_order_book_example() {
        // ASK 100.10 size 1, BID 100.00 size 9 -> mid 100.05, microprice 100.09
        let t = Top { bid_px: 100.00, bid_sz: 9.0, ask_px: 100.10, ask_sz: 1.0 };
        assert!((microprice(&t) - 100.09).abs() < 1e-9);
    }

    #[test]
    fn spread_guard() {
        let wide = Top { bid_px: 100.00, bid_sz: 5.0, ask_px: 101.00, ask_sz: 5.0 };
        let mut th = Throttle { tokens: 5.0, cap: 5.0, rate: 10.0, last_ns: 0 };
        assert_eq!(gate(&wide, 10.0, &mut th, 1_000_000), Gate::SpreadTooWide);
    }

    #[test]
    fn throttle_guard() {
        let ok = Top { bid_px: 100.00, bid_sz: 5.0, ask_px: 100.10, ask_sz: 5.0 };
        let mut th = Throttle { tokens: 2.0, cap: 2.0, rate: 1.0, last_ns: 0 };
        assert_eq!(gate(&ok, 10.0, &mut th, 0), Gate::Send);
        assert_eq!(gate(&ok, 10.0, &mut th, 0), Gate::Send);
        assert_eq!(gate(&ok, 10.0, &mut th, 0), Gate::Throttled);
        assert_eq!(gate(&ok, 10.0, &mut th, 1_000_000_000), Gate::Send); // 1 s later: one token refilled
    }
}
