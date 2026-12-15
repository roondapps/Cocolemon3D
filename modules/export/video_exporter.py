import os
import math
from datetime import datetime
from core.logger import log
from engine.material import to_rgb255


def export_gif(project, user_data_dir=None, width=360, height=240, fps=10, max_seconds=6.0):
    try:
        from PIL import Image, ImageDraw  # noqa: F401
    except Exception as e:
        return "Pillow tidak tersedia: %s" % e

    if not user_data_dir:
        try:
            from kivy.app import App
            app = App.get_running_app()
            if app is not None:
                user_data_dir = app.user_data_dir
        except Exception:
            pass
    if not user_data_dir:
        user_data_dir = "."

    try:
        out_dir = os.path.join(user_data_dir, "exports")
        os.makedirs(out_dir, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        gif_path = os.path.join(out_dir, "cocolemon_%s.gif" % stamp)
        duration = min(max_seconds, max(2.0, project.timeline.duration))
        steps = int(duration * fps)
        frames = []
        for i in range(steps):
            t = i / float(fps)
            frames.append(_render_frame(project, t, width, height))
        if not frames:
            return "Tidak ada frame."
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=int(1000 / fps),
            loop=0,
        )
        return "Ekspor GIF berhasil: %s" % gif_path
    except Exception as e:
        log.error("export_gif: %s" % e)
        return "Gagal ekspor: %s" % e


def _render_frame(project, t, W, H):
    from PIL import Image, ImageDraw
    scene = project.scene
    cam = project.camera
    light = project.lighting
    tl = project.timeline
    sky = tuple(int(c * 255) for c in light.sky_color)
    img = Image.new("RGB", (W, H), sky)
    dr = ImageDraw.Draw(img)
    if light.sun_enabled and scene.background != "ruangan":
        sun = tuple(int(c * 255) for c in light.sun_color)
        dr.ellipse([W * 0.75, H * 0.10, W * 0.85, H * 0.22], fill=sun)
    if scene.background == "pantai":
        gc = (220, 200, 130)
    elif scene.background == "ruangan":
        gc = (140, 105, 80)
    else:
        gc = tuple(int(c * 255) for c in light.ground_color)
    dr.rectangle([0, int(H * 0.68), W, H], fill=gc)

    def proj(x, y, z):
        rad = math.radians(cam.rot_y)
        rx = x * math.cos(rad) - z * math.sin(rad)
        rz = x * math.sin(rad) + z * math.cos(rad)
        depth = rz + 10.0
        if depth < 0.5:
            depth = 0.5
        fov = 260.0
        sx = W * 0.5 + (rx * fov / depth) * (cam.zoom * 0.65)
        sy = H * 0.42 - ((y - 1.2) * fov / depth) * (cam.zoom * 0.65)
        sc = max(0.3, min(2.2, (fov / depth) / 45.0)) * cam.zoom
        return sx, sy, sc

    for obj in scene.objects:
        if not obj.visible:
            continue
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
            dr.polygon(
                [(sx - 30 * s, sy - 28 * s), (sx, sy - 55 * s), (sx + 30 * s, sy - 28 * s)],
                fill=(190, 55, 45),
            )

    for ch in scene.characters.values():
        if not ch.visible:
            continue
        x = tl.evaluate(ch.name, t, "x", ch.x)
        y = tl.evaluate(ch.name, t, "y", ch.y)
        sx, sy, s = proj(x, y, ch.z)
        s *= ch.scale
        body = to_rgb255(ch.color)
        cloth = to_rgb255(ch.cloth_color)
        dr.rectangle([sx - 10 * s, sy - 2 * s, sx - 2 * s, sy + 14 * s], fill=body)
        dr.rectangle([sx + 2 * s, sy - 2 * s, sx + 10 * s, sy + 14 * s], fill=body)
        dr.rounded_rectangle([sx - 14 * s, sy + 10 * s, sx + 14 * s, sy + 40 * s], radius=5, fill=cloth)
        dr.rectangle([sx - 21 * s, sy + 14 * s, sx - 14 * s, sy + 36 * s], fill=body)
        dr.rectangle([sx + 14 * s, sy + 14 * s, sx + 21 * s, sy + 36 * s], fill=body)
        hr = 18 * s * ch.head_scale
        dr.ellipse([sx - hr, sy + 48 * s - hr, sx + hr, sy + 48 * s + hr], fill=body)
        dr.ellipse([sx - 8 * s, sy + 46 * s, sx - 4 * s, sy + 51 * s], fill=(20, 20, 20))
        dr.ellipse([sx + 4 * s, sy + 46 * s, sx + 8 * s, sy + 51 * s], fill=(20, 20, 20))
        exp = tl.evaluate(ch.name, t, "expression", ch.expression)
        if exp == "senang":
            dr.arc([sx - 8 * s, sy + 34 * s, sx + 8 * s, sy + 44 * s], 0, 180, fill=(180, 40, 40), width=2)
        elif exp == "sedih":
            dr.arc([sx - 8 * s, sy + 38 * s, sx + 8 * s, sy + 48 * s], 180, 360, fill=(160, 40, 40), width=2)
        elif exp == "terkejut":
            dr.ellipse([sx - 4 * s, sy + 35 * s, sx + 4 * s, sy + 43 * s], outline=(120, 20, 20), width=2)
        else:
            dr.line([sx - 6 * s, sy + 39 * s, sx + 6 * s, sy + 39 * s], fill=(80, 30, 30), width=2)
    return img
