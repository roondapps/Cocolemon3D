class Bone:
    def __init__(self, name, parent=None, rest_pos=(0, 0, 0)):
        self.name = name
        self.parent = parent
        self.rest_pos = rest_pos
        self.rot_x = 0.0
        self.rot_y = 0.0
        self.rot_z = 0.0
        self.length = 1.0

    def world_pos(self):
        if self.parent is None:
            return self.rest_pos
        px, py, pz = self.parent.world_pos()
        return (px + self.rest_pos[0], py + self.rest_pos[1], pz + self.rest_pos[2])


class Skeleton:
    def __init__(self):
        self.bones = {}
        self.root = None

    def add_bone(self, name, parent_name=None, rest_pos=(0, 0, 0), length=1.0):
        parent = self.bones.get(parent_name) if parent_name else None
        bone = Bone(name, parent, rest_pos)
        bone.length = length
        self.bones[name] = bone
        if parent is None and self.root is None:
            self.root = bone
        return bone

    def get(self, name):
        return self.bones.get(name)


def build_default_skeleton(species="kelinci"):
    sk = Skeleton()
    sk.add_bone("root", None, (0, 0, 0))
    sk.add_bone("spine", "root", (0, 0.5, 0), 0.6)
    sk.add_bone("head", "spine", (0, 0.6, 0), 0.5)
    sk.add_bone("arm_l", "spine", (-0.4, 0.4, 0), 0.5)
    sk.add_bone("arm_r", "spine", (0.4, 0.4, 0), 0.5)
    sk.add_bone("leg_l", "root", (-0.2, 0, 0), 0.5)
    sk.add_bone("leg_r", "root", (0.2, 0, 0), 0.5)
    return sk
