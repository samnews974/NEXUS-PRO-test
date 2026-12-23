//! Rough latency check: time per microprice + gate call. `cargo run --release --example bench`
use engine::{gate, microprice, Throttle, Top};
use std::time::Instant;

fn main() {
    let n = 5_000_000u64;
    let mut th = Throttle { tokens: 1e12, cap: 1e12, rate: 1e9, last_ns: 0 };
    let mut acc = 0.0f64;
    let start = Instant::now();
    for i in 0..n {
        let t = Top { bid_px: 100.0, bid_sz: 1.0 + (i % 9) as f64, ask_px: 100.1, ask_sz: 1.0 + (i % 5) as f64 };
        acc += microprice(&t);
        if gate(&t, 10.0, &mut th, i * 1_000) == engine::Gate::Send { acc += 1.0; }
    }
    let ns = start.elapsed().as_nanos() as f64 / n as f64;
    println!("{:.2} ns per microprice + gate check (checksum {:.1})", ns, acc);
}
