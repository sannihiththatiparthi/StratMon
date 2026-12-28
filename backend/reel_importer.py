import json, os, time
from typing import Dict, Any

def draft_strategy_from_reel(video_path: str, notes: str = "") -> Dict[str, Any]:
    """
    Wire this to a multimodal video API (passing video_path) to extract a draft rule card.
    Always saves as status='PENDING_REVIEW' until you verify session, SL, and candle-close rules.
    """
    draft = {
        "id": f"reel-{int(time.time())}",
        "source_file": os.path.basename(video_path),
        "status": "PENDING_REVIEW",
        "session_anchor": "America/New_York",
        "requires_candle_close": True,
        "notes_from_user": notes,
        "extracted_rules": {
            "setup": "Needs manual confirmation from video frames/audio",
            "entry_trigger": "TBD",
            "invalidation_sl": "TBD",
            "drawings": ["box", "hline"],
        },
    }
    os.makedirs("data", exist_ok=True)
    out_path = os.path.join("data", "pending_strategies.json")
    existing = json.load(open(out_path)) if os.path.exists(out_path) else []
    existing.append(draft)
    with open(out_path, "w") as f:
        json.dump(existing, f, indent=2)
    return draft
