COLOR_MAP = {
    "merah": (0.90, 0.20, 0.20),
    "biru": (0.20, 0.45, 0.95),
    "hijau": (0.20, 0.80, 0.30),
    "kuning": (0.95, 0.90, 0.20),
    "oranye": (1.00, 0.55, 0.10),
    "ungu": (0.60, 0.30, 0.90),
    "pink": (1.00, 0.55, 0.75),
    "hitam": (0.10, 0.10, 0.10),
    "putih": (0.95, 0.95, 0.95),
    "coklat": (0.55, 0.35, 0.20),
    "abu": (0.55, 0.55, 0.55),
}


def get_color(name, default=(0.95, 0.95, 0.95)):
    if isinstance(name, (tuple, list)) and len(name) >= 3:
        return tuple(name[:3])
    return COLOR_MAP.get(str(name).lower(), default)


def to_rgb255(name):
    r, g, b = get_color(name)
    return (int(r * 255), int(g * 255), int(b * 255))
