"""Local JSON data read/write helpers."""

import json
import os
from typing import Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")


def _ensure_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def load_json(filename: str) -> Any:
    """Load data from a JSON file in the data/ directory. Returns empty dict if not found."""
    _ensure_dir()
    filepath = os.path.join(DATA_DIR, filename)
    if not os.path.exists(filepath):
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(filename: str, data: Any):
    """Save data to a JSON file in the data/ directory."""
    _ensure_dir()
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def update_json(filename: str, updates: dict):
    """Load, merge updates, and save back."""
    current = load_json(filename)
    if isinstance(current, dict):
        current.update(updates)
    else:
        current = updates
    save_json(filename, current)
