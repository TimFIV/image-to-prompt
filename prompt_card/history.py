import json
import uuid
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional
from prompt_card.config import HISTORY_DIR, THUMBNAILS_DIR

HISTORY_LIMIT = 50
THUMBNAIL_MAX_BYTES = 180_000

@dataclass
class HistoryEntry:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    image_path: str = ""
    thumbnail_path: str = ""
    title: str = ""
    analysis: Optional[dict] = None
    status: str = "running"  # running, success, failed
    error: Optional[str] = None

def _history_file() -> Path:
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    return HISTORY_DIR / "history.json"

def get_history() -> list[dict]:
    path = _history_file()
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, TypeError):
        return []

def add_entry(entry: HistoryEntry) -> list[dict]:
    history = get_history()
    history = [e for e in history if e.get("id") != entry.id]
    history.insert(0, asdict(entry))
    history = history[:HISTORY_LIMIT]
    _save_history(history)
    return history

def update_entry(entry_id: str, patch: dict) -> Optional[dict]:
    history = get_history()
    updated = None
    for entry in history:
        if entry.get("id") == entry_id:
            entry.update(patch)
            updated = entry
            break
    _save_history(history)
    return updated

def delete_entry(entry_id: str) -> list[dict]:
    history = [e for e in get_history() if e.get("id") != entry_id]
    _save_history(history)
    return history

def clear_history():
    _save_history([])

def _save_history(history: list[dict]):
    _history_file().write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
