from core.logger import log
from core.command_parser import parser
from core.project_manager import project
from core.event_system import events
from modules.character.creator import create_character
from modules.character.rigging import rig_character, pose_bone


class Dispatcher:
    def __init__(self):
        self.history = []

    def handle(self, text):
        self.history.append(text)
        result = parser.parse(text)
        if result["status"] != "success":
            return result["message"]
        intent = result["intent"]
        ent = result["entities"]
        low = result["original_text"].lower()
        try:
            handler = getattr(self, "_intent_" + intent.lower(), None)
            if handler:
                return handler(ent, low, result["original_text"])
            return "Intent '" + intent + "' belum punya handler."
        except Exception as e:
            log.error("Dispatcher error: %s" % e)
            return "Kesalahan saat menjalankan perintah: %s" % e

    def _find_char(self, low, ent):
        if ent.get("names"):
            ch = project.scene.get_char(ent["names"][0])
            if ch:
                return ch
        for name, ch in project.scene.characters.items():
            if name in low:
                return ch
        chars = project.scene.all_characters()
        return chars[0] if chars else None

    def _intent_new_project(self, ent, low, raw):
        project.reset(name="Proyek_Baru")
        events.emit("project_reset")
        return "Proyek baru dibuat."

    def _intent_create_character(self, ent, low, raw):
        species = ent["species"][0] if ent["species"] else "kelinci"
        name = ent["names"][0] if ent["names"] else species.capitalize() + "_" + str(len(project.scene.characters) + 1)
        color = ent["colors"][0] if ent["colors"] else "putih"
        ch = create_character(name, species, color, "biru")
        rig_character(ch)
        project.scene.add_character(ch)
        events.emit("scene_changed")
        return "Karakter '%s' (%s, %s) dibuat dan dirigging." % (name, species, color)

    def _intent_set_color(self, ent, low, raw):
        if not ent["colors"]:
            return "Warna tidak dikenali."
        color = ent["colors"][0]
        ch = self._find_char(low, ent)
        if not ch:
            return "Belum ada karakter."
        ch.color = color
        events.emit("scene_changed")
        return "%s diwarnai %s." % (ch.name, color)

    def _intent_set_cloth_color(self, ent, low, raw):
        if not ent["colors"]:
            return "Warna pakaian tidak disebutkan."
        color = ent["colors"][0]
        ch = self._find_char(low, ent)
        if not ch:
            return "Belum ada karakter."
        ch.cloth_color = color
        events.emit("scene_changed")
        return "Pakaian %s menjadi %s." % (ch.name, color)

    def _intent_set_background(self, ent, low, raw):
        bg = "taman"
        for b in ["taman", "ruangan", "langit", "pantai"]:
            if b in low:
                bg = b
                break
        project.scene.reset_environment(bg)
        events.emit("scene_changed")
        return "Latar diubah menjadi %s." % bg

    def _intent_set_expression(self, ent, low, raw):
        ch = self._find_char(low, ent)
        if not ch:
            return "Belum ada karakter."
        if "sedih" in low or "menangis" in low:
            ch.expression = "sedih"
        elif "terkejut" in low or "kaget" in low:
            ch.expression = "terkejut"
        else:
            ch.expression = "senang"
        events.emit("scene_changed")
        return "Ekspresi %s menjadi %s." % (ch.name, ch.expression)

    def _intent_animate(self, ent, low, raw):
        ch = self._find_char(low, ent)
        if not ch:
            return "Belum ada karakter untuk dianimasikan."
        action = None
        for a in ["berjalan", "berlari", "melompat", "menari", "melambai"]:
            if a in low:
                action = a
                break
        if not action:
            return "Aksi tidak dikenali."
        duration = 3.0
        if ent["numbers"]:
            try:
                duration = float(ent["numbers"][0])
            except Exception:
                pass
        elif ent["durations"]:
            duration = float(ent["durations"][0])
        repeat = 1
        if "kali" in low and ent["numbers"]:
            try:
                repeat = int(float(ent["numbers"][0]))
            except Exception:
                pass
        t_start = 0.0
        if ch.name in project.timeline.tracks and project.timeline.tracks[ch.name].keys:
            t_start = max(k.t for k in project.timeline.tracks[ch.name].keys)
        start_x = project.timeline.evaluate(ch.name, t_start, "x", ch.x)
        if action == "berjalan":
            project.timeline.add_keyframe(ch.name, t_start, "action", "berjalan")
            project.timeline.add_keyframe(ch.name, t_start, "x", start_x)
            project.timeline.add_keyframe(ch.name, t_start + duration, "x", start_x + 2.5 * (duration / 3.0))
            project.timeline.add_keyframe(ch.name, t_start + duration, "action", "diam")
        elif action == "berlari":
            project.timeline.add_keyframe(ch.name, t_start, "action", "berlari")
            project.timeline.add_keyframe(ch.name, t_start, "x", start_x)
            project.timeline.add_keyframe(ch.name, t_start + duration, "x", start_x + 5.0 * (duration / 3.0))
            project.timeline.add_keyframe(ch.name, t_start + duration, "action", "diam")
        elif action == "melompat":
            project.timeline.add_keyframe(ch.name, t_start, "action", "melompat")
            for i in range(repeat):
                t0 = t_start + i * 1.0
                project.timeline.add_keyframe(ch.name, t0, "y", 0.0)
                project.timeline.add_keyframe(ch.name, t0 + 0.5, "y", 1.4)
                project.timeline.add_keyframe(ch.name, t0 + 1.0, "y", 0.0)
            project.timeline.add_keyframe(ch.name, t_start + repeat, "action", "diam")
        elif action == "menari":
            project.timeline.add_keyframe(ch.name, t_start, "action", "menari")
            project.timeline.add_keyframe(ch.name, t_start + duration, "action", "diam")
        elif action == "melambai":
            project.timeline.add_keyframe(ch.name, t_start, "action", "melambai")
            project.timeline.add_keyframe(ch.name, t_start + duration, "action", "diam")
        project.timeline.duration = max(project.timeline.duration, t_start + duration + 2.0)
        events.emit("scene_changed")
        return "%s akan %s selama %.1fs mulai t=%.1fs." % (ch.name, action, duration, t_start)

    def _intent_move_character(self, ent, low, raw):
        ch = self._find_char(low, ent)
        if not ch:
            return "Belum ada karakter."
        if "tengah" in low:
            ch.x = 0.0
            events.emit("scene_changed")
            return "%s ke tengah." % ch.name
        if "kiri" in low:
            ch.x -= 2.0
            events.emit("scene_changed")
            return "%s ke kiri." % ch.name
        if "kanan" in low:
            ch.x += 2.0
            events.emit("scene_changed")
            return "%s ke kanan." % ch.name
        if "depan" in low:
            ch.z += 1.5
            events.emit("scene_changed")
            return "%s maju." % ch.name
        if "belakang" in low:
            ch.z -= 1.5
            events.emit("scene_changed")
            return "%s mundur." % ch.name
        return "Arah tidak dikenali."

    def _intent_camera(self, ent, low, raw):
        cam = project.camera
        if any(k in low for k in ["perbesar", "zoom in", "dekat"]):
            cam.zoom = min(3.0, cam.zoom * 1.25)
            events.emit("scene_changed")
            return "Kamera zoom %.2fx." % cam.zoom
        if any(k in low for k in ["perkecil", "zoom out", "jauh"]):
            cam.zoom = max(0.5, cam.zoom / 1.25)
            events.emit("scene_changed")
            return "Kamera zoom %.2fx." % cam.zoom
        if "putar" in low:
            cam.rot_y += 15.0
            events.emit("scene_changed")
            return "Kamera diputar %.0f." % cam.rot_y
        if "ikuti" in low:
            ch = self._find_char(low, ent)
            if ch:
                cam.follow(ch.name)
                return "Kamera ikuti %s." % ch.name
        if "reset" in low:
            cam.reset()
            events.emit("scene_changed")
            return "Kamera direset."
        return "Perintah kamera diproses."

    def _intent_set_duration(self, ent, low, raw):
        d = 30.0
        if ent["numbers"]:
            try:
                d = float(ent["numbers"][0])
            except Exception:
                pass
        elif ent["durations"]:
            d = float(ent["durations"][0])
        project.timeline.duration = d
        return "Durasi: %.1fs." % d

    def _intent_save_project(self, ent, low, raw):
        from storage.project_storage import save_project as do_save
        result = do_save(project)
        events.emit("project_saved")
        return result

    def _intent_load_project(self, ent, low, raw):
        from storage.project_storage import load_latest_project
        loaded = load_latest_project()
        if loaded:
            project.__dict__.update(loaded.__dict__)
            events.emit("project_reset")
            return "Proyek dimuat."
        return "Belum ada proyek tersimpan."

    def _intent_render(self, ent, low, raw):
        from modules.export.video_exporter import export_gif
        return export_gif(project)

    def _intent_time_of_day(self, ent, low, raw):
        if "malam" in low:
            project.lighting.set_time_of_day("malam")
            events.emit("scene_changed")
            return "Suasana: malam."
        if "senja" in low:
            project.lighting.set_time_of_day("senja")
            events.emit("scene_changed")
            return "Suasana: senja."
        project.lighting.set_time_of_day("siang")
        events.emit("scene_changed")
        return "Suasana: siang."

    def _intent_move_bone(self, ent, low, raw):
        ch = self._find_char(low, ent)
        if not ch:
            return "Belum ada karakter."
        if not getattr(ch, "skeleton", None):
            rig_character(ch)
        if "tangan" in low:
            bone = "arm_r" if "kanan" in low else "arm_l"
            if "atas" in low:
                pose_bone(ch, bone, rot_z=45)
            elif "bawah" in low:
                pose_bone(ch, bone, rot_z=-45)
            else:
                pose_bone(ch, bone, rot_z=30)
            events.emit("scene_changed")
            return "Tangan %s diatur." % ch.name
        if "kepala" in low:
            if "kanan" in low:
                pose_bone(ch, "head", rot_y=30)
            elif "kiri" in low:
                pose_bone(ch, "head", rot_y=-30)
            else:
                pose_bone(ch, "head", rot_x=20)
            events.emit("scene_changed")
            return "Kepala %s diatur." % ch.name
        if "kaki" in low:
            bone = "leg_r" if "kanan" in low else "leg_l"
            pose_bone(ch, bone, rot_x=30)
            events.emit("scene_changed")
            return "Kaki %s diatur." % ch.name
        return "Bagian tubuh tidak dikenali."


dispatcher = Dispatcher()
