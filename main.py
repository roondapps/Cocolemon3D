import os
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.metrics import dp, sp

from core.logger import get_logger
from core.project_manager import project
from core.dispatcher import dispatcher
from core.event_system import events
from interface.viewport import ViewportWidget
from interface.timeline_ui import TimelineControls
from interface.editor import CommandPanel
from interface.dashboard import HeaderBar

log = get_logger("main")


class CoColemonRoot(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        Window.clearcolor = (0.08, 0.10, 0.14, 1)
        self.current_time = 0.0
        self.playing = False

        self.add_widget(HeaderBar(on_save=self._on_save, on_load=self._on_load))

        self.viewport = ViewportWidget(size_hint_y=0.52)
        self.add_widget(self.viewport)

        self.hud = Label(
            text="Waktu: 0.0s | Karakter: 0 | Latar: taman",
            size_hint_y=None, height=dp(22),
            font_size=sp(11), color=(1, 1, 1, 1),
        )
        self.add_widget(self.hud)

        self.timeline_ui = TimelineControls(
            on_play_toggle=self._toggle_play,
            on_time_change=self._on_slider,
            on_export=self._on_export,
        )
        self.add_widget(self.timeline_ui)

        self.cmd_panel = CommandPanel(on_command=self._on_command)
        self.add_widget(self.cmd_panel)

        tools = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(4),
                          padding=[dp(4), dp(2)])
        for txt, col, cb in [
            ("Reset", (0.55, 0.22, 0.22, 1), self._on_reset),
            ("+ Pohon", (0.20, 0.48, 0.24, 1), self._add_tree),
            ("+ Awan", (0.30, 0.42, 0.62, 1), self._add_cloud),
            ("Stop", (0.45, 0.35, 0.15, 1), self._on_stop),
        ]:
            b = Button(text=txt, font_size=sp(11), background_color=col)
            b.bind(on_release=cb)
            tools.add_widget(b)
        self.add_widget(tools)

        events.on("scene_changed", self._on_scene_changed)
        events.on("project_reset", self._on_project_reset)
        Clock.schedule_interval(self._tick, 1.0 / 30.0)
        self._refresh_hud()
        self.viewport.redraw()

    def _on_command(self, text):
        try:
            msg = dispatcher.handle(text)
            self.cmd_panel.set_log(msg)
            self.timeline_ui.set_max(project.timeline.duration)
            self._refresh_hud()
            self.viewport.redraw()
            return msg
        except Exception as e:
            log.error("command error: %s" % e)
            msg = "Kesalahan: %s" % e
            self.cmd_panel.set_log(msg)
            return msg

    def _toggle_play(self, *args):
        self.playing = not self.playing
        self.timeline_ui.set_playing(self.playing)

    def _on_stop(self, *args):
        self.playing = False
        self.current_time = 0.0
        self.timeline_ui.set_playing(False)
        self.timeline_ui.slider.value = 0
        self._apply_time(0.0)

    def _on_slider(self, instance, value):
        self.current_time = float(value)
        self._apply_time(self.current_time)

    def _tick(self, dt):
        if not self.playing:
            return
        self.current_time += dt
        if self.current_time >= project.timeline.duration:
            self.current_time = 0.0
        self.timeline_ui.set_max(project.timeline.duration)
        try:
            self.timeline_ui.slider.value = min(self.current_time, self.timeline_ui.slider.max)
        except Exception:
            pass
        self._apply_time(self.current_time)

    def _apply_time(self, t):
        self.viewport.set_time(t)
        self.viewport.redraw()
        self._refresh_hud()

    def _refresh_hud(self):
        self.hud.text = "Waktu: %.1fs/%.0fs | Karakter: %d | Latar: %s" % (
            self.current_time, project.timeline.duration,
            len(project.scene.characters), project.scene.background,
        )

    def _on_scene_changed(self, *args):
        self._refresh_hud()
        self.viewport.redraw()

    def _on_project_reset(self, *args):
        self.current_time = 0.0
        self.playing = False
        self.timeline_ui.set_playing(False)
        self._refresh_hud()
        self.viewport.redraw()

    def _on_save(self, *args):
        msg = dispatcher.handle("simpan proyek")
        self.cmd_panel.set_log(msg)

    def _on_load(self, *args):
        msg = dispatcher.handle("muat proyek")
        self.cmd_panel.set_log(msg)
        self._refresh_hud()
        self.viewport.redraw()

    def _on_export(self, *args):
        self.cmd_panel.set_log("Memulai ekspor GIF...")
        Clock.schedule_once(lambda dt: self._run_export(), 0.1)

    def _run_export(self):
        try:
            msg = dispatcher.handle("ekspor")
        except Exception as e:
            msg = "Ekspor gagal: %s" % e
        self.cmd_panel.set_log(msg)

    def _on_reset(self, *args):
        project.reset()
        events.emit("project_reset")
        self.cmd_panel.set_log("Proyek direset.")

    def _add_tree(self, *args):
        from engine.scene import SceneObject
        import random
        idx = len(project.scene.objects) + 1
        x = random.uniform(-6, 6)
        z = random.uniform(-4, 1)
        project.scene.objects.append(
            SceneObject("pohon_%d" % idx, "pohon", x, 0, z, 1.2, "hijau")
        )
        events.emit("scene_changed")
        self.cmd_panel.set_log("Pohon ditambahkan.")

    def _add_cloud(self, *args):
        from engine.scene import SceneObject
        import random
        idx = len(project.scene.objects) + 1
        x = random.uniform(-5, 5)
        project.scene.objects.append(
            SceneObject("awan_%d" % idx, "awan", x, 4.2, -5.0, 1.3, "putih")
        )
        events.emit("scene_changed")
        self.cmd_panel.set_log("Awan ditambahkan.")


class CoColemonApp(App):
    def build(self):
        self.title = "CoColemon 3D Studio"
        return CoColemonRoot()

    def on_start(self):
        try:
            l = get_logger("main", user_data_dir=self.user_data_dir)
            l.info("App started. user_data_dir=%s" % self.user_data_dir)
        except Exception:
            pass


if __name__ == "__main__":
    CoColemonApp().run()
