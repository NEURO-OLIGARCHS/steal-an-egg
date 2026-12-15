"""Upright two-legged creature: golems, mushroom kings, penguins, bears, robots and other stocky walkers.
Crest is a free secondary bone on the head (cap, hat, hair, crown, antennae) that lags and bounces. Tail1/Tail2 are an
optional short tail; bones without geometry cost nothing at runtime."""

BONES = [
    ("Root", None), ("Hips", "Root"), ("Spine", "Hips"), ("Chest", "Spine"),
    ("Neck", "Chest"), ("Head", "Neck"), ("Jaw", "Head"), ("Crest", "Head"),
    ("Tail1", "Hips"), ("Tail2", "Tail1"),
]
for side in ("L", "R"):
    BONES += [("Arm_" + side, "Chest"), ("Forearm_" + side, "Arm_" + side), ("Hand_" + side, "Forearm_" + side),
              ("Thigh_" + side, "Hips"), ("Shin_" + side, "Thigh_" + side), ("Foot_" + side, "Shin_" + side),
              ("Toes_" + side, "Foot_" + side)]

ROLES = {
    "root": "Root", "pelvis": "Hips", "spine": ["Spine", "Chest"], "neck": ["Neck"], "head": "Head",
    "jaw": "Jaw", "crest": "Crest", "tail": ["Tail1", "Tail2"],
    "arm": {"L": ["Arm_L", "Forearm_L", "Hand_L"], "R": ["Arm_R", "Forearm_R", "Hand_R"]},
    "leg": {"L": ["Thigh_L", "Shin_L", "Foot_L", "Toes_L"], "R": ["Thigh_R", "Shin_R", "Foot_R", "Toes_R"]},
}

FAMILY = {"name": "biped", "bones": BONES, "roles": ROLES}
