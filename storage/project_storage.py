import os
import json
from core.logger import log
from core.project_manager import ProjectManager


def _resolve_user_data_dir():
    try:
        from kivy.app import App
        app = App.get_running_app()
        if app is not None:
            return app.user_data_dir
    except Exception:
        pass
    return "."


def _base_dir(user_data_dir=None):
    if not user_data_dir:
        user_data_dir = _resolve_user_data_dir()
    d = os.path.join(user_data_dir, "projects")
    os.makedirs(d, exist_ok=True)
    return d


def save_project(project, user_data_dir=None):
    try:
        path = os.path.join(_base_dir(user_data_dir), project.name + ".cc3d")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(project.to_dict(), f, indent=2)
        return "Proyek disimpan: " + project.name + ".cc3d"
    except Exception as e:
        log.error("save_project: %s" % e)
        return "Gagal menyimpan: %s" % e


def load_latest_project(user_data_dir=None):
    try:
        d = _base_dir(user_data_dir)
        files = sorted([f for f in os.listdir(d) if f.endswith(".cc3d")])
        if not files:
            return None
        path = os.path.join(d, files[-1])
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return ProjectManager.from_dict(data)
    except Exception as e:
        log.error("load_latest_project: %s" % e)
        return None


def list_projects(user_data_dir=None):
    try:
        return [f for f in os.listdir(_base_dir(user_data_dir)) if f.endswith(".cc3d")]
    except Exception:
        return []
