import math
from kivy.graphics import Color, Ellipse, Rectangle, Line, RoundedRectangle
from kivy.metrics import dp
from engine.material import get_color


class Renderer:
    def __init__(self):
        self.origin_x = 0.0
        self.origin_y = 0.0
        self.width = 100.0
        self.height = 100.0

    def set_viewport(self, x, y, width, height):
        self.origin_x = x
        self.origin_y = y
        self.width = width
        self.height = height

    def project(self, x, y, z, cam):
        rad = math.radians(cam.rot_y)
        rx = x * math.cos(rad) - z * math.sin(rad)
        rz = x * math.sin(rad) + z * math.cos(rad)
        depth = rz + 10.0
        if depth < 0.5:
            depth = 0.5
        fov = cam.fov
        sx = self.origin_x + self.width * 0.5 + ((rx - cam.x) * fov / depth) * (cam.zoom * 0.65)
        sy = self.origin_y + self.height * 0.58 - ((y - cam.y) * fov / depth) * (cam.zoom * 0.65)
        scale = (fov / depth) * (cam.zoom * 0.65) / 65.0
        return sx, sy, max(0.25, min(2.5, scale))

    def render_scene(self, canvas, scene, timeline, camera, lighting, current_time):
        if self.width < 10 or self.height < 10:
            return
        with canvas:
            Color(*lighting.sky_color)
            Rectangle(pos=(self.origin_x, self.origin_y), size=(self.width, self.height))
            if lighting.sun_enabled and scene.background != "ruangan":
                Color(*lighting.sun_color)
                Ellipse(
                    pos=(self.origin_x + self.width * 0.78, self.origin_y + self.height * 0.80),
                    size=(dp(42), dp(42)),
                )
            if scene.background == "pantai":
                ground = (0.86, 0.78, 0.52)
            elif scene.background == "ruangan":
                ground = (0.55, 0.42, 0.32)
            else:
                ground = lighting.ground_color
            Color(*ground)
            gy = self.origin_y + self.height * 0.28
            Rectangle(pos=(self.origin_x, self.origin_y), size=(self.width, gy - self.origin_y + dp(10)))
            Color(1, 1, 1, 0.15)
            for gx in range(-10, 11, 2):
                x1, y1, _ = self.project(gx, 0, -10, camera)
                x2, y2, _ = self.project(gx, 0, 10, camera)
                Line(points=[x1, y1, x2, y2], width=1)
            for obj in scene.objects:
                if obj.visible:
                    self._draw_object(obj, camera)
            for ch in scene.characters.values():
                if ch.visible:
                    self._draw_character(ch, timeline, camera, current_time)

    def _draw_object(self, obj, camera):
        sx, sy, s = self.project(obj.x, obj.y, obj.z, camera)
        s *= obj.scale
        if obj.obj_type == "pohon":
            Color(0.45, 0.28, 0.15)
            Rectangle(pos=(sx - dp(6) * s, sy - dp(10) * s), size=(dp(12) * s, dp(50) * s))
            Color(0.15, 0.65, 0.22)
            Ellipse(pos=(sx - dp(36) * s, sy + dp(20) * s), size=(dp(72) * s, dp(65) * s))
            Color(0.22, 0.78, 0.28)
            Ellipse(pos=(sx - dp(24) * s, sy + dp(42) * s), size=(dp(48) * s, dp(45) * s))
        elif obj.obj_type == "awan":
            Color(1, 1, 1, 0.92)
            for ox, oy, rad in [(-26, 0, 22), (0, 10, 28), (28, 0, 22), (0, -5, 24)]:
                Ellipse(
                    pos=(sx + dp(ox) * s - dp(rad) * s / 2, sy + dp(oy) * s - dp(rad) * s / 2),
                    size=(dp(rad) * s, dp(rad) * s),
                )
        elif obj.obj_type == "rumah":
            Color(0.92, 0.85, 0.65)
            Rectangle(pos=(sx - dp(40) * s, sy - dp(10) * s), size=(dp(80) * s, dp(55) * s))
            Color(0.75, 0.22, 0.18)
            Line(
                points=[
                    sx - dp(48) * s, sy + dp(45) * s,
                    sx, sy + dp(85) * s,
                    sx + dp(48) * s, sy + dp(45) * s,
                    sx - dp(48) * s, sy + dp(45) * s,
                ],
                width=dp(2),
                close=True,
            )
            Color(0.4, 0.25, 0.15)
            Rectangle(pos=(sx - dp(10) * s, sy - dp(10) * s), size=(dp(20) * s, dp(34) * s))
        elif obj.obj_type == "matahari":
            Color(1.0, 0.85, 0.2)
            Ellipse(pos=(sx - dp(30) * s, sy - dp(30) * s), size=(dp(60) * s, dp(60) * s))
        elif obj.obj_type == "kotak":
            Color(*get_color(obj.color))
            Rectangle(pos=(sx - dp(25) * s, sy - dp(25) * s), size=(dp(50) * s, dp(50) * s))
        elif obj.obj_type == "bola":
            Color(*get_color(obj.color))
            Ellipse(pos=(sx - dp(25) * s, sy - dp(25) * s), size=(dp(50) * s, dp(50) * s))

    def _draw_character(self, ch, timeline, camera, t):
        name = ch.name
        x = timeline.evaluate(name, t, "x", ch.x)
        y = timeline.evaluate(name, t, "y", ch.y)
        sx, sy, s = self.project(x, y, ch.z, camera)
        s *= ch.scale
        body_col = get_color(ch.color, (0.95, 0.95, 0.95))
        cloth_col = get_color(ch.cloth_color, (0.2, 0.45, 0.95))
        phase = t * 6.0
        arm_angle = 0.0
        leg_offset = 0.0
        hop_y = 0.0
        action = timeline.evaluate(name, t, "action", ch.action)
        if action in ("berjalan", "berlari"):
            mult = 1.0 if action == "berjalan" else 1.8
            leg_offset = math.sin(phase * mult) * 14.0 * s
            arm_angle = math.sin(phase * mult) * 20.0 * s
        elif action == "melompat":
            hop_y = max(0.0, math.sin(t * math.pi)) * 38.0 * s
        elif action == "menari":
            arm_angle = math.sin(phase * 1.5) * 45.0 * s
            leg_offset = math.cos(phase * 1.5) * 12.0 * s
        elif action == "melambai":
            arm_angle = (math.sin(phase * 2.2) * 0.5 + 0.5) * 55.0 * s
        base_x = sx
        base_y = sy + hop_y
        Color(0, 0, 0, 0.22)
        Ellipse(pos=(base_x - dp(24) * s, sy - dp(12) * s), size=(dp(48) * s, dp(14) * s))
        Color(*body_col)
        Rectangle(pos=(base_x - dp(15) * s + leg_offset, base_y - dp(4) * s), size=(dp(11) * s, dp(24) * s))
        Rectangle(pos=(base_x + dp(4) * s - leg_offset, base_y - dp(4) * s), size=(dp(11) * s, dp(24) * s))
        Color(*cloth_col)
        RoundedRectangle(pos=(base_x - dp(20) * s, base_y + dp(16) * s), size=(dp(40) * s, dp(44) * s), radius=[dp(8) * s])
        Color(*body_col)
        Rectangle(pos=(base_x - dp(30) * s, base_y + dp(20) * s + arm_angle * 0.3), size=(dp(10) * s, dp(30) * s))
        if action == "melambai":
            Rectangle(pos=(base_x + dp(20) * s, base_y + dp(38) * s + arm_angle), size=(dp(11) * s, dp(34) * s))
        else:
            Rectangle(pos=(base_x + dp(20) * s, base_y + dp(20) * s - arm_angle * 0.3), size=(dp(10) * s, dp(30) * s))
        head_r = dp(26) * s * ch.head_scale
        head_y = base_y + dp(72) * s
        Color(*body_col)
        Ellipse(pos=(base_x - head_r, head_y - head_r), size=(head_r * 2, head_r * 2))
        if ch.species == "kelinci":
            Ellipse(pos=(base_x - head_r * 0.55, head_y + head_r * 0.65), size=(dp(11) * s, dp(34) * s))
            Ellipse(pos=(base_x + head_r * 0.15, head_y + head_r * 0.65), size=(dp(11) * s, dp(34) * s))
        eye_y = head_y + dp(5) * s
        exp = timeline.evaluate(name, t, "expression", ch.expression)
        if exp == "senang":
            Color(0.1, 0.1, 0.1)
            Line(circle=(base_x - dp(9) * s, eye_y, dp(4) * s), width=dp(1.5))
            Line(circle=(base_x + dp(9) * s, eye_y, dp(4) * s), width=dp(1.5))
        elif exp == "sedih":
            Color(0.1, 0.1, 0.1)
            Ellipse(pos=(base_x - dp(12) * s, eye_y - dp(3) * s), size=(dp(6) * s, dp(6) * s))
            Ellipse(pos=(base_x + dp(6) * s, eye_y - dp(3) * s), size=(dp(6) * s, dp(6) * s))
            Color(0.3, 0.6, 1.0)
            Ellipse(pos=(base_x - dp(12) * s, eye_y - dp(12) * s), size=(dp(4) * s, dp(7) * s))
        elif exp == "terkejut":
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
        mouth_y = head_y - dp(10) * s
        if exp == "senang":
            Color(0.75, 0.15, 0.15)
            Line(
                points=[
                    base_x - dp(8) * s, mouth_y + dp(2) * s,
                    base_x, mouth_y - dp(6) * s,
                    base_x + dp(8) * s, mouth_y + dp(2) * s,
                ],
                width=dp(1.8),
            )
        elif exp == "sedih":
            Color(0.6, 0.15, 0.15)
            Line(
                points=[
                    base_x - dp(7) * s, mouth_y - dp(4) * s,
                    base_x, mouth_y + dp(1) * s,
                    base_x + dp(7) * s, mouth_y - dp(4) * s,
                ],
                width=dp(1.8),
            )
        elif exp == "terkejut":
            Color(0.3, 0.05, 0.05)
            Ellipse(pos=(base_x - dp(6) * s, mouth_y - dp(7) * s), size=(dp(12) * s, dp(13) * s))
        else:
            Color(0.2, 0.1, 0.1)
            Line(points=[base_x - dp(7) * s, mouth_y, base_x + dp(7) * s, mouth_y], width=dp(1.6))
