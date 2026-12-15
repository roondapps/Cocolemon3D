from modules.animation.keyframe import Keyframe
from modules.animation.interpolation import EASING, interpolate_values


class Track:
    def __init__(self, target):
        self.target = target
        self.keys = []

    def add(self, keyframe):
        self.keys.append(keyframe)
        self.keys.sort(key=lambda k: k.t)

    def evaluate(self, t, prop, default=0.0):
        ks = [k for k in self.keys if k.prop == prop]
        if not ks:
            return default
        if t <= ks[0].t:
            return ks[0].value
        if t >= ks[-1].t:
            return ks[-1].value
        for i in range(len(ks) - 1):
            a, b = ks[i], ks[i + 1]
            if a.t <= t <= b.t:
                span = b.t - a.t
                if span <= 0:
                    return b.value
                alpha = (t - a.t) / span
                fn = EASING.get(b.ease, EASING["linear"])
                alpha = fn(alpha)
                return interpolate_values(a.value, b.value, alpha)
        return default


class Timeline:
    def __init__(self):
        self.tracks = {}
        self.duration = 30.0

    def track(self, target):
        if target not in self.tracks:
            self.tracks[target] = Track(target)
        return self.tracks[target]

    def add_keyframe(self, target, t, prop, value, ease="linear"):
        self.track(target).add(Keyframe(t, prop, value, ease))
        if t > self.duration:
            self.duration = t

    def evaluate(self, target, t, prop, default=0.0):
        if target not in self.tracks:
            return default
        return self.tracks[target].evaluate(t, prop, default)

    def to_dict(self):
        return {
            "duration": self.duration,
            "tracks": {k: [kf.to_dict() for kf in tr.keys] for k, tr in self.tracks.items()},
        }

    @staticmethod
    def from_dict(d):
        tl = Timeline()
        tl.duration = d.get("duration", 30.0)
        for target, kfs in d.get("tracks", {}).items():
            for kfd in kfs:
                tl.add_keyframe(target, kfd["t"], kfd["prop"], kfd["value"], kfd.get("ease", "linear"))
        return tl
