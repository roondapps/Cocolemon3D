from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.metrics import dp, sp
from kivy.graphics import Color, Rectangle


class HeaderBar(BoxLayout):
    def __init__(self, on_save=None, on_load=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=dp(42), padding=[dp(8), dp(4)], spacing=dp(6), **kwargs)
        with self.canvas.before:
            Color(0.12, 0.16, 0.24, 1)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)
        self.add_widget(Label(
            text="[b]CoColemon 3D Studio[/b]", markup=True,
            font_size=sp(15), color=(0.95, 0.97, 1, 1),
        ))
        btn_save = Button(text="Simpan", size_hint_x=None, width=dp(68),
                          font_size=sp(12), background_color=(0.18, 0.55, 0.32, 1))
        if on_save:
            btn_save.bind(on_release=on_save)
        self.add_widget(btn_save)
        btn_load = Button(text="Muat", size_hint_x=None, width=dp(62),
                          font_size=sp(12), background_color=(0.25, 0.45, 0.75, 1))
        if on_load:
            btn_load.bind(on_release=on_load)
        self.add_widget(btn_load)

    def _update_bg(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size
