import pandas as pd
from schemas import Signal


def _candles(df: pd.DataFrame, limit: int = 200) -> list[dict]:
    sub = df.tail(limit)
    out = []
    for ts, r in sub.iterrows():
        out.append({
            "time": int(pd.Timestamp(ts).timestamp()),
            "open": float(r["Open"]),
            "high": float(r["High"]),
            "low": float(r["Low"]),
            "close": float(r["Close"]),
        })
    return out


def strat_range_breakout(df: pd.DataFrame, sym: str, tf: str) -> list[Signal]:
    if len(df) < 40:
        return []
    candles = _candles(df, 200)
    win = df.iloc[-25:-1]
    last = df.iloc[-1]
    hi = float(win["High"].max())
    lo = float(win["Low"].min())
    px = float(last["Close"])
    ts = float(pd.Timestamp(df.index[-1]).timestamp())
    t0, t1 = candles[0]["time"], candles[-1]["time"]

    if px > hi:
        sl = round(lo, 5)
        risk = max(px - sl, px * 0.002)
        return [Signal(
            id=f"{sym}:{tf}:brk_hi:{int(ts)}",
            symbol=sym, timeframe=tf, status="ACTIVE",
            strategy="Range High Sweep + Breakout", direction="BUY",
            entry=round(px, 5), sl=sl, tp=round(px + risk * 2, 5),
            confirmed_ts=ts, candles=candles,
            drawings=[{"type": "line", "label": "Range High", "color": "#a855f7", "points": [{"time": t0, "value": hi}, {"time": t1, "value": hi}]}],
        )]
    if px < lo:
        sl = round(hi, 5)
        risk = max(sl - px, px * 0.002)
        return [Signal(
            id=f"{sym}:{tf}:brk_lo:{int(ts)}",
            symbol=sym, timeframe=tf, status="ACTIVE",
            strategy="Range Low Sweep + Breakdown", direction="SELL",
            entry=round(px, 5), sl=sl, tp=round(px - risk * 2, 5),
            confirmed_ts=ts, candles=candles,
            drawings=[{"type": "line", "label": "Range Low", "color": "#a855f7", "points": [{"time": t0, "value": lo}, {"time": t1, "value": lo}]}],
        )]
    return []


# Paste future video-derived strategy functions here and add them to STRATEGIES.
STRATEGIES = [
    strat_range_breakout,
]


def run_all_strategies(df: pd.DataFrame, sym: str, tf: str) -> list[Signal]:
    out: list[Signal] = []
    for fn in STRATEGIES:
        out.extend(fn(df, sym, tf))
    return out
