"""@NAME@ - art spec. Copy of creatures/_template.py created by `run.py new`.

Authoring frame: x lateral, f forward (the creature faces +f), z up, feet on z = 0, 1 unit = 1 stud.
Author the left side at +x and pass mirror=True. See creatures/crownfang.py for a finished example and
generators/blocks.py for the shape vocabulary (box, prism, spike, cyl, gem, line, trim, bricks).
"""
import math
from mathutils import Vector
from generators.blocks import P

NAME = "@NAME@"
FAMILY = "@FAMILY@"

# Slot -> hex. Slots named glow* become Neon parts, everything else SmoothPlastic with baked vertex colour.
PALETTE = {
    "body": "e24d2d", "body_dark": "a13034", "belly": "f7e3b8", "gold": "ffc233", "ivory": "fff1d2",
    "dark": "2a1a28", "mouth": "5a1b2b",
    "glow_amber": "ffb534", "glow_eye": "ffe45c",
}

# Joint pivots in authoring coordinates (x, f, z).
PIVOTS = {
    "Root": (0, 0, 0), "Hips": (0, -1.0, 6.1), "Spine": (0, 0.2, 6.9), "Chest": (0, 1.5, 7.9),
    "Neck1": (0, 2.4, 8.9), "Neck2": (0, 3.0, 9.7), "Head": (0, 3.4, 10.2), "Jaw": (0, 3.9, 9.55),
    "Tail1": (0, -2.1, 6.0), "Tail2": (0, -3.8, 5.4), "Tail3": (0, -5.4, 4.9), "Tail4": (0, -6.8, 5.0),
    "Tail5": (0, -7.9, 5.7),
    "Arm_L": (2.3, 2.0, 8.0), "Forearm_L": (2.6, 2.7, 7.1), "Hand_L": (2.6, 3.6, 6.6),
    "Thigh_L": (1.95, -0.9, 6.0), "Shin_L": (2.05, 0.5, 3.7), "Foot_L": (2.0, -0.5, 1.6),
    "Toes_L": (2.0, 1.0, 0.55),
}

# Gait and timing hints used by the animation library (all in studs / seconds, creature-specific).
MOTION = {
    "design_speed_run": 14.5,       # studs/s the run clip covers at rate 1
    "design_speed_walk": 3.6,
    "stride_run": 3.5, "stride_walk": 2.5,
    "bob_run": 0.32, "bob_walk": 0.16,
    "lean_run": 9.0,
    "roar_jaw": 38.0,
    "tail_swing": 1.0,
    "weight": 1.0,                  # heavier creatures swing and settle slower
}

# Roblox runtime effect anchors: name, bone, authoring position, direction (x, f, z).
FX = [
    {"name": "Crown", "bone": "Head", "pos": (0, 4.3, 14.3), "dir": (0, 0, 1)},
    {"name": "Mouth", "bone": "Jaw", "pos": (0, 7.9, 9.7), "dir": (0, 1, 0)},
    {"name": "EyeL", "bone": "Head", "pos": (1.15, 6.55, 11.3), "dir": (0.4, 1, 0)},
    {"name": "EyeR", "bone": "Head", "pos": (-1.15, 6.55, 11.3), "dir": (-0.4, 1, 0)},
    {"name": "FootL", "bone": "Foot_L", "pos": (2.0, 0.4, 0.1), "dir": (0, 0, 1)},
    {"name": "FootR", "bone": "Foot_R", "pos": (-2.0, 0.4, 0.1), "dir": (0, 0, 1)},
    {"name": "TailTip", "bone": "Tail5", "pos": (0, -8.3, 8.9), "dir": (0, 0, 1)},
    {"name": "Back", "bone": "Chest", "pos": (0, 0.6, 10.6), "dir": (0, 0, 1)},
    {"name": "Gem", "bone": "Chest", "pos": (0, 3.4, 7.9), "dir": (0, 1, 0)},
    {"name": "Impact", "bone": "Jaw", "pos": (0, 8.2, 9.0), "dir": (0, 1, 0)},
]




def build(b):
    # Place shapes on bones, e.g.:
    #   b.box("Hips", P(0, -1.0, 6.4), (3.7, 3.3, 2.7), rot=(7, 0, 0), bevel=0.22)
    #   b.prism("Head", P(0, 5.5, 10.5), 2.2, 1.6, 1.8, 1.4, bevel=0.1, slot="body")
    #   b.spike("Tail5", ...), b.cyl(...), b.gem(...), b.trim(..., mirror=True)
    # Every bone of the family should carry geometry (cover every bone listed in PIVOTS plus their _R mirrors).
    raise SystemExit("@NAME@.build() is not authored yet: model the creature in creatures/@LOWER@.py")
