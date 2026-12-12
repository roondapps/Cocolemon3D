from kivy.app import App
from kivy.uix.label import Label
class CoColemonApp(App):
    def build(self):
        return Label(text='CoColemon 3D Studio Siap!')
if __name__ == '__main__':
    CoColemonApp().run()
