"""Two-legged creature with a tail: dinosaurs, raptors, bipedal monsters and dragons without wings."""

BONES = [
    ("Root", None), ("Hips", "Root"), ("Spine", "Hips"), ("Chest", "Spine"),
    ("Neck1", "Chest"), ("Neck2", "Neck1"), ("Head", "Neck2"), ("Jaw", "Head"),
    ("Tail1", "Hips"), ("Tail2", "Tail1"), ("Tail3", "Tail2"), ("Tail4", "Tail3"), ("Tail5", "Tail4"),
]
for side in ("L", "R"):
    BONES += [("Arm_" + side, "Chest"), ("Forearm_" + side, "Arm_" + side), ("Hand_" + side, "Forearm_" + side),
              ("Thigh_" + side, "Hips"), ("Shin_" + side, "Thigh_" + side), ("Foot_" + side, "Shin_" + side),
              ("Toes_" + side, "Foot_" + side)]

ROLES = {
    "root": "Root", "pelvis": "Hips", "spine": ["Spine", "Chest"], "neck": ["Neck1", "Neck2"], "head": "Head",
    "jaw": "Jaw", "tail": ["Tail1", "Tail2", "Tail3", "Tail4", "Tail5"],
    "arm": {"L": ["Arm_L", "Forearm_L", "Hand_L"], "R": ["Arm_R", "Forearm_R", "Hand_R"]},
    "leg": {"L": ["Thigh_L", "Shin_L", "Foot_L", "Toes_L"], "R": ["Thigh_R", "Shin_R", "Foot_R", "Toes_R"]},
}

FAMILY = {"name": "theropod", "bones": BONES, "roles": ROLES}
