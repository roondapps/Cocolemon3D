import os


class AssetManager:
    def __init__(self, user_data_dir="."):
        self.assets_dir = os.path.join(user_data_dir, "assets")
        os.makedirs(self.assets_dir, exist_ok=True)

    def list_audio(self):
        return self._list_by_ext((".wav", ".mp3", ".ogg"))

    def list_images(self):
        return self._list_by_ext((".png", ".jpg", ".jpeg"))

    def _list_by_ext(self, exts):
        try:
            return [f for f in os.listdir(self.assets_dir) if f.lower().endswith(exts)]
        except Exception:
            return []

    def asset_path(self, filename):
        return os.path.join(self.assets_dir, filename)
