from dataclasses import dataclass, field, asdict
from typing import Literal, List, Dict, Any

Direction = Literal["BUY", "SELL"]

@dataclass
class DrawingOverlay:
    kind: Literal["box", "hline", "level"]
    label: str
    color: str
    start_ts: int | None = None
    end_ts: int | None = None
    price: float | None = None
    low: float | None = None
    high: float | None = None

@dataclass
class BreakoutSignal:
    id: str
    symbol: str
    timeframe: str
    strategy: str
    direction: Direction
    confirmed_ts: int
    entry: float
    sl: float
    tp: float
    status: Literal["CONFIRMED", "PENDING_REVIEW"] = "CONFIRMED"
    drawings: List[DrawingOverlay] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
