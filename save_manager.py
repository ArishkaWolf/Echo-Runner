import json
from pathlib import Path


class SaveManager:
    def __init__(self, path="save_data.json"):
        self.path = Path(path)
        self.data = {
            "unlocked_level": 0,
            "best_times": {},
            "settings": {"volume": 0.0, "screen_shake": True},
        }
        self.load()

    def load(self):
        if not self.path.exists():
            self.save()
            return
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            self.data.update(loaded)
        except (json.JSONDecodeError, OSError):
            self.save()

    def save(self):
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def unlock_level(self, index):
        if index > self.data["unlocked_level"]:
            self.data["unlocked_level"] = index
            self.save()

    def set_best_time(self, level_index, seconds):
        key = str(level_index)
        current = self.data["best_times"].get(key)
        if current is None or seconds < current:
            self.data["best_times"][key] = round(seconds, 2)
            self.save()

    def best_time(self, level_index):
        return self.data["best_times"].get(str(level_index))

    def is_unlocked(self, index):
        return index <= self.data.get("unlocked_level", 0)
