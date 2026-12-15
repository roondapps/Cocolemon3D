import os
import json


class ProjectDatabase:
    def __init__(self, user_data_dir="."):
        self.user_data_dir = user_data_dir
        self.index_path = os.path.join(user_data_dir, "projects_index.json")
        self.entries = []
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.index_path):
                with open(self.index_path, "r", encoding="utf-8") as f:
                    self.entries = json.load(f)
        except Exception:
            self.entries = []

    def _save(self):
        try:
            os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
            with open(self.index_path, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, indent=2)
        except Exception:
            pass

    def register(self, name, path):
        self.entries = [e for e in self.entries if e.get("name") != name]
        self.entries.append({"name": name, "path": path})
        self._save()

    def all_projects(self):
        return list(self.entries)
