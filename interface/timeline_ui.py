from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.metrics import dp, sp
from kivy.graphics import Color, Rectangle


class TimelineControls(BoxLayout):
    def __init__(self, on_play_toggle=None, on_time_change=None, on_export=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=dp(40), padding=[dp(6), dp(2)], spacing=dp(6), **kwargs)
        with self.canvas.before:
            Color(0.16, 0.20, 0.28, 1)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)
        self.btn_play = Button(text="Play", size_hint_x=None, width=dp(78),
                               font_size=sp(12), background_color=(0.15, 0.55, 0.45, 1))
        if on_play_toggle:
            self.btn_play.bind(on_release=on_play_toggle)
        self.add_widget(self.btn_play)
        self.slider = Slider(min=0, max=30, value=0)
        if on_time_change:
            self.slider.bind(value=on_time_change)
        self.add_widget(self.slider)
        btn_export = Button(text="Ekspor", size_hint_x=None, width=dp(70),
                            font_size=sp(12), background_color=(0.75, 0.42, 0.12, 1))
        if on_export:
            btn_export.bind(on_release=on_export)
        self.add_widget(btn_export)

    def _update_bg(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def set_playing(self, playing):
        self.btn_play.text = "Pause" if playing else "Play"

    def set_max(self, value):
        self.slider.max = max(10.0, value)
