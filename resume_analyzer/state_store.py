"""Local JSON persistence for the Two-Version Resume workflow."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

STATE_FILE = Path(__file__).resolve().parent.parent / "data" / "two_version_state.json"


def _now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def default_state() -> Dict[str, Any]:
    """Return a clean empty two-version state following the agreed JSON schema."""
    return {
        "schema_version": "1.0",
        "updated_at": _now_iso(),
        "inputs": {
            "resume_raw": "",
            "job_description": "",
            "jd_target_skills": [],
            "matched_skills": [],
            "missing_skills": [],
        },
        "coverage": {
            "initial_pct": 0.0,
            "current_pct": 0.0,
            "label": "JD Skill Coverage (%)",
        },
        "learned_skills": [],
        "resume_v1": None,
        "past_jobs": [],
        "resume_v2": None,
        "new_jobs": [],
    }


def load_state(path: Path = STATE_FILE) -> Dict[str, Any]:
    """Load persisted state from disk, returning defaults if missing or invalid."""
    if not path.exists():
        return default_state()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return default_state()
        merged = default_state()
        merged.update(data)
        return merged
    except (OSError, json.JSONDecodeError):
        return default_state()


def save_state(state: Dict[str, Any], path: Path = STATE_FILE) -> Dict[str, Any]:
    """Persist state JSON to disk with updated timestamp."""
    state["updated_at"] = _now_iso()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    return state


def reset_state(path: Path = STATE_FILE) -> Dict[str, Any]:
    """Reset persisted state back to an empty default schema."""
    return save_state(default_state(), path=path)
