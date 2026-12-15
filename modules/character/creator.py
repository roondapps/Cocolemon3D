class Character3D:
    SPECIES_LIST = ["kelinci", "beruang", "kucing", "anjing", "manusia", "robot", "dinosaurus", "burung"]

    def __init__(self, name, species="kelinci", color="putih", cloth_color="biru"):
        self.name = name
        self.species = species
        self.color = color
        self.cloth_color = cloth_color
        self.expression = "senang"
        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.scale = 1.0
        self.head_scale = 1.0
        self.rot_y = 0.0
        self.action = "diam"
        self.visible = True

    def to_dict(self):
        d = dict(self.__dict__)
        d.pop("skeleton", None)
        return d

    @staticmethod
    def from_dict(d):
        c = Character3D(d.get("name", "Karakter"))
        for k, v in d.items():
            if hasattr(c, k) and k != "skeleton":
                setattr(c, k, v)
        return c


def create_character(name, species="kelinci", color="putih", cloth_color="biru"):
    return Character3D(name, species, color, cloth_color)
