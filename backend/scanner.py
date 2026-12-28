import json, os, urllib.request, urllib.parse
import yfinance as yf
from strategies import run_all_strategies

SYMBOLS = ["GC=F", "NQ=F", "EURUSD=X", "BTC-USD", "NVDA"]  # Gold futures, Nasdaq futures, FX, BTC, stock
TIMEFRAMES = ["15m", "1h"]

from datetime import datetime, timezone

# Skip if the latest candle is older than 30 minutes (market closed / stale data)
candle_age_minutes = (datetime.now(timezone.utc).timestamp() - signal.confirmed_ts) / 60
if candle_age_minutes > 30:
    continue

def send_telegram(text: str) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10)

def main() -> None:
    os.makedirs("data", exist_ok=True)
    seen_path = "data/seen_signals.json"
    seen = set(json.load(open(seen_path))) if os.path.exists(seen_path) else set()
    feed = []

    for sym in SYMBOLS:
        for tf in TIMEFRAMES:
            df = yf.download(sym, period="10d", interval=tf, auto_adjust=True, progress=False)
            if df is None or df.empty:
                continue
            if hasattr(df.columns, "nlevels") and df.columns.nlevels > 1:
                df.columns = df.columns.get_level_values(0)
            for sig in run_all_strategies(df, sym, tf):
                feed.append(sig.to_dict())
                if sig.id not in seen:
                    seen.add(sig.id)
                    send_telegram(f"[{sig.status}] {sig.symbol} {sig.timeframe} | {sig.strategy} | {sig.direction} @ {sig.entry:.2f} (SL {sig.sl:.2f}, TP {sig.tp:.2f})")

    with open("data/signals.json", "w") as f:
        json.dump(feed, f, indent=2)
    with open(seen_path, "w") as f:
        json.dump(sorted(seen), f)

if __name__ == "__main__":
    main()
