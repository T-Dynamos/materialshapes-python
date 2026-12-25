from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout

from materialshapes.kivy_widget import MaterialShape


class RotationExampleApp(App):
    def build(self):
        layout = BoxLayout(padding=40)
        self.shape = MaterialShape(
            shape="cookie7Sided",
            image="examples/test_img.jpg",
        )
        layout.add_widget(self.shape)
        Clock.schedule_interval(self._rotate, 1 / 60)
        return layout

    def _rotate(self, dt):
        self.shape.angle = (self.shape.angle + 45 * dt) % 360


if __name__ == "__main__":
    RotationExampleApp().run()
