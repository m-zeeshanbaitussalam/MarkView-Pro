"""
MarkView Pro - User Session & Preferences Manager
Stores recently opened files, active theme, zoom level, and window geometry.
"""
import os
import json
from typing import List, Dict, Any

CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".markview_config.json")

DEFAULT_CONFIG = {
    "theme": "github_dark",
    "font_size": 12,
    "view_mode": "split",
    "show_sidebar": True,
    "recent_files": [],
    "window_geometry": "1180x760",
    "last_file": ""
}


class SessionManager:
    """Manages application state and history."""

    def __init__(self):
        self.config: Dict[str, Any] = DEFAULT_CONFIG.copy()
        self.load()

    def load(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.config.update(data)
            except Exception as e:
                print(f"[Session Warning] Failed to read config: {e}")

    def save(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"[Session Warning] Failed to write config: {e}")

    def add_recent_file(self, filepath: str):
        if not filepath or not os.path.exists(filepath):
            return
        abs_path = os.path.abspath(filepath)
        recent = self.config.get("recent_files", [])
        if abs_path in recent:
            recent.remove(abs_path)
        recent.insert(0, abs_path)
        self.config["recent_files"] = recent[:10]  # Keep top 10
        self.config["last_file"] = abs_path
        self.save()

    def get_recent_files(self) -> List[str]:
        # Filter existing files
        recent = [p for p in self.config.get("recent_files", []) if os.path.exists(p)]
        self.config["recent_files"] = recent
        return recent


_session_instance = None

def get_session() -> SessionManager:
    global _session_instance
    if _session_instance is None:
        _session_instance = SessionManager()
    return _session_instance
