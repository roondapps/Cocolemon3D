from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle
from core.project_manager import project
from core.event_system import events
from engine.renderer import Renderer


class ViewportWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.renderer = Renderer()
        self.current_time = 0.0
        self.bind(size=self._on_resize, pos=self._on_resize)
        events.on("scene_changed", self._on_scene_changed)

    def _on_resize(self, *args):
        self.redraw()

    def _on_scene_changed(self, *args):
        self.redraw()

    def set_time(self, t):
        self.current_time = t

    def redraw(self):
        self.canvas.clear()
        if self.width < 10 or self.height < 10:
            return
        self.renderer.set_viewport(self.x, self.y, self.width, self.height)
        with self.canvas:
            Color(0.12, 0.16, 0.24, 1)
            Rectangle(pos=self.pos, size=self.size)
        self.renderer.render_scene(
            self.canvas, project.scene, project.timeline,
            project.camera, project.lighting, self.current_time,
        )
