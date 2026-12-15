class Lighting:
    def __init__(self):
        self.ambient_color = (1.0, 1.0, 1.0)
        self.ambient_intensity = 1.0
        self.sun_enabled = True
        self.sun_color = (1.0, 0.95, 0.55)
        self.sun_intensity = 1.0
        self.sky_color = (0.45, 0.75, 0.98)
        self.ground_color = (0.32, 0.72, 0.30)

    def set_time_of_day(self, mode):
        if mode == "siang":
            self.sky_color = (0.45, 0.75, 0.98)
            self.sun_color = (1.0, 0.95, 0.55)
            self.ambient_intensity = 1.0
        elif mode == "malam":
            self.sky_color = (0.05, 0.08, 0.20)
            self.sun_color = (0.7, 0.75, 0.9)
            self.ambient_intensity = 0.45
        elif mode == "senja":
            self.sky_color = (0.95, 0.55, 0.30)
            self.sun_color = (1.0, 0.55, 0.25)
            self.ambient_intensity = 0.75

    def to_dict(self):
        return dict(self.__dict__)

    def from_dict(self, d):
        for k, v in d.items():
            if hasattr(self, k):
                setattr(self, k, v)
