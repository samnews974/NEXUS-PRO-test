pub struct Limits { pub risk_per_trade: f64, pub max_spread_bps: f64, pub max_data_age_ms: u64 }

#[derive(Debug, PartialEq)]
pub enum Verdict { Send(f64), StaleData, SpreadTooWide, BadStop, Flat }

/// Drawdown brake: the deeper the hole, the smaller the bet. 15%+ down = flat until YOU restart it.
#[inline]
pub fn brake(drawdown: f64) -> f64 {
    if drawdown < 0.05 { 1.0 } else if drawdown < 0.10 { 0.5 } else if drawdown < 0.15 { 0.25 } else { 0.0 }
}

/// Every order passes here. No AI, no allocation, no network. Returns the size to send, or why not.
#[inline]
pub fn pre_trade(equity: f64, peak: f64, entry: f64, stop: f64,
                 spread_bps: f64, data_age_ms: u64, l: &Limits) -> Verdict {
    if data_age_ms > l.max_data_age_ms { return Verdict::StaleData; }
    if spread_bps > l.max_spread_bps { return Verdict::SpreadTooWide; }
    let risk_per_unit = (entry - stop).abs();
    if !(risk_per_unit > 0.0) { return Verdict::BadStop; }
    let scale = brake(1.0 - equity / peak);
    if scale == 0.0 { return Verdict::Flat; }
    Verdict::Send(equity * l.risk_per_trade * scale / risk_per_unit)
}

#[cfg(test)]
mod tests {
    use super::*;
    const L: Limits = Limits { risk_per_trade: 0.005, max_spread_bps: 25.0, max_data_age_ms: 5000 };

    #[test]
    fn article_sizing_example() {
        // $10,000 paper account, BTC buy at 44,000, stop at 41,000 -> 0.0167 BTC
        match pre_trade(10_000.0, 10_000.0, 44_000.0, 41_000.0, 2.0, 100, &L) {
            Verdict::Send(s) => assert!((s - 50.0 / 3000.0).abs() < 1e-9),
            v => panic!("expected Send, got {:?}", v),
        }
    }

    #[test]
    fn brake_steps() {
        assert_eq!(brake(0.03), 1.0);
        assert_eq!(brake(0.07), 0.5);
        assert_eq!(brake(0.12), 0.25);
        assert_eq!(brake(0.16), 0.0);
        assert_eq!(pre_trade(8_400.0, 10_000.0, 44_000.0, 41_000.0, 2.0, 100, &L), Verdict::Flat);
    }

    #[test]
    fn safety_checks() {
        assert_eq!(pre_trade(10_000.0, 10_000.0, 44_000.0, 41_000.0, 2.0, 9000, &L), Verdict::StaleData);
        assert_eq!(pre_trade(10_000.0, 10_000.0, 44_000.0, 41_000.0, 40.0, 100, &L), Verdict::SpreadTooWide);
        assert_eq!(pre_trade(10_000.0, 10_000.0, 44_000.0, 44_000.0, 2.0, 100, &L), Verdict::BadStop);
    }
}
