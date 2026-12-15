import os


class AudioManager:
    def __init__(self):
        self._sounds = {}
        self._current = None
        self.volume = 1.0
        self.available = self._check()

    def _check(self):
        try:
            from kivy.core.audio import SoundLoader
            return True
        except Exception:
            return False

    def load(self, path):
        if not self.available or not os.path.exists(path):
            return False
        try:
            from kivy.core.audio import SoundLoader
            snd = SoundLoader.load(path)
            if snd:
                self._sounds[path] = snd
                return True
        except Exception:
            pass
        return False

    def play(self, path):
        if self.load(path):
            try:
                snd = self._sounds[path]
                snd.volume = self.volume
                snd.play()
                self._current = path
                return True
            except Exception:
                pass
        return False

    def stop(self):
        if self._current and self._current in self._sounds:
            try:
                self._sounds[self._current].stop()
            except Exception:
                pass

    def set_volume(self, v):
        self.volume = max(0.0, min(1.0, float(v)))


audio_manager = AudioManager()
