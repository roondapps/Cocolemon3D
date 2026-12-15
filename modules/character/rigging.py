from modules.character.skeleton import build_default_skeleton


def rig_character(char):
    char.skeleton = build_default_skeleton(char.species)
    return char.skeleton


def pose_bone(char, bone_name, rot_x=None, rot_y=None, rot_z=None):
    if not getattr(char, "skeleton", None):
        rig_character(char)
    bone = char.skeleton.get(bone_name)
    if bone is None:
        return False
    if rot_x is not None:
        bone.rot_x = rot_x
    if rot_y is not None:
        bone.rot_y = rot_y
    if rot_z is not None:
        bone.rot_z = rot_z
    return True
