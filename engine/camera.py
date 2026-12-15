class Camera:
    def __init__(self):
        self.x = 0.0
        self.y = 2.0
        self.z = -10.0
        self.rot_y = 0.0
        self.zoom = 1.0
        self.fov = 520.0
        self.follow_target = ""

    def follow(self, name):
        self.follow_target = name or ""

    def reset(self):
        self.x = 0.0
        self.y = 2.0
        self.z = -10.0
        self.rot_y = 0.0
        self.zoom = 1.0
        self.follow_target = ""

    def to_dict(self):
        return dict(self.__dict__)

    def from_dict(self, d):
        for k, v in d.items():
            if hasattr(self, k):
                setattr(self, k, v)
