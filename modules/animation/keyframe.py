class Keyframe:
    def __init__(self, t, prop, value, ease="linear"):
        self.t = float(t)
        self.prop = prop
        self.value = value
        self.ease = ease

    def to_dict(self):
        return {"t": self.t, "prop": self.prop, "value": self.value, "ease": self.ease}

    @staticmethod
    def from_dict(d):
        return Keyframe(d["t"], d["prop"], d["value"], d.get("ease", "linear"))
