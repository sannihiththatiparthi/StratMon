from typing import List, Optional
from zoneinfo import ZoneInfo
import pandas as pd
from schemas import BreakoutSignal, DrawingOverlay

NY_TZ = ZoneInfo("America/New_York")

def _to_ny(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    idx = pd.to_datetime(out.index, utc=True)
    out.index = idx.tz_convert(NY_TZ)
    return out

def detect_ema_channel_breakout(df: pd.DataFrame, symbol: str, tf: str) -> Optional[BreakoutSignal]:
    if len(df) < 210:
        return None
    d = _to_ny(df)
    ema20_h = d["High"].ewm(span=20, adjust=False).mean()
    ema20_l = d["Low"].ewm(span=20, adjust=False).mean()
    ema200 = d["Close"].ewm(span=200, adjust=False).mean()

    prev, curr = d.iloc[-2], d.iloc[-1]
    ts = int(curr.name.timestamp())

    if curr["Close"] > ema200.iloc[-1] and prev["Close"] <= ema20_h.iloc[-2] and curr["Close"] > ema20_h.iloc[-1]:
        entry = float(curr["Close"])
        sl = float(min(prev["Low"], ema20_l.iloc[-1]))
        risk = max(entry - sl, 1e-6)
        return BreakoutSignal(
            id=f"{symbol}-{tf}-ema20hl-{ts}",
            symbol=symbol, timeframe=tf, strategy="20 EMA H/L + 200 EMA",
            direction="BUY", confirmed_ts=ts, entry=entry, sl=sl, tp=entry + 2 * risk,
            drawings=[
                DrawingOverlay("box", "20 EMA Channel", "#38bdf8", ts - 3600, ts + 1800, float(ema20_l.iloc[-1]), float(ema20_h.iloc[-1])),
                DrawingOverlay("hline", "200 EMA", "#f59e0b", price=float(ema200.iloc[-1])),
            ],
        )
    return None

def detect_ny_9am_sweep(df: pd.DataFrame, symbol: str, tf: str) -> Optional[BreakoutSignal]:
    d = _to_ny(df)
    today = d.index[-1].date()
    ny_9am = d[(d.index.date == today) & (d.index.hour == 9)]
    if ny_9am.empty or len(d) < 3:
        return None

    rng_high, rng_low = float(ny_9am["High"].max()), float(ny_9am["Low"].min())
    curr = d.iloc[-1]
    ts = int(curr.name.timestamp())
    start_ts = int(ny_9am.index[0].timestamp())

    if curr["Low"] < rng_low and curr["Close"] > rng_low:
        entry = float(curr["Close"])
        sl = float(curr["Low"])
        return BreakoutSignal(
            id=f"{symbol}-{tf}-ny9sweep-{ts}",
            symbol=symbol, timeframe=tf, strategy="9 AM NY Sweep + Reclaim",
            direction="BUY", confirmed_ts=ts, entry=entry, sl=sl, tp=rng_high,
            drawings=[
                DrawingOverlay("box", "9 AM NY Range", "#a78bfa", start_ts, ts + 3600, rng_low, rng_high),
                DrawingOverlay("hline", "Sweep Low", "#ef4444", price=sl),
            ],
        )
    return None

def detect_fvg_bos(df: pd.DataFrame, symbol: str, tf: str) -> Optional[BreakoutSignal]:
    if len(df) < 10:
        return None
    d = _to_ny(df)
    c1, c3 = d.iloc[-3], d.iloc[-1]
    prev_high = float(d["High"].iloc[-8:-1].max())
    ts = int(c3.name.timestamp())

    if c1["High"] < c3["Low"] and c3["Close"] > prev_high:
        entry = float(c3["Close"])
        sl = float(c1["High"])
        risk = max(entry - sl, 1e-6)
        return BreakoutSignal(
            id=f"{symbol}-{tf}-bos-fvg-{ts}",
            symbol=symbol, timeframe=tf, strategy="BOS + Bullish FVG",
            direction="BUY", confirmed_ts=ts, entry=entry, sl=sl, tp=entry + 2 * risk,
            drawings=[
                DrawingOverlay("box", "Bullish FVG", "#22c55e", int(c1.name.timestamp()), ts + 3600, float(c1["High"]), float(c3["Low"])),
                DrawingOverlay("hline", "BOS Level", "#eab308", price=prev_high),
            ],
        )
    return None

STRATEGIES = [detect_ema_channel_breakout, detect_ny_9am_sweep, detect_fvg_bos]

def run_all_strategies(df: pd.DataFrame, symbol: str, tf: str) -> List[BreakoutSignal]:
    signals = []
    for fn in STRATEGIES:
        sig = fn(df, symbol, tf)
        if sig:
            signals.append(sig)
    return signals
