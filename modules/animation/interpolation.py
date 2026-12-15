import math


def ease_linear(t):
    return t


def ease_in(t):
    return t * t


def ease_out(t):
    return 1.0 - (1.0 - t) ** 2


def ease_in_out(t):
    return 0.5 * (1.0 - math.cos(t * math.pi))


EASING = {
    "linear": ease_linear,
    "in": ease_in,
    "out": ease_out,
    "in_out": ease_in_out,
}


def interpolate_values(v1, v2, t):
    if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
        return v1 + (v2 - v1) * t
    if isinstance(v1, (tuple, list)) and isinstance(v2, (tuple, list)) and len(v1) == len(v2):
        return tuple(a + (b - a) * t for a, b in zip(v1, v2))
    return v1 if t < 0.5 else v2
