from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class Signal:
    id: str
    symbol: str
    timeframe: str
    status: str
    strategy: str
    direction: str
    entry: float
    sl: float
    tp: float
    confirmed_ts: float
    asset_class: str = "commodities"
    candles: list[dict[str, Any]] = field(default_factory=list)
    drawings: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
