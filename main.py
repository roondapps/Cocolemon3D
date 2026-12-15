
import os
import json
import math
import re
import random
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Rectangle, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except Exception:
    HAS_PIL = False


# ============================================================
# 1. ENGINE 3D & KARAKTER
# ============================================================
COLOR_MAP = {
    "merah": (0.9, 0.2, 0.2),
    "biru": (0.2, 0.45, 0.95),
    "hijau": (0.2, 0.8, 0.3),
    "kuning": (0.95, 0.9, 0.2),
    "oranye": (1.0, 0.55, 0.1),
    "ungu": (0.6, 0.3, 0.9),
    "pink": (1.0, 0.55, 0.75),
    "hitam": (0.1, 0.1, 0.1),
    "putih": (0.95, 0.95, 0.95),
    "coklat": (0.55, 0.35, 0.2),
}

NUM_MAP = {
    "satu": 1, "dua": 2, "tiga": 3, "empat": 4, "lima": 5,
    "enam": 6, "tujuh": 7, "delapan": 8, "sembilan": 9, "sepuluh": 10,
}


class Character3D:
    def __init__(self, name, species="kelinci", color="putih", cloth_color="biru"):
        self.name = name
        self.species = species
        self.color = color
        self.cloth_color = cloth_color
        self.expression = "senang"
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.scale = 1.0
        self.head_scale = 1.0
        self.rot_y = 0.0
        self.action = "diam"
        self.walk_phase = 0.0
        self.hop_phase = 0.0
        self.hops_total = 0
        self.hops_done = 0
        self.visible = True

    def to_dict(self):
        return self.__dict__.copy()

    @staticmethod
    def from_dict(d):
        c = Character3D(d.get("name", "Karakter"), d.get("species", "kelinci"),
                        d.get("color", "putih"), d.get("cloth_color", "biru"))
        c.__dict__.update(d)
        return c


class SceneObject3D:
    def __init__(self, name, obj_type, x=0.0, y=0.0, z=0.0, scale=1.0, color="hijau"):
        self.name = name
        self.obj_type = obj_type  # pohon, awan, rumah, batu, matahari
        self.x = x
        self.y = y
        self.z = z
        self.scale = scale
        self.color = color

    def to_dict(self):
        return self.__dict__.copy()


class Keyframe:
    def __init__(self, t, prop, value):
        self.t = t
        self.prop = prop
        self.value = value


class TimelineTrack:
    def __init__(self, target):
        self.target = target
        self.keys = []

    def add(self, t, prop, value):
        self.keys.append(Keyframe(t, prop, value))
        self.keys.sort(key=lambda k: k.t)

    def evaluate(self, t, prop, default=0.0):
        ks = [k for k in self.keys if k.prop == prop]
        if not ks:
            return default
        if t <= ks[0].t:
            return ks[0].value
        if t >= ks[-1].t:
            return ks[-1].value
        for i in range(len(ks) - 1):
            a, b = ks[i], ks[i + 1]
            if a.t <= t <= b.t:
                if isinstance(a.value, (int, float)) and isinstance(b.value, (int, float)):
                    alpha = (t - a.t) / max(1e-6, (b.t - a.t))
                    return a.value + (b.value - a.value) * alpha
                return a.value
        return default


class StudioProject:
    def __init__(self, name="Petualangan_Koko"):
        self.name = name
        self.characters = {}
        self.objects = []
        self.background = "taman"
        self.sky_color = "langit"
        self.duration = 30.0
        self.timeline = {}
        self.cam_zoom = 1.0
        self.cam_rot = 0.0
        self.cam_pan_x = 0.0
        self.cam_pan_y = 0.0
        self.cam_follow = ""
        self.add_default_environment()

    def add_default_environment(self):
        # Pohon dan awan bawaan agar taman terasa hidup
        self.objects = [
            SceneObject3D("pohon_1", "pohon", -4.5, 0, -2.0, 1.3, "hijau"),
            SceneObject3D("pohon_2", "pohon", 5.0, 0, -3.5, 1.5, "hijau"),
            SceneObject3D("pohon_3", "pohon", -7.0, 0, 2.0, 1.1, "hijau"),
            SceneObject3D("awan_1", "awan", -3.0, 4.5, -5.0, 1.2, "putih"),
            SceneObject3D("awan_2", "awan", 4.0, 5.2, -6.0, 1.4, "putih"),
            SceneObject3D("rumah_1", "rumah", 6.5, 0, -1.0, 1.2, "kuning"),
        ]

    def reset_environment(self, bg):
        self.background = bg
        self.objects = []
        if bg == "taman":
            self.add_default_environment()
        elif bg == "ruangan":
            self.objects = [
                SceneObject3D("meja", "rumah", -3.0, 0, 0.0, 0.8, "coklat"),
                SceneObject3D("lemari", "rumah", 4.0, 0, -1.5, 1.0, "coklat"),
            ]
        elif bg == "langit":
            self.objects = [
                SceneObject3D("awan_1", "awan", -2.5, 3.5, -3.0, 1.3, "putih"),
                SceneObject3D("awan_2", "awan", 3.0, 4.0, -4.0, 1.5, "putih"),
                SceneObject3D("matahari", "matahari", 6.0, 6.0, -8.0, 1.8, "kuning"),
            ]
        elif bg == "pantai":
            self.objects = [
                SceneObject3D("pohon_1", "pohon", -5.0, 0, -1.0, 1.3, "hijau"),
                SceneObject3D("awan_1", "awan", 2.0, 4.5, -5.0, 1.3, "putih"),
            ]

    def add_character(self, char):
        self.characters[char.name.lower()] = char

    def get_char(self, name):
        return self.characters.get(name.lower())

    def get_or_default_char(self):
        if self.characters:
            return list(self.characters.values())[0]
        return None

    def get_track(self, target):
        if target not in self.timeline:
            self.timeline[target] = TimelineTrack(target)
        return self.timeline[target]

    def add_key(self, target, t, prop, value):
        self.get_track(target).add(t, prop, value)
        if t > self.duration:
            self.duration = t

    def to_dict(self):
        return {
            "name": self.name,
            "background": self.background,
            "duration": self.duration,
            "cam_zoom": self.cam_zoom,
            "cam_rot": self.cam_rot,
            "cam_follow": self.cam_follow,
            "characters": {k: v.to_dict() for k, v in self.characters.items()},
            "objects": [o.to_dict() for o in self.objects],
            "timeline": {
                k: [[kf.t, kf.prop, kf.value] for kf in tr.keys]
                for k, tr in self.timeline.items()
            },
        }

    @staticmethod
    def from_dict(d):
        p = StudioProject(d.get("name", "Proyek"))
        p.background = d.get("background", "taman")
        p.duration = float(d.get("duration", 30.0))
        p.cam_zoom = float(d.get("cam_zoom", 1.0))
        p.cam_rot = float(d.get("cam_rot", 0.0))
        p.cam_follow = d.get("cam_follow", "")
        p.characters = {
            k: Character3D.from_dict(v)
            for k, v in d.get("characters", {}).items()
        }
        p.objects = [SceneObject3D(**o) for o in d.get("objects", [])]
        p.timeline = {}
        for target, arr in d.get("timeline", {}).items():
            tr = TimelineTrack(target)
            for t, prop, val in arr:
                tr.add(t, prop, val)
            p.timeline[target] = tr
        return p


# ============================================================
# 2. PARSER PERINTAH BAHASA INDONESIA (RULE-BASED)
# ============================================================
class IndonesianCommandEngine:
    def __init__(self, project: StudioProject):
        self.project = project
        self.history = []

    def execute(self, raw_text):
        text = raw_text.strip()
        if not text:
            return "Perintah kosong."
        low = text.lower()
        self.history.append(text)

        # 1. Buat karakter
        if any(k in low for k in ["buat karakter", "tambah karakter", "buat tokoh"]):
            species = "kelinci"
            for sp in ["kelinci", "beruang", "kucing", "anjing", "manusia", "robot", "dinosaurus", "burung"]:
                if sp in low:
                    species = sp
                    break
            m = re.search(r"bernama\s+([a-zA-Z0-9_]+)", text, re.IGNORECASE)
            name = m.group(1) if m else f"{species.capitalize()}_{len(self.project.characters)+1}"
            color = "putih"
            for c in COLOR_MAP:
                if c in low:
                    color = c
                    break
            ch = Character3D(name, species, color, "biru")
            self.project.add_character(ch)
            return f"Karakter '{name}' ({species}, warna {color}) berhasil dibuat."

        # 2. Warna
        if any(k in low for k in ["warnai", "ubah warna", "beri warna"]):
            color = None
            for c in COLOR_MAP:
                if c in low:
                    color = c
                    break
            if not color:
                return "Warna tidak dikenali. Gunakan: merah, biru, hijau, kuning, oranye, ungu, pink, hitam, putih, coklat."
            target = self._find_character(low)
            if not target:
                return "Karakter belum ada. Buat karakter dulu."
            if any(k in low for k in ["pakaian", "baju", "celana"]):
                target.cloth_color = color
                return f"Pakaian {target.name} diubah menjadi {color}."
            if "kepala" in low:
                target.color = color
                return f"Kepala {target.name} diwarnai {color}."
            target.color = color
            return f"Tubuh {target.name} diwarnai menjadi {color}."

        # 3. Latar / Scene
        if any(k in low for k in ["buat latar", "ubah latar", "buat taman", "buat ruangan", "buat langit", "buat pantai"]):
            bg = "taman"
            for b in ["taman", "ruangan", "langit", "pantai"]:
                if b in low:
                    bg = b
                    break
            self.project.reset_environment(bg)
            return f"Latar diubah menjadi {bg}."

        # 4. Ekspresi
        if any(k in low for k in ["tersenyum", "senang", "bahagia"]):
            ch = self._find_character(low) or self.project.get_or_default_char()
            if ch:
                ch.expression = "senang"
                return f"{ch.name} sekarang tersenyum senang."
        if any(k in low for k in ["sedih", "menangis"]):
            ch = self._find_character(low) or self.project.get_or_default_char()
            if ch:
                ch.expression = "sedih"
                return f"{ch.name} sekarang terlihat sedih."
        if any(k in low for k in ["terkejut", "kaget"]):
            ch = self._find_character(low) or self.project.get_or_default_char()
            if ch:
                ch.expression = "terkejut"
                return f"{ch.name} terkejut!"

        # 5. Aksi gerak
        action = None
        if "berjalan" in low or "jalan" in low:
            action = "berjalan"
        elif "berlari" in low or "lari" in low:
            action = "berlari"
        elif "melompat" in low or "lompat" in low:
            action = "melompat"
        elif "menari" in low or "tari" in low:
            action = "menari"
        elif "melambaikan" in low or "melambai" in low or "lambaikan" in low:
            action = "melambai"

        if action:
            ch = self._find_character(low) or self.project.get_or_default_char()
            if not ch:
                return "Belum ada karakter untuk dianimasikan."
            duration = self._extract_duration(low, default=3.0)
            repeat = self._extract_number(low, default=1)
            start_t = 0.0
            if ch.action != "diam" and self.project.timeline.get(ch.name):
                keys = self.project.timeline[ch.name].keys
                if keys:
                    start_t = max(k.t for k in keys)

            if action == "berjalan":
                ch.action = "berjalan"
                self.project.add_key(ch.name, start_t, "action", "berjalan")
                self.project.add_key(ch.name, start_t, "x", ch.x)
                self.project.add_key(ch.name, start_t + duration, "x", ch.x + 2.5 * (duration / 3.0))
                self.project.duration = max(self.project.duration, start_t + duration + 1.0)
                return f"{ch.name} berjalan selama {duration:.1f} detik."
            elif action == "berlari":
                ch.action = "berlari"
                self.project.add_key(ch.name, start_t, "action", "berlari")
                self.project.add_key(ch.name, start_t, "x", ch.x)
                self.project.add_key(ch.name, start_t + duration, "x", ch.x + 5.0 * (duration / 3.0))
                self.project.duration = max(self.project.duration, start_t + duration + 1.0)
                return f"{ch.name} berlari selama {duration:.1f} detik."
            elif action == "melompat":
                ch.action = "melompat"
                ch.hops_total = repeat
                ch.hops_done = 0
                self.project.add_key(ch.name, start_t, "action", "melompat")
                for i in range(repeat):
                    t0 = start_t + i * 1.0
                    self.project.add_key(ch.name, t0, "y", 0.0)
                    self.project.add_key(ch.name, t0 + 0.5, "y", 1.4)
                    self.project.add_key(ch.name, t0 + 1.0, "y", 0.0)
                self.project.duration = max(self.project.duration, start_t + repeat + 1.0)
                return f"{ch.name} melompat sebanyak {repeat} kali."
            elif action == "menari":
                ch.action = "menari"
                self.project.add_key(ch.name, start_t, "action", "menari")
                self.project.add_key(ch.name, start_t + duration, "action", "diam")
                self.project.duration = max(self.project.duration, start_t + duration + 1.0)
                return f"{ch.name} menari selama {duration:.1f} detik."
            elif action == "melambai":
                ch.action = "melambai"
                self.project.add_key(ch.name, start_t, "action", "melambai")
                self.project.add_key(ch.name, start_t + duration, "action", "diam")
                self.project.duration = max(self.project.duration, start_t + duration + 1.0)
                return f"{ch.name} melambaikan tangan selama {duration:.1f} detik."

        # 6. Geser posisi
        if any(k in low for k in ["geser", "pindahkan", "letakkan"]):
            ch = self._find_character(low) or self.project.get_or_default_char()
            if not ch:
                return "Belum ada karakter."
            if "tengah" in low:
                ch.x = 0.0
                return f"{ch.name} dipindahkan ke tengah."
            if "kiri" in low:
                ch.x -= 2.0
                return f"{ch.name} digeser ke kiri."
            if "kanan" in low:
                ch.x += 2.0
                return f"{ch.name} digeser ke kanan."
            if "depan" in low:
                ch.z += 1.5
                return f"{ch.name} maju ke depan."
            if "belakang" in low:
                ch.z -= 1.5
                return f"{ch.name} mundur ke belakang."

        # 7. Kamera
        if any(k in low for k in ["kamera", "zoom"]):
            if any(k in low for k in ["perbesar", "zoom in", "dekat"]):
                self.project.cam_zoom = min(3.0, self.project.cam_zoom * 1.25)
                return f"Kamera diperbesar (zoom {self.project.cam_zoom:.2f}x)."
            if any(k in low for k in ["perkecil", "zoom out", "jauh"]):
                self.project.cam_zoom = max(0.5, self.project.cam_zoom / 1.25)
                return f"Kamera diperkecil (zoom {self.project.cam_zoom:.2f}x)."
            if "putar" in low:
                self.project.cam_rot += 15.0
                return f"Kamera diputar ({self.project.cam_rot:.0f}°)."
            ch = self._find_character(low)
            if "ikuti" in low and ch:
                self.project.cam_follow = ch.name
                return f"Kamera mengikuti {ch.name}."
            return "Perintah kamera dikenali. Gunakan: perbesar kamera, perkecil kamera, putar kamera, kamera ikuti Koko."

        # 8. Durasi adegan
        if "durasi" in low or "adegan selama" in low:
            d = self._extract_duration(low, default=30.0)
            self.project.duration = d
            return f"Durasi adegan diatur menjadi {d:.1f} detik."

        return "Perintah belum dikenali. Contoh: 'Buat karakter kelinci bernama Koko', 'Warnai Koko oranye', 'Buat Koko berjalan selama lima detik'."

    def _find_character(self, low):
        for key, ch in self.project.characters.items():
            if key in low or ch.name.lower() in low:
                return ch
        return None

    def _extract_duration(self, low, default=3.0):
        m = re.search(r"(\d+(?:\.\d+)?)\s*detik", low)
        if m:
            return float(m.group(1))
        for word, val in NUM_MAP.items():
            if f"{word} detik" in low:
                return float(val)
        return default

    def _extract_number(self, low, default=1):
        m = re.search(r"\b(\d+)\b", low)
        if m:
            return int(m.group(1))
        for word, val in NUM_MAP.items():
            if re.search(rf"\b{word}\b", low):
                return val
        return default


# ============================================================
# 3. CANVAS PREVIEW 3D (KIVY OPENGL ES)
# ============================================================
class Preview3DWidget(Widget):
    def __init__(self, project: StudioProject, **kwargs):
        super().__init__(**kwargs)
        self.project = project
        self.current_time = 0.0
        self.playing = False
        self.bind(size=self._redraw, pos=self._redraw)

    def _project(self, x, y, z, cam_rot, zoom, follow_x):
        # Rotasi sumbu Y kamera
        rad = math.radians(cam_rot)
        rx = x * math.cos(rad) - z * math.sin(rad)
        rz = x * math.sin(rad) + z * math.cos(rad)

        cam_x = follow_x
        # Jarak kamera
        dist = 10.0 / max(0.4, zoom)
        if rz + dist <= 0.5:
            rz = -0.5 - dist * 0.1

        fov = 520.0
        sx = self.width * 0.5 + ((rx - cam_x) * fov / (rz + dist)) * (zoom * 0.65)
        sy = self.height * 0.42 - ((y - 1.2) * fov / (rz + dist)) * (zoom * 0.65)
        scale = fov / (rz + dist) * (zoom * 0.65)
        return sx, sy, scale

    def _redraw(self, *args):
        self.canvas.clear()
        if self.width < 10 or self.height < 10:
            return

        bg = self.project.background
        sky = (0.45, 0.75, 0.98) if bg != "ruangan" else (0.75, 0.82, 0.88)
        if bg == "pantai":
            sky = (0.35, 0.72, 0.95)

        with self.canvas:
            # Langit / Latar
            Color(*sky)
            Rectangle(pos=(0, 0), size=(self.width, self.height))

            # Matahari / lampu
            if bg != "ruangan":
                Color(1.0, 0.95, 0.55)
                Ellipse(pos=(self.width * 0.78, self.height * 0.80),
                        size=(dp(42), dp(42)))

            # Tanah / Lantai
            if bg == "pantai":
                Color(0.86, 0.78, 0.52)
            elif bg == "ruangan":
                Color(0.55, 0.42, 0.32)
            else:
                Color(0.32, 0.72, 0.30)
            ground_y = self.height * 0.28
            Rectangle(pos=(0, 0), size=(self.width, ground_y + dp(10)))

            # Grid perspektif sederhana
            Color(1, 1, 1, 0.18)
            for gx in range(-10, 11, 2):
                x1, y1, _ = self._project(gx, 0, -10, self.project.cam_rot,
                                          self.project.cam_zoom, self._cam_follow_x())
                x2, y2, _ = self._project(gx, 0, 10, self.project.cam_rot,
                                          self.project.cam_zoom, self._cam_follow_x())
                Line(points=[x1, y1, x2, y2], width=1)

            # Gambar objek lingkungan
            for obj in self.project.objects:
                self._draw_scene_object(obj)

            # Gambar semua karakter
            for ch in self.project.characters.values():
                if ch.visible:
                    self._draw_character(ch, self.current_time)

            # Info HUD
            Color(0, 0, 0, 0.35)
            RoundedRectangle(pos=(dp(8), self.height - dp(34)),
                             size=(dp(190), dp(26)), radius=[dp(6)])
            Color(1, 1, 1, 1)
            # Teks HUD ditangani label overlay di parent

    def _cam_follow_x(self):
        if self.project.cam_follow:
            ch = self.project.get_char(self.project.cam_follow)
            if ch:
                return ch.x
        return 0.0

    def _draw_scene_object(self, obj):
        sx, sy, sc = self._project(obj.x, obj.y, obj.z, self.project.cam_rot,
                                   self.project.cam_zoom, self._cam_follow_x())
        s = max(0.25, min(2.5, sc / 65.0)) * obj.scale
        if obj.obj_type == "pohon":
            with self.canvas:
                # Batang
                Color(0.45, 0.28, 0.15)
                Rectangle(pos=(sx - dp(6) * s, sy - dp(10) * s),
                          size=(dp(12) * s, dp(50) * s))
                # Daun
                Color(0.15, 0.65, 0.22)
                Ellipse(pos=(sx - dp(36) * s, sy + dp(20) * s),
                        size=(dp(72) * s, dp(65) * s))
                Color(0.22, 0.78, 0.28)
                Ellipse(pos=(sx - dp(24) * s, sy + dp(42) * s),
                        size=(dp(48) * s, dp(45) * s))
        elif obj.obj_type == "awan":
            with self.canvas:
                Color(1, 1, 1, 0.92)
                for ox, oy, rad in [(-26, 0, 22), (0, 10, 28), (28, 0, 22), (0, -5, 24)]:
                    Ellipse(pos=(sx + dp(ox) * s - dp(rad) * s / 2,
                                 sy + dp(oy) * s - dp(rad) * s / 2),
                            size=(dp(rad) * s, dp(rad) * s))
        elif obj.obj_type == "rumah":
            with self.canvas:
                # Dinding
                Color(0.92, 0.85, 0.65)
                Rectangle(pos=(sx - dp(40) * s, sy - dp(10) * s),
                          size=(dp(80) * s, dp(55) * s))
                # Atap
                Color(0.75, 0.22, 0.18)
                Line(points=[sx - dp(48) * s, sy + dp(45) * s,
                             sx, sy + dp(85) * s,
                             sx + dp(48) * s, sy + dp(45) * s,
                             sx - dp(48) * s, sy + dp(45) * s],
                     width=dp(2), close=True)
                # Pintu
                Color(0.4, 0.25, 0.15)
                Rectangle(pos=(sx - dp(10) * s, sy - dp(10) * s),
                          size=(dp(20) * s, dp(34) * s))
        elif obj.obj_type == "matahari":
            with self.canvas:
                Color(1.0, 0.85, 0.2)
                Ellipse(pos=(sx - dp(30) * s, sy - dp(30) * s),
                        size=(dp(60) * s, dp(60) * s))

    def _draw_character(self, ch: Character3D, t):
        track = self.project.timeline.get(ch.name)
        x = track.evaluate(t, "x", ch.x) if track else ch.x
        y = track.evaluate(t, "y", ch.y) if track else ch.y

        sx, sy, sc = self._project(x, y, ch.z, self.project.cam_rot,
                                   self.project.cam_zoom, self._cam_follow_x())
        s = max(0.35, min(2.4, sc / 65.0)) * ch.scale

        body_col = COLOR_MAP.get(ch.color, (0.95, 0.95, 0.95))
        cloth_col = COLOR_MAP.get(ch.cloth_color, (0.2, 0.45, 0.95))

        # Animasi prosedural
        phase = (t * 6.0)
        arm_angle = 0.0
        leg_offset = 0.0
        hop_y = 0.0
        head_tilt = 0.0

        if ch.action == "berjalan" or ch.action == "berlari":
            mult = 1.0 if ch.action == "berjalan" else 1.8
            leg_offset = math.sin(phase * mult) * 14.0 * s
            arm_angle = math.sin(phase * mult) * 20.0 * s
        elif ch.action == "melompat":
            hop_y = max(0.0, math.sin(t * math.pi)) * 38.0 * s
        elif ch.action == "menari":
            ch.rot_y = math.sin(phase * 0.8) * 25.0
            arm_angle = math.sin(phase * 1.5) * 45.0 * s
            leg_offset = math.cos(phase * 1.5) * 12.0 * s
        elif ch.action == "melambai":
            arm_angle = (math.sin(phase * 2.2) * 0.5 + 0.5) * 55.0 * s

        base_x = sx
        base_y = sy + hop_y

        with self.canvas:
            # Bayangan di tanah
            Color(0, 0, 0, 0.22)
            Ellipse(pos=(base_x - dp(24) * s, sy - dp(12) * s),
                    size=(dp(48) * s, dp(14) * s))

            # Kaki
            Color(*body_col)
            Rectangle(pos=(base_x - dp(15) * s + leg_offset, base_y - dp(4) * s),
                      size=(dp(11) * s, dp(24) * s))
            Rectangle(pos=(base_x + dp(4) * s - leg_offset, base_y - dp(4) * s),
                      size=(dp(11) * s, dp(24) * s))

            # Badan / Pakaian
            Color(*cloth_col)
            RoundedRectangle(pos=(base_x - dp(20) * s, base_y + dp(16) * s),
                             size=(dp(40) * s, dp(44) * s), radius=[dp(8) * s])

            # Tangan kiri & kanan
            Color(*body_col)
            # Tangan kiri
            Rectangle(pos=(base_x - dp(30) * s, base_y + dp(20) * s + arm_angle * 0.3),
                      size=(dp(10) * s, dp(30) * s))
            # Tangan kanan (mengangkat saat melambai)
            if ch.action == "melambai":
                Rectangle(pos=(base_x + dp(20) * s, base_y + dp(38) * s + arm_angle),
                          size=(dp(11) * s, dp(34) * s))
            else:
                Rectangle(pos=(base_x + dp(20) * s, base_y + dp(20) * s - arm_angle * 0.3),
                          size=(dp(10) * s, dp(30) * s))

            # Kepala
            head_r = dp(26) * s * ch.head_scale
            head_y = base_y + dp(72) * s
            Color(*body_col)
            Ellipse(pos=(base_x - head_r, head_y - head_r),
                    size=(head_r * 2, head_r * 2))

            # Telinga kelinci
            if ch.species == "kelinci":
                Color(*body_col)
                Ellipse(pos=(base_x - head_r * 0.55, head_y + head_r * 0.65),
                        size=(dp(11) * s, dp(34) * s))
                Ellipse(pos=(base_x + head_r * 0.15, head_y + head_r * 0.65),
                        size=(dp(11) * s, dp(34) * s))

            # Mata
            eye_y = head_y + dp(5) * s
            if ch.expression == "senang":
                Color(0.1, 0.1, 0.1)
                Line(circle=(base_x - dp(9) * s, eye_y, dp(4) * s), width=dp(1.5))
                Line(circle=(base_x + dp(9) * s, eye_y, dp(4) * s), width=dp(1.5))
            elif ch.expression == "sedih":
                Color(0.1, 0.1, 0.1)
                Ellipse(pos=(base_x - dp(12) * s, eye_y - dp(3) * s), size=(dp(6) * s, dp(6) * s))
                Ellipse(pos=(base_x + dp(6) * s, eye_y - dp(3) * s), size=(dp(6) * s, dp(6) * s))
                # Air mata
                Color(0.3, 0.6, 1.0)
                Ellipse(pos=(base_x - dp(12) * s, eye_y - dp(12) * s), size=(dp(4) * s, dp(7) * s))
            elif ch.expression == "terkejut":
                Color(1, 1, 1)
                Ellipse(pos=(base_x - dp(13) * s, eye_y - dp(5) * s), size=(dp(9) * s, dp(9) * s))
                Ellipse(pos=(base_x + dp(4) * s, eye_y - dp(5) * s), size=(dp(9) * s, dp(9) * s))
                Color(0.05, 0.05, 0.05)
                Ellipse(pos=(base_x - dp(11) * s, eye_y - dp(3) * s), size=(dp(4) * s, dp(4) * s))
                Ellipse(pos=(base_x + dp(6) * s, eye_y - dp(3) * s), size=(dp(4) * s, dp(4) * s))
            else:
                Color(0.08, 0.08, 0.08)
                Ellipse(pos=(base_x - dp(11) * s, eye_y - dp(3) * s), size=(dp(6) * s, dp(6) * s))
                Ellipse(pos=(base_x + dp(5) * s, eye_y - dp(3) * s), size=(dp(6) * s, dp(6) * s))

            # Mulut
            mouth_y = head_y - dp(10) * s
            if ch.expression == "senang":
                Color(0.75, 0.15, 0.15)
                Line(points=[base_x - dp(8) * s, mouth_y + dp(2) * s,
                             base_x, mouth_y - dp(6) * s,
                             base_x + dp(8) * s, mouth_y + dp(2) * s],
                     width=dp(1.8))
            elif ch.expression == "sedih":
                Color(0.6, 0.15, 0.15)
                Line(points=[base_x - dp(7) * s, mouth_y - dp(4) * s,
                             base_x, mouth_y + dp(1) * s,
                             base_x + dp(7) * s, mouth_y - dp(4) * s],
                     width=dp(1.8))
            elif ch.expression == "terkejut":
                Color(0.3, 0.05, 0.05)
                Ellipse(pos=(base_x - dp(6) * s, mouth_y - dp(7) * s),
                        size=(dp(12) * s, dp(13) * s))
            else:
                Color(0.2, 0.1, 0.1)
                Line(points=[base_x - dp(7) * s, mouth_y,
                             base_x + dp(7) * s, mouth_y], width=dp(1.6))


# ============================================================
# 4. APLIKASI UTAMA KIVY
# ============================================================
class CoColemonStudioRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.project = StudioProject("Proyek_Baru")
        self.engine = IndonesianCommandEngine(self.project)
        self.play_time = 0.0
        self.playing = False
        self.play_event = None

        self._build_header()
        self._build_preview()
        self._build_controls()
        self._build_command_panel()
        self._build_tools_row()

        self.play_event = Clock.schedule_interval(self._tick, 1.0 / 30.0)

    def _build_header(self):
        bar = BoxLayout(size_hint_y=None, height=dp(42), padding=[dp(8), dp(4)],
                        spacing=dp(6))
        with bar.canvas.before:
            Color(0.12, 0.16, 0.24, 1)
            Rectangle(pos=bar.pos, size=bar.size)
        bar.bind(pos=self._sync_bg, size=self._sync_bg)

        title = Label(text="[b]CoColemon 3D Studio[/b]", markup=True,
                      font_size=sp(15), color=(0.95, 0.97, 1, 1))
        btn_save = Button(text="Simpan", size_hint_x=None, width=dp(68),
                          font_size=sp(12), background_color=(0.18, 0.55, 0.32, 1))
        btn_save.bind(on_release=self.save_project)
        btn_load = Button(text="Muat", size_hint_x=None, width=dp(62),
                          font_size=sp(12), background_color=(0.25, 0.45, 0.75, 1))
        btn_load.bind(on_release=self.load_project)

        bar.add_widget(title)
        bar.add_widget(btn_save)
        bar.add_widget(btn_load)
        self.add_widget(bar)

    def _sync_bg(self, inst, val):
        inst.canvas.before.clear()
        with inst.canvas.before:
            Color(0.12, 0.16, 0.24, 1)
            Rectangle(pos=inst.pos, size=inst.size)

    def _build_preview(self):
        wrapper = FloatLayout(size_hint_y=0.52)
        self.preview = Preview3DWidget(self.project)
        wrapper.add_widget(self.preview)

        self.hud_label = Label(
            text="Waktu: 0.0s | Karakter: 0 | Latar: taman",
            size_hint=(None, None), size=(dp(300), dp(24)),
            pos_hint={"x": 0.02, "top": 0.98},
            font_size=sp(11), color=(1, 1, 1, 1)
        )
        wrapper.add_widget(self.hud_label)
        self.add_widget(wrapper)

    def _build_controls(self):
        row = BoxLayout(size_hint_y=None, height=dp(40), padding=[dp(6), dp(2)],
                        spacing=dp(6))
        with row.canvas.before:
            Color(0.16, 0.20, 0.28, 1)
            Rectangle(pos=row.pos, size=row.size)

        self.btn_play = Button(text="▶ Play", size_hint_x=None, width=dp(78),
                               font_size=sp(12), background_color=(0.15, 0.55, 0.45, 1))
        self.btn_play.bind(on_release=self.toggle_play)

        self.slider = Slider(min=0, max=30, value=0)
        self.slider.bind(value=self.on_slider)

        btn_export = Button(text="Ekspor", size_hint_x=None, width=dp(70),
                            font_size=sp(12), background_color=(0.75, 0.42, 0.12, 1))
        btn_export.bind(on_release=self.export_animation)

        row.add_widget(self.btn_play)
        row.add_widget(self.slider)
        row.add_widget(btn_export)
        self.add_widget(row)

    def _build_command_panel(self):
        panel = BoxLayout(orientation="vertical", size_hint_y=0.34,
                          padding=[dp(6), dp(4)], spacing=dp(4))
        with panel.canvas.before:
            Color(0.10, 0.12, 0.17, 1)
            Rectangle(pos=panel.pos, size=panel.size)
        panel.bind(pos=self._sync_bg, size=self._sync_bg)

        input_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(4))
        self.cmd_input = TextInput(
            hint_text="Contoh: Buat karakter kelinci bernama Koko",
            multiline=False, font_size=sp(13), padding=[dp(6), dp(8), dp(6), dp(8)]
        )
        self.cmd_input.bind(on_text_validate=self.run_command)
        btn_run = Button(text="Jalankan", size_hint_x=None, width=dp(82),
                         font_size=sp(12), background_color=(0.18, 0.52, 0.82, 1))
        btn_run.bind(on_release=self.run_command)
        input_row.add_widget(self.cmd_input)
        input_row.add_widget(btn_run)
        panel.add_widget(input_row)

        # Tombol cepat perintah
        quick = GridLayout(cols=2, spacing=dp(4), size_hint_y=None)
        quick.bind(minimum_height=quick.setter("height"))
        sv = ScrollView()
        presets = [
            ("Buat Koko (Kelinci)", "Buat karakter kelinci bernama Koko"),
            ("Warnai Oranye", "Warnai tubuh Koko oranye"),
            ("Berjalan 5s", "Buat Koko berjalan selama lima detik"),
            ("Melompat 3x", "Buat Koko melompat tiga kali"),
            ("Tersenyum", "Koko tersenyum"),
            ("Lambaikan Tangan", "Koko melambaikan tangan"),
            ("Latar Taman", "Buat latar taman"),
            ("Zoom Kamera", "Perbesar kamera"),
        ]
        for label, cmd in presets:
            b = Button(text=label, size_hint_y=None, height=dp(34),
                       font_size=sp(11), background_color=(0.22, 0.28, 0.40, 1))
            b.bind(on_release=lambda inst, c=cmd: self._send_preset(c))
            quick.add_widget(b)
        sv.add_widget(quick)
        panel.add_widget(sv)

        self.log_label = Label(
            text="Sistem siap. Ketik perintah bahasa Indonesia atau gunakan tombol cepat.",
            size_hint_y=None, height=dp(28), font_size=sp(11),
            color=(0.75, 0.92, 0.80, 1), halign="left", valign="middle"
        )
        self.log_label.bind(size=lambda s, v: setattr(s, "text_size", v))
        panel.add_widget(self.log_label)

        self.add_widget(panel)

    def _build_tools_row(self):
        row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(4),
                        padding=[dp(4), dp(2)])
        for txt, col, cb in [
            ("Reset", (0.55, 0.22, 0.22, 1), self.reset_project),
            ("Tambah Pohon", (0.20, 0.48, 0.24, 1), self.add_tree),
            ("Tambah Awan", (0.30, 0.42, 0.62, 1), self.add_cloud),
            ("Stop", (0.45, 0.35, 0.15, 1), self.stop_play),
        ]:
            b = Button(text=txt, font_size=sp(11), background_color=col)
            b.bind(on_release=cb)
            row.add_widget(b)
        self.add_widget(row)

    # --- Aksi tombol ---
    def _send_preset(self, cmd):
        self.cmd_input.text = cmd
        self.run_command(None)

    def run_command(self, instance):
        text = self.cmd_input.text.strip()
        if not text:
            return
        msg = self.engine.execute(text)
        self.log_label.text = msg
        self.cmd_input.text = ""
        self.slider.max = max(10.0, self.project.duration)
        self._refresh_hud()
        self.preview._redraw()

    def toggle_play(self, instance=None):
        self.playing = not self.playing
        self.btn_play.text = "⏸ Pause" if self.playing else "▶ Play"

    def stop_play(self, instance=None):
        self.playing = False
        self.play_time = 0.0
        self.slider.value = 0
        self.btn_play.text = "▶ Play"
        self._apply_time(0.0)

    def on_slider(self, instance, value):
        self.play_time = float(value)
        self._apply_time(self.play_time)

    def _tick(self, dt):
        if not self.playing:
            return
        self.play_time += dt
        if self.play_time >= self.project.duration:
            self.play_time = 0.0
        self.slider.max = max(10.0, self.project.duration)
        self.slider.value = min(self.play_time, self.slider.max)
        self._apply_time(self.play_time)

    def _apply_time(self, t):
        # Hitung ulang posisi/aksi karakter dari keyframe
        for ch in self.project.characters.values():
            tr = self.project.timeline.get(ch.name)
            if tr:
                ch.x = tr.evaluate(t, "x", ch.x)
                ch.y = tr.evaluate(t, "y", 0.0)
                act = tr.evaluate(t, "action", ch.action)
                if isinstance(act, str):
                    ch.action = act
        self.preview.current_time = t
        self._refresh_hud()
        self.preview._redraw()

    def _refresh_hud(self):
        self.hud_label.text = (
            f"Waktu: {self.play_time:.1f}s/{self.project.duration:.0f}s | "
            f"Karakter: {len(self.project.characters)} | Latar: {self.project.background}"
        )

    def add_tree(self, instance=None):
        idx = len(self.project.objects) + 1
        x = random.uniform(-6.0, 6.0)
        z = random.uniform(-4.0, 1.0)
        self.project.objects.append(
            SceneObject3D(f"pohon_{idx}", "pohon", x, 0, z, 1.2, "hijau")
        )
        self.log_label.text = f"Pohon baru ditambahkan di ({x:.1f}, {z:.1f})."
        self.preview._redraw()

    def add_cloud(self, instance=None):
        idx = len(self.project.objects) + 1
        x = random.uniform(-5.0, 5.0)
        self.project.objects.append(
            SceneObject3D(f"awan_{idx}", "awan", x, 4.2, -5.0, 1.3, "putih")
        )
        self.log_label.text = "Awan baru ditambahkan di langit."
        self.preview._redraw()

    def reset_project(self, instance=None):
        self.project = StudioProject("Proyek_Baru")
        self.engine = IndonesianCommandEngine(self.project)
        self.preview.project = self.project
        self.stop_play()
        self.log_label.text = "Proyek direset ke kondisi awal."
        self._refresh_hud()
        self.preview._redraw()

    # --- Simpan & Muat Proyek ---
    def _project_dir(self):
        base = App.get_running_app().user_data_dir
        pdir = os.path.join(base, "projects")
        os.makedirs(pdir, exist_ok=True)
        return pdir

    def save_project(self, instance=None):
        try:
            path = os.path.join(self._project_dir(), f"{self.project.name}.cc3d")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.project.to_dict(), f, indent=2)
            self.log_label.text = f"Proyek disimpan: {path}"
        except Exception as e:
            self.log_label.text = f"Gagal menyimpan: {e}"

    def load_project(self, instance=None):
        pdir = self._project_dir()
        files = [f for f in os.listdir(pdir) if f.endswith(".cc3d")]
        if not files:
            self.log_label.text = "Belum ada proyek tersimpan."
            return
        latest = sorted(files)[-1]
        try:
            path = os.path.join(pdir, latest)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.project = StudioProject.from_dict(data)
            self.engine = IndonesianCommandEngine(self.project)
            self.preview.project = self.project
            self.slider.max = max(10.0, self.project.duration)
            self.log_label.text = f"Proyek dimuat: {latest}"
            self._refresh_hud()
            self.preview._redraw()
        except Exception as e:
            self.log_label.text = f"Gagal memuat: {e}"

    # --- Ekspor Animasi (GIF/WebP + PNG frames) ---
    def export_animation(self, instance=None):
        if not HAS_PIL:
            self.log_label.text = "Pillow tidak tersedia untuk ekspor."
            return
        try:
            out_dir = os.path.join(App.get_running_app().user_data_dir, "exports")
            os.makedirs(out_dir, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            gif_path = os.path.join(out_dir, f"cocolemon_{stamp}.gif")

            W, H = 360, 240
            fps = 10
            duration_s = min(6.0, max(2.0, self.project.duration))
            frames = []
            steps = int(duration_s * fps)

            old_w, old_h = self.preview.size
            for i in range(steps):
                t = i / fps
                self._apply_time(t)
                img = self._render_pil_frame(W, H, t)
                frames.append(img)
            self.preview.size = (old_w, old_h)
            self._apply_time(0.0)

            frames[0].save(
                gif_path, save_all=True, append_images=frames[1:],
                duration=int(1000 / fps), loop=0
            )
            self.log_label.text = f"Ekspor berhasil: {gif_path}"
        except Exception as e:
            self.log_label.text = f"Gagal ekspor: {e}"

    def _render_pil_frame(self, W, H, t):
        bg = self.project.background
        sky = (115, 190, 250) if bg != "ruangan" else (190, 210, 225)
        if bg == "pantai":
            sky = (90, 185, 240)
        img = Image.new("RGB", (W, H), sky)
        dr = ImageDraw.Draw(img)

        # Matahari
        if bg != "ruangan":
            dr.ellipse([W * 0.75, H * 0.10, W * 0.85, H * 0.22], fill=(255, 240, 130))

        # Tanah
        ground_col = (220, 200, 130) if bg == "pantai" else (
            (140, 105, 80) if bg == "ruangan" else (80, 180, 75)
        )
        dr.rectangle([0, int(H * 0.68), W, H], fill=ground_col)

        def proj(x, y, z):
            zoom = self.project.cam_zoom
            rad = math.radians(self.project.cam_rot)
            rx = x * math.cos(rad) - z * math.sin(rad)
            rz = x * math.sin(rad) + z * math.cos(rad)
            dist = 10.0 / max(0.4, zoom)
            fov = 260.0
            sx = W * 0.5 + (rx * fov / (rz + dist)) * (zoom * 0.65)
            sy = H * 0.42 - ((y - 1.2) * fov / (rz + dist)) * (zoom * 0.65)
            sc = max(0.3, min(2.2, (fov / (rz + dist)) / 45.0))
            return sx, sy, sc

        for obj in self.project.objects:
            sx, sy, s = proj(obj.x, obj.y, obj.z)
            s *= obj.scale
            if obj.obj_type == "pohon":
                dr.rectangle([sx - 3 * s, sy - 25 * s, sx + 3 * s, sy + 4 * s], fill=(110, 70, 35))
                dr.ellipse([sx - 22 * s, sy - 55 * s, sx + 22 * s, sy - 15 * s], fill=(35, 165, 55))
            elif obj.obj_type == "awan":
                dr.ellipse([sx - 26 * s, sy - 10 * s, sx - 4 * s, sy + 8 * s], fill=(255, 255, 255))
                dr.ellipse([sx - 12 * s, sy - 18 * s, sx + 16 * s, sy + 8 * s], fill=(255, 255, 255))
            elif obj.obj_type == "rumah":
                dr.rectangle([sx - 24 * s, sy - 28 * s, sx + 24 * s, sy + 4 * s], fill=(235, 215, 165))
                dr.polygon([(sx - 30 * s, sy - 28 * s), (sx, sy - 55 * s), (sx + 30 * s, sy - 28 * s)], fill=(190, 55, 45))

        for ch in self.project.characters.values():
            tr = self.project.timeline.get(ch.name)
            x = tr.evaluate(t, "x", ch.x) if tr else ch.x
            y = tr.evaluate(t, "y", ch.y) if tr else ch.y
            sx, sy, s = proj(x, y, ch.z)
            s *= ch.scale
            body_rgb = tuple(int(c * 255) for c in COLOR_MAP.get(ch.color, (0.95, 0.95, 0.95)))
            cloth_rgb = tuple(int(c * 255) for c in COLOR_MAP.get(ch.cloth_color, (0.2, 0.45, 0.95)))

            # Kaki
            dr.rectangle([sx - 10 * s, sy - 2 * s, sx - 2 * s, sy + 14 * s], fill=body_rgb)
            dr.rectangle([sx + 2 * s, sy - 2 * s, sx + 10 * s, sy + 14 * s], fill=body_rgb)
            # Badan
            dr.rounded_rectangle([sx - 14 * s, sy + 10 * s, sx + 14 * s, sy + 40 * s], radius=5, fill=cloth_rgb)
            # Tangan
            dr.rectangle([sx - 21 * s, sy + 14 * s, sx - 14 * s, sy + 36 * s], fill=body_rgb)
            dr.rectangle([sx + 14 * s, sy + 14 * s, sx + 21 * s, sy + 36 * s], fill=body_rgb)
            # Kepala
            hr = 18 * s * ch.head_scale
            dr.ellipse([sx - hr, sy + 48 * s - hr, sx + hr, sy + 48 * s + hr], fill=body_rgb)
            # Mata
            dr.ellipse([sx - 8 * s, sy + 46 * s, sx - 4 * s, sy + 51 * s], fill=(20, 20, 20))
            dr.ellipse([sx + 4 * s, sy + 46 * s, sx + 8 * s, sy + 51 * s], fill=(20, 20, 20))
            # Mulut
            if ch.expression == "senang":
                dr.arc([sx - 8 * s, sy + 34 * s, sx + 8 * s, sy + 44 * s], 0, 180, fill=(180, 40, 40), width=2)
            elif ch.expression == "sedih":
                dr.arc([sx - 8 * s, sy + 38 * s, sx + 8 * s, sy + 48 * s], 180, 360, fill=(160, 40, 40), width=2)
            elif ch.expression == "terkejut":
                dr.ellipse([sx - 4 * s, sy + 35 * s, sx + 4 * s, sy + 43 * s], outline=(120, 20, 20), width=2)
            else:
                dr.line([sx - 6 * s, sy + 39 * s, sx + 6 * s, sy + 39 * s], fill=(80, 30, 30), width=2)

        return img


class CoColemonApp(App):
    def build(self):
        self.title = "CoColemon 3D Studio"
        Window.clearcolor = (0.08, 0.10, 0.14, 1)
        return CoColemonStudioRoot()


if __name__ == "__main__":
    CoColemonApp().run()
