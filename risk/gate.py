"""risk/gate.py: Python mirror of risk/src/lib.rs, used by the paper loop (live/run.py).

THIS FOLDER IS LOCKED. Opus writes it once, YOU approve it, and the deny rules in
.claude/settings.json stop any agent from editing it. Change it only by hand.
"""

LIMITS = {"risk_per_trade": 0.005, "max_spread_bps": 25.0, "max_data_age_ms": 5000}


def brake(drawdown):
    """Drawdown brake: the deeper the hole, the smaller the bet. 15%+ down = flat until YOU restart it."""
    if drawdown < 0.05:
        return 1.0
    if drawdown < 0.10:
        return 0.5
    if drawdown < 0.15:
        return 0.25
    return 0.0


def pre_trade(equity, peak, entry, stop, spread_bps, data_age_ms, limits=LIMITS):
    """Every order passes here. No AI. Returns (size, None) to send, or (0, reason)."""
    if data_age_ms > limits["max_data_age_ms"]:
        return 0.0, "StaleData"
    if spread_bps > limits["max_spread_bps"]:
        return 0.0, "SpreadTooWide"
    risk_per_unit = abs(entry - stop)
    if not risk_per_unit > 0.0:
        return 0.0, "BadStop"
    scale = brake(1.0 - equity / peak)
    if scale == 0.0:
        return 0.0, "Flat"
    return equity * limits["risk_per_trade"] * scale / risk_per_unit, None


def kill_switches(day_pnl_pct, silent_minutes, order_size, normal_size, promotions_this_week):
    """All in code. Returns a list of tripped switches."""
    tripped = []
    if day_pnl_pct <= -0.02:
        tripped.append("DAILY LOSS: down 2% today -> no new trades")
    if silent_minutes >= 120:
        tripped.append("HEARTBEAT: live loop silent for 2 hours -> cancel all orders + alert")
    if normal_size > 0 and order_size > 3 * normal_size:
        tripped.append("FAT FINGER: order 3x bigger than normal -> reject it")
    if promotions_this_week > 1:
        tripped.append("COACH LOCK: more than 1 promotion in a week -> freeze + alert")
    return tripped
