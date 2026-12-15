from engine.scene import Scene
from engine.camera import Camera
from engine.lighting import Lighting
from modules.animation.timeline import Timeline


class ProjectManager:
    def __init__(self):
        self.name = "Proyek_Baru"
        self.scene = Scene("Adegan_1")
        self.scene.reset_environment("taman")
        self.camera = Camera()
        self.lighting = Lighting()
        self.timeline = Timeline()

    def reset(self, name="Proyek_Baru"):
        self.name = name
        self.scene = Scene("Adegan_1")
        self.scene.reset_environment("taman")
        self.camera = Camera()
        self.lighting = Lighting()
        self.timeline = Timeline()

    def to_dict(self):
        return {
            "name": self.name,
            "scene": self.scene.to_dict(),
            "camera": self.camera.to_dict(),
            "lighting": self.lighting.to_dict(),
            "timeline": self.timeline.to_dict(),
        }

    @staticmethod
    def from_dict(d):
        pm = ProjectManager()
        pm.name = d.get("name", "Proyek_Baru")
        pm.scene = Scene.from_dict(d.get("scene", {}))
        pm.camera.from_dict(d.get("camera", {}))
        pm.lighting.from_dict(d.get("lighting", {}))
        pm.timeline = Timeline.from_dict(d.get("timeline", {}))
        return pm


project = ProjectManager()
