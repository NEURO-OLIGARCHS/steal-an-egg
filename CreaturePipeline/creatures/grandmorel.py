"""Grand Morel - Freak Valley guardian. A shaggy teal mushroom monarch: huge rose-red spotted cap on a grinning cream
face, gold regalia, glowing spore-bulb tail. Upright waddler (biped family).

Authoring frame: x lateral, f forward (faces +f), z up, feet on z = 0, 1 unit = 1 stud. Left (_L) shapes at +x, mirror=True.
"""
import math, random
from mathutils import Vector
from generators.blocks import P

NAME = "GrandMorel"
FAMILY = "biped"

PALETTE = {
    "cap": "e5365f", "cap_dark": "a81f55", "gill": "d9a4ec", "spot": "fff1dc",
    "fur": "34c9b4", "fur_dark": "1d8f94", "fur_light": "7febd2",
    "face": "ffe6c4", "face_shade": "efc196", "cheek": "ff8db3", "white": "fffaf0", "pupil": "2b1a3d",
    "brow": "5a2f86", "mouth": "6a1c43", "tongue": "ec5a78", "ivory": "fff6df",
    "gold": "ffc233", "gold_dark": "d79a1d", "plum": "4a2a78",
    "glow_spore": "7dfff0", "glow_gem": "ff82cf", "glow_eye": "fff07a",
}

PIVOTS = {
    "Root": (0, 0, 0), "Hips": (0, -0.2, 5.0), "Spine": (0, 0.0, 6.3), "Chest": (0, 0.2, 7.6),
    "Neck": (0, 0.3, 9.7), "Head": (0, 0.6, 10.3), "Jaw": (0, 2.0, 9.75), "Crest": (0, 0.6, 13.1),
    "Tail1": (0, -2.6, 5.0), "Tail2": (0, -3.8, 5.3),
    "Arm_L": (3.6, 0.3, 9.1), "Forearm_L": (4.4, 0.5, 7.6), "Hand_L": (4.6, 0.8, 6.3),
    "Thigh_L": (2.0, -0.2, 4.8), "Shin_L": (2.1, 0.6, 3.2), "Foot_L": (2.1, 0.0, 1.55), "Toes_L": (2.1, 2.0, 0.6),
}

MOTION = {
    "design_speed_run": 12.0, "design_speed_walk": 3.0,
    "stride_run": 2.3, "stride_walk": 1.4,
    "bob_run": 0.34, "bob_walk": 0.2,
    "lean_run": 7.0, "roar_jaw": 30.0, "weight": 1.4,
    "toe_reach": 2.3, "foot_flex": 0.55, "crest_bounce": 1.0,
}

FX = [
    {"name": "Crown", "bone": "Crest", "pos": (0, -0.5, 18.5), "dir": (0, 0, 1)},
    {"name": "Mouth", "bone": "Jaw", "pos": (0, 3.2, 9.7), "dir": (0, 1, 0)},
    {"name": "FootL", "bone": "Foot_L", "pos": (2.1, 0.8, 0.1), "dir": (0, 0, 1)},
    {"name": "FootR", "bone": "Foot_R", "pos": (-2.1, 0.8, 0.1), "dir": (0, 0, 1)},
    {"name": "TailTip", "bone": "Tail2", "pos": (0, -5.0, 6.4), "dir": (0, 0, 1)},
    {"name": "Back", "bone": "Chest", "pos": (0, -0.5, 10.0), "dir": (0, 0, 1)},
    {"name": "Gem", "bone": "Chest", "pos": (0, 3.4, 8.6), "dir": (0, 1, 0)},
    {"name": "Impact", "bone": "Root", "pos": (0, 5.4, 0.4), "dir": (0, 0, 1)},
]

# Runtime effect look (read by Content/Rig). rates / levels are {idle, alert, chase}.
STYLE = {
    "ambient": [
        {"name": "CapSpores", "anchor": "Crown", "color": "7dfff0", "size": 1.0, "speed": [1.2, 3.2], "life": [1.4, 2.4],
         "accel": [0, 1.0, 0], "spread": 55, "rates": [6, 6, 15]},
        {"name": "TailSpores", "anchor": "TailTip", "color": "ff82cf", "size": 0.9, "speed": [1.5, 3.5], "life": [1.0, 1.8],
         "accel": [0, 1.4, 0], "spread": 40, "rates": [5, 5, 14]},
        {"name": "BurstSpores", "anchor": "Back", "color": "b9fff2", "size": 0.9, "speed": [3, 8], "life": [.9, 1.6],
         "accel": [0, 0.8, 0], "spread": 70, "rates": [0, 30, 20]},
    ],
    "dust": {"color": "c8a6ea"},
    "roar": {"anchor": "Mouth", "color": "9ffff0", "ring": "7dfff0", "size": 1.7},
    "impact": {"anchor": "Impact", "color": "ff9ad8", "ring": "ffa8dc"},
    "light": {"anchor": "Gem", "color": "ff9ad8", "range": 16, "levels": [0.8, 2.8, 2.2]},
}


def build(b):
    rng = random.Random(7)

    def tuft(bone, base, direction, length, width, slot, mirror=False):
        d = Vector(direction).normalized()
        b.spike(bone, base, base + d * length, width=width, sides=4, tip_width=0.0, slot=slot, jitter=0.08, mirror=mirror)

    def shag(bone, cx, cf, cz, rx, rf, n, length, width, z_spread=0.0, droop=0.5, start=0.0, arc=math.tau, mirror=False):
        """Fur tufts scattered around an elliptical band, pointing out and slightly down."""
        for i in range(n):
            a = start + arc * (i + rng.uniform(-0.3, 0.3)) / n
            x, f = cx + rx * math.sin(a), cf + rf * math.cos(a)
            z = cz + rng.uniform(-z_spread, z_spread)
            out = Vector((math.sin(a) * rx, -math.cos(a) * rf, 0)).normalized()
            slot = ("fur_light", "fur", "fur_dark")[i % 3]
            tuft(bone, P(x, f, z) - out * 0.35, out + Vector((0, 0, -droop)), length * 0.78 * rng.uniform(0.8, 1.2), width * 1.15, slot, mirror)

    # ------------------------------------------------------------ torso
    b.box("Hips", P(0, -0.2, 5.2), (6.2, 5.4, 2.4), bevel=0.5, slot="fur_dark")
    b.box("Hips", P(0, -2.4, 5.0), (2.4, 1.2, 1.9), bevel=0.35, slot="fur_dark")  # tail root
    shag("Hips", 0, -0.2, 4.6, 3.2, 2.8, 11, 1.6, 1.1, z_spread=0.5, droop=0.9)
    b.box("Spine", P(0, 0.0, 6.9), (7.0, 5.9, 2.2), bevel=0.55, slot="fur")
    b.box("Spine", P(0, 2.75, 6.7), (4.6, 0.55, 3.6), bevel=0.22, slot="face", jitter=0.02)       # belly plate
    b.trim("Spine", P(0, 3.05, 7.9), (4.8, 0.2, 0.18), slot="gold")
    b.trim("Spine", P(0, 3.05, 5.55), (4.8, 0.2, 0.18), slot="gold")
    for k, z in enumerate((7.15, 6.45, 5.8)):
        b.cyl("Spine", P(0, 3.18, z), Vector((0, -1, 0)), 0.3, 0.3, sides=8, slot="gold")      # monarch buttons
    shag("Spine", 0, 0.0, 6.9, 3.6, 3.0, 12, 1.8, 1.2, z_spread=0.7, droop=0.8)
    b.box("Chest", P(0, 0.2, 8.5), (7.8, 5.9, 2.4), bevel=0.6, slot="fur")
    b.box("Chest", P(0, -2.6, 8.6), (5.2, 1.4, 2.0), bevel=0.4, slot="fur_dark")               # hump behind the ruff
    shag("Chest", 0, 0.2, 8.4, 4.0, 3.0, 14, 1.9, 1.3, z_spread=0.8, droop=0.7)
    # gold collar with a heart gem
    for i in range(14):
        a = math.tau * i / 14
        b.box("Chest", P(2.9 * math.sin(a), 0.4 + 2.3 * math.cos(a), 9.75), (1.1, 1.0, 0.42),
              rot=(0, 0, -math.degrees(a)), bevel=0.1, slot="gold")
    b.gem("Chest", P(0, 3.2, 9.1), (1.2, 0.7, 1.5), slot="glow_gem")
    b.box("Chest", P(0, 3.0, 9.1), (1.7, 0.4, 2.0), bevel=0.14, slot="gold_dark")
    # ------------------------------------------------------------ neck, head and face
    b.box("Neck", P(0, 0.3, 9.9), (4.8, 4.2, 1.3), bevel=0.4, slot="fur_light")
    b.box("Head", P(0, 0.6, 11.1), (6.4, 5.0, 4.2), bevel=0.6, slot="face")
    b.box("Head", P(0, 2.2, 9.45), (3.7, 1.7, 0.55), bevel=0.1, slot="mouth", jitter=0.0)          # mouth cavity
    b.box("Head", P(0, 3.1, 10.0), (4.2, 0.3, 0.45), bevel=0.05, slot="mouth", jitter=0.0)         # wide grin
    for s_ in (1, -1):
        b.box("Head", P(1.55 * s_, 3.15, 11.55), (2.2, 0.5, 2.3), bevel=0.25, slot="white", jitter=0.0)
        b.box("Head", P(1.7 * s_, 3.45, 11.95), (1.25, 0.35, 1.45), bevel=0.14, slot="pupil", jitter=0.0)  # looking up
        b.box("Head", P(1.95 * s_, 3.7, 12.35), (0.45, 0.2, 0.45), bevel=0.04, slot="glow_eye", jitter=0.0)
        b.box("Head", P(1.6 * s_, 3.2, 12.95), (2.3, 0.45, 0.5), rot=(0, -16 * s_, 0), bevel=0.14, slot="brow")
        b.cyl("Head", P(2.55 * s_, 3.1, 10.35), Vector((0, -1, 0)), 0.5, 0.3, sides=8, slot="cheek", jitter=0.02)
        b.box("Head", P(3.35 * s_, 0.5, 11.0), (0.7, 2.4, 2.0), bevel=0.22, slot="face_shade")   # ears
    b.box("Head", P(0, 3.3, 10.75), (0.95, 0.6, 0.8), bevel=0.18, slot="face_shade")             # nose
    b.box("Head", P(0, -2.0, 10.6), (5.8, 1.3, 3.6), bevel=0.45, slot="fur_light")               # nape fur
    shag("Head", 0, -0.4, 10.6, 3.0, 2.6, 9, 1.3, 1.0, z_spread=1.2, droop=0.4, start=math.pi * 0.55, arc=math.pi * 0.9)
    for x, z in ((-1.9, 8.9), (0.0, 9.6), (1.9, 8.9)):                                           # glowing spore pods on the back
        b.cyl("Chest", P(x, -3.0, z), Vector((0, 1, 0)), 0.65, 0.5, sides=8, slot="gold")
        b.gem("Chest", P(x, -3.5, z), (1.0, 0.9, 1.1), slot="glow_spore")
    b.box("Jaw", P(0, 2.5, 9.3), (4.2, 2.2, 1.0), bevel=0.32, slot="face_shade")
    b.box("Jaw", P(0, 2.55, 9.78), (2.7, 1.6, 0.3), bevel=0.06, slot="tongue", jitter=0.02)
    b.box("Jaw", P(1.05, 3.4, 9.95), (0.65, 0.4, 0.85), bevel=0.05, slot="ivory", jitter=0.0)   # the one tooth
    # ------------------------------------------------------------ cap (Crest): a domed, chunky mushroom cap
    cx, cf = 0, -0.7
    layers = [(13.9, 1.9, 11.0, 10.4, "cap_dark"), (15.2, 1.7, 9.8, 9.2, "cap"), (16.3, 1.4, 7.8, 7.4, "cap"),
              (17.1, 1.0, 5.0, 4.8, "cap")]
    for z, h, w, d, slot in layers:
        b.box("Crest", P(cx, cf, z), (w, d, h), bevel=0.5, slot=slot)
    b.box("Crest", P(cx, cf, 13.1), (10.2, 9.6, 0.3), bevel=0.05, slot="gill", jitter=0.05)
    for i in range(9):                                       # gill fringe under the front rim
        b.box("Crest", P(-4.4 + 1.1 * i, cf + 4.8, 12.95), (0.65, 0.5, 0.5), bevel=0.06, slot="gill", jitter=0.05)
    b.trim("Crest", P(cx, cf + 5.25, 13.25), (11.1, 0.28, 0.34))
    b.trim("Crest", P(cx, cf - 5.25, 13.25), (11.1, 0.28, 0.34))
    b.trim("Crest", P(5.55, cf, 13.25), (0.28, 10.5, 0.34))
    b.trim("Crest", P(-5.55, cf, 13.25), (0.28, 10.5, 0.34))
    Z, Y, X = Vector((0, 0, 1)), Vector((0, -1, 0)), Vector((1, 0, 0))
    spots = [  # (x, f, z, radius, axis, slot)
        (-2.7, cf + 5.2, 14.0, 1.0, Y, "spot"), (2.9, cf + 5.2, 13.9, 0.7, Y, "spot"),
        (0.2, cf + 4.6, 15.3, 1.0, Y, "spot"), (-2.9, cf + 4.6, 15.1, 0.6, Y, "spot"),
        (2.6, cf + 4.6, 15.4, 0.5, Y, "glow_spore"),
        (-0.9, cf + 3.7, 16.4, 0.75, Y, "spot"), (1.8, cf + 3.7, 16.3, 0.45, Y, "spot"),
        (5.5, cf - 0.8, 14.0, 1.0, X, "spot"), (-5.5, cf + 0.6, 14.1, 0.65, -X, "glow_spore"),
        (4.9, cf + 1.6, 15.3, 0.65, X, "spot"), (-4.9, cf - 1.4, 15.3, 0.9, -X, "spot"),
        (1.5, cf - 5.2, 14.0, 1.0, -Y, "spot"), (-2.4, cf - 5.2, 13.9, 0.6, -Y, "glow_spore"),
        (1.3, cf + 0.3, 17.65, 1.05, Z, "spot"), (-1.4, cf + 1.0, 17.65, 0.5, Z, "glow_spore"),
        (-0.8, cf - 1.0, 17.65, 0.55, Z, "spot"),
    ]
    for x, f, z, r, axis, slot in spots:
        b.cyl("Crest", P(x, f, z), axis, r, 0.35, sides=10, slot=slot, jitter=0.0 if slot.startswith("glow") else 0.03)
    b.gem("Crest", P(0, cf + 0.2, 17.9), (1.1, 1.1, 1.5), slot="glow_gem")
    # ------------------------------------------------------------ arms
    b.box("Arm_L", P(4.3, 0.35, 8.6), (2.3, 2.5, 2.7), bevel=0.45, slot="fur", mirror=True)
    b.box("Arm_L", P(5.0, 0.3, 9.45), (2.6, 2.8, 0.75), bevel=0.25, slot="gold", mirror=True)          # epaulet
    shag("Arm_L", 4.5, 0.4, 8.3, 1.3, 1.2, 6, 1.3, 0.9, z_spread=0.6, droop=1.0, mirror=True)
    b.box("Forearm_L", P(4.65, 0.7, 7.1), (2.0, 2.1, 2.2), bevel=0.4, slot="fur_dark", mirror=True)
    b.box("Forearm_L", P(4.65, 0.75, 6.4), (2.35, 2.4, 0.4), bevel=0.1, slot="gold", mirror=True)
    b.box("Hand_L", P(4.8, 1.2, 5.5), (2.3, 2.4, 1.9), bevel=0.55, slot="fur_light", mirror=True)
    for dx in (-0.65, 0.0, 0.65):
        b.spike("Hand_L", P(4.8 + dx, 2.1, 5.3), P(4.8 + dx * 1.2, 3.0, 5.0), width=0.5, slot="ivory", mirror=True)
    # ------------------------------------------------------------ legs
    b.box("Thigh_L", P(2.1, 0.15, 4.1), (2.7, 2.8, 2.1), bevel=0.45, slot="fur_dark", mirror=True)
    shag("Thigh_L", 2.1, 0.15, 4.2, 1.5, 1.4, 5, 1.2, 0.9, z_spread=0.4, droop=1.2, mirror=True)
    b.box("Shin_L", P(2.1, 0.4, 2.55), (2.3, 2.3, 1.8), bevel=0.4, slot="fur", mirror=True)
    b.box("Shin_L", P(2.1, 0.35, 1.85), (2.7, 2.7, 0.4), bevel=0.1, slot="gold", mirror=True)
    b.box("Foot_L", P(2.1, 0.7, 0.8), (3.0, 3.0, 1.5), bevel=0.45, slot="gold", mirror=True)
    b.box("Foot_L", P(2.1, 0.7, 1.52), (3.1, 3.1, 0.22), bevel=0.05, slot="gold_dark", mirror=True)
    b.box("Toes_L", P(2.1, 2.3, 0.5), (2.8, 1.5, 1.0), bevel=0.35, slot="gold_dark", mirror=True)
    # ------------------------------------------------------------ tail: a little glowing mushroom
    b.box("Tail1", P(0, -3.1, 5.1), (1.9, 2.0, 1.8), bevel=0.4, slot="fur_dark")
    b.box("Tail2", P(0, -4.4, 5.4), (1.5, 1.6, 1.5), bevel=0.35, slot="fur_light")
    b.box("Tail2", P(0, -4.9, 6.4), (2.6, 2.6, 0.6), bevel=0.25, slot="cap")
    b.box("Tail2", P(0, -4.9, 6.85), (1.7, 1.7, 0.45), bevel=0.2, slot="cap")
    b.gem("Tail2", P(0, -4.9, 7.3), (1.1, 1.1, 1.0), slot="glow_spore")
