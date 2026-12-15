class SceneObject:
    def __init__(self, name, obj_type, x=0.0, y=0.0, z=0.0, scale=1.0, color="hijau"):
        self.name = name
        self.obj_type = obj_type
        self.x = x
        self.y = y
        self.z = z
        self.scale = scale
        self.color = color
        self.rot_y = 0.0
        self.visible = True

    def to_dict(self):
        return dict(self.__dict__)

    @staticmethod
    def from_dict(d):
        o = SceneObject(d.get("name", "obj"), d.get("obj_type", "kotak"))
        for k, v in d.items():
            if hasattr(o, k):
                setattr(o, k, v)
        return o


class Scene:
    def __init__(self, name="Adegan"):
        self.name = name
        self.background = "taman"
        self.objects = []
        self.characters = {}

    def reset_environment(self, bg):
        self.background = bg
        self.objects = []
        if bg == "taman":
            self.objects = [
                SceneObject("pohon_1", "pohon", -4.5, 0, -2.0, 1.3, "hijau"),
                SceneObject("pohon_2", "pohon", 5.0, 0, -3.5, 1.5, "hijau"),
                SceneObject("pohon_3", "pohon", -7.0, 0, 2.0, 1.1, "hijau"),
                SceneObject("awan_1", "awan", -3.0, 4.5, -5.0, 1.2, "putih"),
                SceneObject("awan_2", "awan", 4.0, 5.2, -6.0, 1.4, "putih"),
                SceneObject("rumah_1", "rumah", 6.5, 0, -1.0, 1.2, "kuning"),
            ]
        elif bg == "ruangan":
            self.objects = [
                SceneObject("meja", "rumah", -3.0, 0, 0.0, 0.8, "coklat"),
                SceneObject("lemari", "rumah", 4.0, 0, -1.5, 1.0, "coklat"),
            ]
        elif bg == "langit":
            self.objects = [
                SceneObject("awan_1", "awan", -2.5, 3.5, -3.0, 1.3, "putih"),
                SceneObject("awan_2", "awan", 3.0, 4.0, -4.0, 1.5, "putih"),
                SceneObject("matahari", "matahari", 6.0, 6.0, -8.0, 1.8, "kuning"),
            ]
        elif bg == "pantai":
            self.objects = [
                SceneObject("pohon_1", "pohon", -5.0, 0, -1.0, 1.3, "hijau"),
                SceneObject("awan_1", "awan", 2.0, 4.5, -5.0, 1.3, "putih"),
            ]

    def add_character(self, char):
        self.characters[char.name.lower()] = char

    def get_char(self, name):
        return self.characters.get(str(name).lower())

    def all_characters(self):
        return list(self.characters.values())

    def to_dict(self):
        return {
            "name": self.name,
            "background": self.background,
            "objects": [o.to_dict() for o in self.objects],
            "characters": {k: v.to_dict() for k, v in self.characters.items()},
        }

    @staticmethod
    def from_dict(d):
        s = Scene(d.get("name", "Adegan"))
        s.background = d.get("background", "taman")
        s.objects = [SceneObject.from_dict(o) for o in d.get("objects", [])]
        s.characters = {}
        for k, v in d.get("characters", {}).items():
            from modules.character.creator import Character3D
            s.characters[k] = Character3D.from_dict(v)
        return s
