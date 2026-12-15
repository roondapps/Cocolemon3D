from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.metrics import dp, sp
from kivy.graphics import Color, Rectangle

PRESETS = [
    ("Buat Koko", "Buat karakter kelinci bernama Koko"),
    ("Warnai Oranye", "Warnai tubuh Koko oranye"),
    ("Berjalan 5s", "Buat Koko berjalan selama lima detik"),
    ("Melompat 3x", "Buat Koko melompat tiga kali"),
    ("Tersenyum", "Koko tersenyum"),
    ("Lambaikan Tangan", "Koko melambai"),
    ("Latar Taman", "Buat latar taman"),
    ("Latar Pantai", "Buat latar pantai"),
    ("Zoom Kamera", "Perbesar kamera"),
    ("Putar Kamera", "Putar kamera"),
    ("Suasana Malam", "Ubah suasana ke malam"),
    ("Simpan Proyek", "Simpan proyek"),
]


class CommandPanel(BoxLayout):
    def __init__(self, on_command=None, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=0.34,
                         padding=[dp(6), dp(4)], spacing=dp(4), **kwargs)
        with self.canvas.before:
            Color(0.10, 0.12, 0.17, 1)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)
        self._on_command = on_command
        input_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(4))
        self.cmd_input = TextInput(
            hint_text="Contoh: Buat karakter kelinci bernama Koko",
            multiline=False, font_size=sp(13),
            padding=[dp(6), dp(8), dp(6), dp(8)],
        )
        self.cmd_input.bind(on_text_validate=self._on_enter)
        btn_run = Button(text="Jalankan", size_hint_x=None, width=dp(82),
                         font_size=sp(12), background_color=(0.18, 0.52, 0.82, 1))
        btn_run.bind(on_release=self._on_enter)
        input_row.add_widget(self.cmd_input)
        input_row.add_widget(btn_run)
        self.add_widget(input_row)
        quick = GridLayout(cols=2, spacing=dp(4), size_hint_y=None)
        quick.bind(minimum_height=quick.setter("height"))
        for label, cmd in PRESETS:
            b = Button(text=label, size_hint_y=None, height=dp(34),
                       font_size=sp(11), background_color=(0.22, 0.28, 0.40, 1))
            b.bind(on_release=lambda inst, c=cmd: self._send(c))
            quick.add_widget(b)
        sv = ScrollView()
        sv.add_widget(quick)
        self.add_widget(sv)
        self.log_label = Label(
            text="Sistem siap. Ketik perintah atau gunakan tombol cepat.",
            size_hint_y=None, height=dp(28), font_size=sp(11),
            color=(0.75, 0.92, 0.80, 1), halign="left", valign="middle",
        )
        self.log_label.bind(size=lambda s, v: setattr(s, "text_size", v))
        self.add_widget(self.log_label)

    def _update_bg(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _send(self, cmd):
        self.cmd_input.text = cmd
        self._on_enter(None)

    def _on_enter(self, instance):
        text = self.cmd_input.text.strip()
        if not text:
            return
        self.cmd_input.text = ""
        if self._on_command:
            msg = self._on_command(text)
            self.log_label.text = msg

    def set_log(self, msg):
        self.log_label.text = msg
