"""Crownfang - Primal Jungle guardian. A scarlet tyrant-king with a mango horn crown, leaf mane and an ember tail.

Authoring frame: x lateral, f forward (the creature faces +f), z up, feet on z = 0. 1 unit = 1 stud at rest.
Everything here is art direction; the pipeline around it is generic. Left (_L) shapes are authored at +x and
mirrored with mirror=True.
"""
import math
from mathutils import Vector
from generators.blocks import P

NAME = "Crownfang"
FAMILY = "theropod"

PALETTE = {
    "body": "e24d2d", "body_dark": "a13034", "plum": "4f2442",
    "belly": "f7e3b8", "belly_dark": "e3bf86",
    "horn": "ff9d2e", "gold": "ffc233", "ivory": "fff1d2",
    "moss": "6cc83c", "moss_dark": "3c8c2c",
    "mouth": "5a1b2b", "tongue": "e9566c", "dark": "2a1a28",
    "glow_amber": "ffb534", "glow_ember": "ff6a1f", "glow_eye": "ffe45c", "glow_gem": "ffcf40",
    "glow_vein": "ffa51f",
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
    # ---------------------------------------------------------------- helpers
    def plate(bone, f, z, h, base=1.5, top=0.5, lean=-0.35, w=0.34, pitch=0, x=0.0, rim=True):
        b.prism(bone, P(x, f, z), base, top, h, w, lean=lean, rot=(pitch, 0, 0), bevel=0.05, slot="horn")
        if rim:
            rh = h * 0.3
            ratio = 0.7
            b.prism(bone, P(x, f + lean * ratio, z + h * 0.72), base * 0.28 + top * 0.72, top * 0.84, rh, w + 0.07,
                    lean=lean * 0.3, rot=(pitch, 0, 0), bevel=0.0, slot="glow_amber", jitter=0.0)

    def leaf(bone, c, h, yaw, pitch, slot="moss", w=1.0, roll=0, mirror=False):
        b.prism(bone, c, w, w * 0.28, h, 0.2, lean=0.0, rot=(pitch, roll, yaw), bevel=0.03, slot=slot, jitter=0.07,
                mirror=mirror)

    def tuft(bone, c, n=3, spread=0.35, slot="moss", size=0.42, mirror=False):
        for i in range(n):
            a = (i - (n - 1) / 2)
            b.box(bone, c + Vector((a * spread, 0.0, abs(a) * -0.05)), (size, size * 0.6, size * (1.5 - 0.3 * abs(a))),
                  rot=(10, a * 16, a * 20), bevel=0.04, slot=slot if i % 2 == 0 else "moss_dark", jitter=0.07,
                  mirror=mirror)

    # ---------------------------------------------------------------- Hips
    b.box("Hips", P(0, -1.0, 6.4), (3.7, 3.3, 2.7), rot=(7, 0, 0), bevel=0.22)
    b.box("Hips", P(0, -0.9, 5.25), (2.7, 2.7, 0.75), bevel=0.14, slot="belly")
    b.box("Hips", P(0, -2.2, 6.15), (2.5, 1.6, 2.25), rot=(-6, 0, 0), bevel=0.18)
    b.trim("Hips", P(1.88, -1.0, 6.5), (0.14, 2.8, 0.2), mirror=True)
    b.trim("Hips", P(1.88, -1.0, 5.8), (0.14, 2.8, 0.2), mirror=True)
    b.box("Hips", P(1.95, -1.9, 7.15), (0.5, 1.1, 0.9), rot=(10, 0, 0), bevel=0.08, slot="body_dark", mirror=True)
    plate("Hips", -1.2, 7.55, 1.35, base=1.7, top=0.5)
    b.line("Hips", [P(1.88, -1.8, 5.8), P(1.88, -1.3, 6.5), P(1.88, -0.6, 5.9), P(1.88, -0.1, 6.55)], 0.1,
           mirror=True)
    tuft("Hips", P(0.7, -1.9, 7.6), 3, mirror=True)

    # ---------------------------------------------------------------- Spine / Chest (torso)
    b.box("Spine", P(0, 0.3, 7.35), (4.5, 3.2, 3.5), rot=(10, 0, 0), bevel=0.24)
    b.box("Spine", P(0, 0.2, 5.95), (3.3, 2.9, 0.7), rot=(6, 0, 0), bevel=0.14, slot="belly_dark")
    b.trim("Spine", P(2.27, 0.3, 8.05), (0.14, 3.0, 0.2), rot=(10, 0, 0), mirror=True)
    for i, (f, z) in enumerate(((2.3, 5.95), (2.21, 6.5), (2.12, 7.05))):
        b.box("Spine", P(0, f, z), (3.3, 0.3, 0.5), rot=(10, 0, 0), bevel=0.07,
              slot="belly" if i % 2 == 0 else "belly_dark", jitter=0.03)
    b.line("Spine", [P(2.28, -0.9, 6.6), P(2.28, -0.4, 7.5), P(2.28, 0.4, 6.7), P(2.28, 1.0, 7.6), P(2.28, 1.6, 6.9)],
           0.11, mirror=True)
    plate("Spine", 0.1, 9.0, 1.7, base=1.8, top=0.55, pitch=4)
    plate("Spine", 1.2, 9.25, 1.95, base=1.8, top=0.55, pitch=4)
    tuft("Spine", P(1.0, 0.5, 9.1), 3, mirror=True)

    b.box("Chest", P(0, 1.55, 8.25), (4.7, 3.0, 3.4), rot=(13, 0, 0), bevel=0.24)
    for i, (f, z) in enumerate(((3.3, 7.55), (3.19, 8.1), (3.08, 8.65), (2.97, 9.2))):
        b.box("Chest", P(0, f, z), (3.5, 0.34, 0.5), rot=(13, 0, 0), bevel=0.07,
              slot="belly" if i % 2 == 0 else "belly_dark", jitter=0.03)
    # heartstone in a gold frame
    b.box("Chest", P(0, 3.42, 8.4), (1.5, 0.26, 1.5), rot=(13, 45, 0), bevel=0.05, slot="gold", jitter=0.02)
    b.gem("Chest", P(0, 3.58, 8.4), (1.0, 0.6, 1.1), rot=(13, 0, 0))
    # shoulder pauldrons
    b.box("Chest", P(2.7, 1.9, 9.1), (1.45, 2.1, 1.1), rot=(8, -14, 0), bevel=0.14, slot="body_dark", mirror=True)
    b.trim("Chest", P(2.78, 1.9, 9.72), (1.2, 2.2, 0.18), rot=(8, -14, 0), mirror=True)
    b.spike("Chest", P(2.95, 1.7, 9.7), P(3.5, 1.1, 11.2), width=0.75, slot="horn", mirror=True)
    b.spike("Chest", P(3.35, 1.25, 10.65), P(3.62, 0.95, 11.45), width=0.4, slot="glow_amber", tip_width=0.0,
            jitter=0.0, mirror=True)
    plate("Chest", 1.3, 10.1, 1.85, base=1.7, top=0.5, pitch=7)
    plate("Chest", 2.3, 10.45, 1.6, base=1.5, top=0.45, pitch=10)
    b.line("Chest", [P(2.38, 0.6, 7.7), P(2.38, 1.2, 8.7), P(2.38, 2.0, 7.9), P(2.38, 2.5, 8.8)], 0.11, mirror=True)
    tuft("Chest", P(0.9, 1.0, 10.0), 3, mirror=True)

    # ---------------------------------------------------------------- Neck
    b.box("Neck1", P(0, 2.4, 9.05), (3.4, 2.2, 2.6), rot=(26, 0, 0), bevel=0.2)
    b.box("Neck1", P(0, 3.15, 8.45), (2.3, 1.2, 0.7), rot=(26, 0, 0), bevel=0.1, slot="belly")
    b.box("Neck2", P(0, 3.05, 9.8), (3.0, 2.0, 2.3), rot=(30, 0, 0), bevel=0.2)
    b.box("Neck2", P(0, 3.75, 9.2), (2.1, 1.0, 0.6), rot=(30, 0, 0), bevel=0.1, slot="belly_dark")
    b.trim("Neck2", P(0, 3.2, 10.85), (2.6, 0.18, 0.2), rot=(30, 0, 0))
    # jungle leaf mane around the back of the skull
    for i in range(-4, 5):
        a = i * 17
        spread = abs(i) / 4.0
        leaf("Neck2", P(math.sin(math.radians(a)) * 1.55, 2.1 - spread * 0.35, 10.0 + (1 - spread) * 0.55),
             2.2 - spread * 0.7, yaw=a * -0.35, pitch=-42 + spread * 14, slot="moss" if i % 2 == 0 else "moss_dark",
             w=1.0)
    for i in (-2, 0, 2):
        leaf("Neck1", P(i * 0.62, 1.55, 9.2), 1.6, yaw=0, pitch=-30, slot="moss_dark" if i else "moss", w=0.85)
    b.line("Neck1", [P(1.72, 2.0, 8.4), P(1.72, 2.5, 9.3), P(1.72, 3.0, 8.5)], 0.1, mirror=True)

    # ---------------------------------------------------------------- Head
    b.box("Head", P(0, 4.8, 10.6), (3.5, 3.3, 2.7), rot=(-3, 0, 0), bevel=0.24)
    b.box("Head", P(0, 7.0, 9.95), (2.9, 2.5, 1.45), rot=(-2, 0, 0), bevel=0.2, slot="body")
    b.box("Head", P(0, 7.05, 10.78), (2.3, 2.2, 0.35), rot=(-2, 0, 0), bevel=0.08, slot="horn")      # snout cap
    b.box("Head", P(0, 5.65, 9.55), (2.6, 3.8, 0.34), bevel=0.06, slot="mouth")                       # palate
    b.box("Head", P(1.82, 4.6, 10.1), (0.22, 2.5, 1.55), bevel=0.06, slot="body_dark", mirror=True)  # cheek plate
    b.trim("Head", P(1.96, 4.6, 10.1), (0.14, 2.55, 0.18), mirror=True)
    b.trim("Head", P(1.96, 4.6, 10.85), (0.14, 2.55, 0.16), mirror=True)
    b.box("Head", P(1.9, 3.7, 10.7), (0.28, 0.5, 1.2), bevel=0.05, slot="gold", mirror=True)
    # brow ridges (angry slant) and eyes
    b.box("Head", P(1.15, 6.3, 11.95), (1.6, 0.9, 0.55), rot=(0, -17, 0), bevel=0.1, slot="body_dark", mirror=True)
    b.trim("Head", P(1.18, 6.3, 12.27), (1.5, 0.85, 0.16), rot=(0, -17, 0), mirror=True)
    b.box("Head", P(1.18, 6.45, 11.28), (1.2, 0.2, 0.95), bevel=0.05, slot="dark", mirror=True)          # socket
    b.box("Head", P(1.18, 6.58, 11.3), (0.98, 0.14, 0.72), bevel=0.04, slot="glow_eye", jitter=0.0, mirror=True)
    b.box("Head", P(1.2, 6.69, 11.3), (0.3, 0.1, 0.58), bevel=0.0, slot="dark", jitter=0.0, mirror=True)  # slit pupil
    # nostrils
    b.box("Head", P(0.72, 8.26, 10.38), (0.55, 0.2, 0.42), bevel=0.04, slot="dark", mirror=True)
    b.box("Head", P(0.72, 8.3, 10.38), (0.3, 0.1, 0.24), bevel=0.0, slot="glow_ember", jitter=0.0, mirror=True)
    # gold crown band and the horn crown
    b.trim("Head", P(0, 4.6, 11.98), (3.4, 0.55, 0.28))
    b.box("Head", P(0, 3.7, 11.85), (3.0, 0.8, 0.5), bevel=0.1, slot="body_dark")
    for k, (dx, tilt, hgt) in enumerate(((0, 0, 2.4), (0.95, 16, 1.9), (1.75, 30, 1.4))):
        for sgn in ((1, -1) if dx else (1,)):
            x0 = dx * sgn
            tipx = x0 + math.sin(math.radians(tilt * sgn)) * hgt
            base = P(x0, 4.55 - k * 0.12, 12.0)
            mid = P(x0 + (tipx - x0) * 0.72, 4.35 - k * 0.2, 12.0 + hgt * 0.72)
            tip = P(tipx, 4.25 - k * 0.22, 12.0 + hgt)
            b.spike("Head", base, mid, width=0.95 - k * 0.12, tip_width=0.62 - k * 0.08, slot="horn")
            b.spike("Head", mid, tip, width=0.62 - k * 0.08, tip_width=0.0, slot="glow_amber", jitter=0.0)
    # swept-back horns
    for sgn in (1, -1):
        chain = [P(1.45 * sgn, 3.7, 11.2), P(2.05 * sgn, 2.9, 12.0), P(2.4 * sgn, 1.9, 12.45), P(2.5 * sgn, 0.95, 12.3)]
        widths = (1.0, 0.8, 0.55, 0.0)
        for i in range(3):
            b.spike("Head", chain[i], chain[i + 1], width=widths[i], tip_width=widths[i + 1], slot="horn",
                    sides=4)
        b.spike("Head", chain[2], chain[3], width=0.3, tip_width=0.0, slot="glow_amber", jitter=0.0)
    # upper teeth and fangs
    for sgn in (1, -1):
        for i in range(6):
            f = 4.5 + i * 0.7
            b.spike("Head", P(1.28 * sgn, f, 9.4), P(1.28 * sgn, f + 0.05, 8.72), width=0.42, sides=4, slot="ivory")
        b.spike("Head", P(0.95 * sgn, 8.0, 9.4), P(0.95 * sgn, 8.15, 8.2), width=0.58, sides=4, slot="ivory")
    # mouth line trim
    b.trim("Head", P(1.4, 5.4, 9.38), (0.12, 3.0, 0.12), slot="dark", mirror=True)
    # leaf crest tuft behind the horns
    leaf("Head", P(0, 3.4, 11.8), 1.5, 0, -38, slot="moss", w=1.1)
    tuft("Head", P(1.05, 3.5, 12.1), 3, mirror=True)

    # ---------------------------------------------------------------- Jaw
    b.box("Jaw", P(0, 5.5, 9.1), (3.05, 3.7, 0.95), rot=(0, 0, 0), bevel=0.16, slot="body_dark")
    b.box("Jaw", P(0, 7.35, 9.25), (2.5, 1.2, 1.0), bevel=0.16, slot="body_dark")
    b.box("Jaw", P(0, 5.6, 9.62), (1.6, 3.0, 0.22), bevel=0.05, slot="tongue", jitter=0.05)
    b.box("Jaw", P(0, 5.5, 8.55), (2.0, 3.0, 0.3), bevel=0.1, slot="belly")                          # chin
    b.trim("Jaw", P(1.58, 5.4, 9.1), (0.12, 3.6, 0.16), mirror=True)
    for sgn in (1, -1):
        for i in range(4):
            f = 5.0 + i * 0.75
            b.spike("Jaw", P(1.22 * sgn, f + 0.28, 9.5), P(1.22 * sgn, f + 0.3, 10.18), width=0.38, sides=4,
                    slot="ivory")
        b.spike("Jaw", P(0.7 * sgn, 7.85, 9.5), P(0.7 * sgn, 7.95, 10.5), width=0.42, sides=4, slot="ivory")

    # ---------------------------------------------------------------- Arms
    b.box("Arm_L", P(2.45, 2.3, 7.5), (1.15, 1.3, 1.95), rot=(18, 0, 0), bevel=0.14, mirror=True)
    b.trim("Arm_L", P(2.45, 2.55, 8.35), (1.25, 1.1, 0.16), mirror=True)
    b.box("Forearm_L", P(2.6, 3.2, 6.85), (0.95, 1.5, 0.95), rot=(-18, 0, 0), bevel=0.12, mirror=True)
    b.trim("Forearm_L", P(2.6, 2.7, 7.1), (1.15, 0.3, 1.15), mirror=True)
    b.line("Forearm_L", [P(3.1, 2.75, 7.0), P(3.1, 3.4, 6.85)], 0.09, mirror=True)
    b.box("Hand_L", P(2.6, 3.95, 6.55), (1.05, 1.0, 0.85), bevel=0.12, slot="body_dark", mirror=True)
    for dx in (-0.34, 0.0, 0.34):
        b.spike("Hand_L", P(2.6 + dx, 4.35, 6.55), P(2.6 + dx * 1.5, 5.3, 6.05), width=0.3, sides=4, slot="ivory",
                mirror=True)
    tuft("Arm_L", P(2.5, 2.2, 8.5), 2, spread=0.4, size=0.34, mirror=True)

    # ---------------------------------------------------------------- Legs
    b.box("Thigh_L", P(2.0, -0.2, 4.85), (1.95, 2.1, 3.15), rot=(31, 0, 0), bevel=0.2, mirror=True)
    b.trim("Thigh_L", P(2.0, -0.55, 6.0), (2.1, 1.2, 0.2), rot=(31, 0, 0), mirror=True)
    b.line("Thigh_L", [P(3.0, -0.85, 5.75), P(3.0, -0.3, 5.0), P(3.0, -0.05, 4.4), P(3.0, 0.35, 3.95)], 0.1,
           mirror=True)
    b.box("Thigh_L", P(2.0, 0.65, 3.75), (1.55, 1.3, 1.3), bevel=0.15, slot="body_dark", mirror=True)    # knee guard
    b.trim("Thigh_L", P(2.0, 1.34, 3.75), (1.3, 0.16, 1.0), mirror=True)
    b.spike("Thigh_L", P(2.0, 1.1, 4.2), P(2.0, 2.2, 4.6), width=0.62, slot="horn", mirror=True)
    tuft("Thigh_L", P(2.0, -1.0, 5.9), 3, mirror=True)
    b.box("Shin_L", P(2.05, 0.05, 2.65), (1.45, 1.4, 2.55), rot=(-25, 0, 0), bevel=0.16, slot="plum", mirror=True)
    b.trim("Shin_L", P(2.05, 0.45, 3.35), (1.6, 1.1, 0.16), rot=(-25, 0, 0), mirror=True)
    tuft("Shin_L", P(2.05, 0.55, 3.1), 3, mirror=True)
    b.box("Foot_L", P(2.0, -0.45, 1.25), (1.55, 1.7, 1.35), bevel=0.14, slot="plum", mirror=True)
    b.box("Foot_L", P(2.0, -0.2, 0.55), (1.7, 2.6, 1.1), bevel=0.16, slot="body_dark", mirror=True)
    b.trim("Foot_L", P(2.0, -0.45, 1.95), (1.7, 1.8, 0.2), mirror=True)
    b.spike("Foot_L", P(2.0, -1.2, 0.9), P(2.0, -2.0, 1.3), width=0.5, sides=4, slot="ivory", mirror=True)
    for dx in (-0.58, 0.0, 0.58):
        b.box("Toes_L", P(2.0 + dx, 1.95, 0.4), (0.5, 1.5, 0.78), bevel=0.08, slot="body", mirror=True)
        b.spike("Toes_L", P(2.0 + dx, 2.6, 0.42), P(2.0 + dx, 3.35, 0.1), width=0.46, sides=4, slot="ivory",
                mirror=True)

    # ---------------------------------------------------------------- Tail (curls up into an ember flame)
    segs = (
        ("Tail1", P(0, -2.95, 5.85), (2.6, 2.4, 2.5), -7, 2.1, 1.4),
        ("Tail2", P(0, -4.6, 5.2), (2.05, 2.1, 2.05), -9, 1.8, 1.2),
        ("Tail3", P(0, -6.1, 4.95), (1.6, 1.8, 1.6), 5, 1.5, 1.0),
        ("Tail4", P(0, -7.35, 5.3), (1.25, 1.55, 1.25), 32, 1.2, 0.8),
        ("Tail5", P(0, -8.0, 6.25), (0.95, 1.25, 0.95), 64, 0.0, 0.0),
    )
    for bone, c, s, pitch, ph, pw in segs:
        b.box(bone, c, s, rot=(pitch, 0, 0), bevel=0.16)
        b.box(bone, c + Vector((0, 0.05, -s[2] * 0.38)), (s[0] * 0.72, s[1] * 0.92, s[2] * 0.3), rot=(pitch, 0, 0),
              bevel=0.08, slot="belly_dark")
        if ph:
            plate(bone, -c.y + 0.05, c.z + s[2] * 0.38, ph * 0.95, base=pw * 1.15, top=pw * 0.36, pitch=pitch * 0.5)
    b.line("Tail1", [P(1.32, -2.5, 5.3), P(1.32, -3.1, 6.2), P(1.32, -3.7, 5.4)], 0.09, mirror=True)
    b.trim("Tail2", P(0.0, -4.6, 5.2), (2.15, 0.22, 2.15))
    b.trim("Tail3", P(0.0, -6.1, 4.95), (1.7, 0.2, 1.7))
    b.trim("Tail4", P(0.0, -7.35, 5.3), (1.35, 0.2, 1.35), rot=(32, 0, 0))
    # ember flame at the curled tip
    b.spike("Tail5", P(0, -8.15, 6.9), P(0, -8.45, 8.9), width=0.95, tip_width=0.0, slot="glow_amber", jitter=0.0)
    b.spike("Tail5", P(0.25, -8.1, 6.9), P(0.95, -8.3, 8.0), width=0.6, tip_width=0.0, slot="glow_ember", jitter=0.0)
    b.spike("Tail5", P(-0.25, -8.1, 6.9), P(-0.95, -8.3, 7.9), width=0.6, tip_width=0.0, slot="glow_ember", jitter=0.0)
    b.spike("Tail5", P(0, -8.0, 6.8), P(0, -7.6, 8.0), width=0.55, tip_width=0.0, slot="glow_eye", jitter=0.0)
    tuft("Tail3", P(0.8, -5.8, 5.9), 3, mirror=True)
    # vine wraps and leaf frills
    for bone, c, sz in (("Tail2", P(0, -4.6, 5.2), 2.25), ("Tail4", P(0, -7.35, 5.3), 1.45)):
        b.trim(bone, c + Vector((0, 0.45, 0)), (sz, 0.2, sz), slot="moss_dark", rot=(0, 0, 0))
    for i in range(3):
        leaf("Tail2", P(1.05, -3.9 - i * 0.55, 5.9 - i * 0.1), 1.1 - i * 0.15, yaw=0, pitch=-20, slot="moss", w=0.8,
             roll=38, mirror=True)
        leaf("Tail1", P(1.1, -2.6 - i * 0.55, 6.5), 1.3 - i * 0.2, yaw=0, pitch=-16, slot="moss_dark", w=0.9,
             roll=40, mirror=True)
    # leaf cape along the back
    for bone, f, z, h in (("Hips", -1.1, 7.65, 1.7), ("Spine", 0.2, 9.0, 1.9), ("Chest", 1.5, 10.0, 2.0)):
        for roll_, x_ in ((30, 1.15), (52, 1.7)):
            leaf(bone, P(x_, f, z - 0.15 * roll_ / 30), h - 0.3 * (roll_ - 30) / 22, yaw=0, pitch=-14, slot="moss",
                 w=1.1, roll=roll_, mirror=True)
    # brick armour panels (the signature layered detail)
    b.bricks("Spine", P(2.3, 0.3, 6.95), 4, 3, 0.62, 0.44, 0.12, axis="x", slot="body_dark", jitter=0.07, mirror=True)
    b.bricks("Hips", P(1.9, -1.0, 6.45), 3, 3, 0.62, 0.44, 0.12, axis="x", slot="body_dark", jitter=0.07, mirror=True)
    b.bricks("Thigh_L", P(3.0, -0.25, 4.55), 3, 3, 0.62, 0.44, 0.12, axis="x", slot="body_dark", jitter=0.07,
             rot=(31, 0, 0), mirror=True)
    b.bricks("Shin_L", P(2.85, 0.05, 2.65), 2, 3, 0.52, 0.38, 0.11, axis="x", slot="plum", jitter=0.07,
             rot=(-25, 0, 0), mirror=True)

