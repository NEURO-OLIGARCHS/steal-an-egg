"""Basaltitan, a walking causeway: a golem of hexagonal basalt columns gripping a beating lava heart.

Violet-black drums with lilac worn crowns, organ-pipe shoulders, column gauntlets and a stern lamp-lit face.
"""
from math import cos, pi, sin

from mathutils import Vector

from creatures._volcano_kit import Art, basis
from generators.blocks import P

PALETTE = {
    "basalt": "4a4060", "basalt_light": "665a82", "basalt_dark": "322b43", "crown": "a392c8", "crown_light": "cbbce6",
    "ink": "120e1a", "spark": "ffffff", "tusk": "e9def8", "moss": "8fbf4d", "moss_dark": "5a8a3c",
    "glow_lava": "ff5e14", "glow_hot": "ffc52e", "glow_core": "fff09a",
}
PIVOTS = {"Leg_F_L": P(1.3, -.2, 2.35), "Leg_F_R": P(-1.3, -.2, 2.35)}
R = .8


def build(b):
    a = Art(b)
    tones = ("basalt", "basalt_light", "basalt_dark")

    def drums(bone, base, top, r, cuts, tone=0, cap="crown", pair=False, spin=0):
        """A column split by its cooling joints. cuts are fractions, alternate drums are a touch slimmer."""
        p, q = Vector(base), Vector(top)
        marks = [0, *cuts, 1]
        for i, (s, t) in enumerate(zip(marks, marks[1:])):
            last = i == len(marks) - 2
            a.column(bone, p.lerp(q, s), p.lerp(q, t), r * (1 if (i + tone) % 2 else .955), tones[(tone + i) % 3], cap if last else tones[(tone + i + 1) % 3], pair=pair,
                     chip=.12 if last else .07, spin_=spin)

    # Torso: a packed bundle of columns with light in every joint.
    a.column("Body", (0, -.6, 3.45), (0, -.6, 5.9), 1.85, "glow_lava")
    for i, (x, f, z0, z1, cuts, cap) in enumerate((
            (1.23, .71, 2.35, 5.75, (.3, .72), "crown"), (1.23, -.71, 2.2, 6.5, (.45,), "crown"), (0, -1.42, 2.4, 7.0, (.25, .66), "crown_light"),
            (2.46, 0, 3.1, 6.15, (.5,), "crown"), (2.46, -1.42, 3.5, 6.75, (.4,), "crown_light"), (1.23, -2.13, 2.9, 6.2, (.35, .75), "crown"), (0, -2.84, 3.4, 5.75, (.55,), "crown"),
            (0, 1.42, 2.1, 3.15, (), "crown"), (0, 1.32, 5.25, 6.05, (), "crown"))):
        drums("Body", (x, f, z0), (x, f, z1), R, cuts, i, cap, x > 0)
    # Lava heart held by four stone talons.
    heart = Vector((0, 1.32, 4.2))
    a.blob("Body", heart, (.98, .8, 1.0), "glow_lava", e=.95, n=12, k=8)
    a.blob("Body", heart + Vector((0, .3, .05)), (.72, .62, .74), "glow_hot", e=.95, n=10, k=7)
    a.blob("Body", heart + Vector((0, .58, .1)), (.42, .42, .44), "glow_core", e=.95, n=8, k=6)
    for x, z in ((.95, .9), (.95, -.9)):
        a.horn("Body", [heart + Vector((x * 1.25, -.1, z * 1.2)), heart + Vector((x * 1.02, .62, z * .98)), heart + Vector((x * .42, .98, z * .5))], .32, ("basalt_dark", "basalt_light", "crown"), True, 6, 2)
    # Lava runs down the front joints.
    for pts in ([(.62, 1.42, 3.2), (.72, 1.5, 2.85), (.66, 1.44, 2.4)], [(1.2, 1.46, 5.55), (1.32, 1.46, 4.9), (1.18, 1.46, 4.35), (1.34, 1.46, 3.7)]):
        a.sweep("Body", pts, [.05, .11, .09, .03][:len(pts)], "glow_lava", True, n=4, ends=(0, 0), up=(0, 1, 0))

    # Organ-pipe shoulders.
    for i, (x, f, z, h, r, lean) in enumerate(((3.35, .55, 5.35, 1.75, .74, .3), (3.45, -.75, 5.3, 2.5, .78, .36), (4.45, -.05, 5.0, 1.35, .7, .62), (4.35, -1.35, 5.1, 1.85, .66, .6), (3.2, -1.95, 5.2, 1.7, .66, .34))):
        drums("Body", (x, f, z), (x + h * lean, f - .06 * h, z + h), r, (.45,) if h > 1.5 else (), i + 1, "crown_light" if i in (1, 3) else "crown", True)
    a.blob("Body", (3.75, -.5, 5.35), (1.05, 1.2, .55), "glow_lava", True, .8, 10, 6)

    # Arms: slim upper drum, burning elbow, huge column gauntlet.
    a.column("Body", (3.95, .0, 5.4), (4.3, .3, 4.1), .68, "basalt_dark", "basalt", pair=True)
    a.blob("Body", (4.35, .38, 3.95), (.62, .62, .55), "glow_lava", True, .9, 10, 6)
    top, low = Vector((4.38, .45, 3.9)), Vector((4.42, 1.15, 1.55))
    d = (low - top).normalized()
    s, u, n = basis(d, (0, 1, 0))
    drums("Body", top + d * .1, low, .82, (.5,), 1, "basalt_dark", True)
    for i in range(6):
        q = 2 * pi * (i + .5) / 6
        o = (s * cos(q) + u * sin(q)) * .98
        lift = (.0, .32, -.22, .18, -.1, .38)[i]
        a.column("Body", low + o + d * .15, top + o - d * (lift - .28), .46, tones[i % 3], "crown_light" if i % 2 else "crown", pair=True)
    a.column("Body", low, low + d * .4, 1.15, "glow_lava", pair=True)
    for i in range(3):
        c = low + Vector((-.62 + .62 * i, .32 - .1 * abs(i - 1), -.25))
        a.column("Body", c + Vector((0, 0, .1)), c + Vector((0, .28, -.95)), .37, tones[(i + 1) % 3], "crown", pair=True)
    a.column("Body", low + Vector((-.75, -.35, -.1)), low + Vector((-1.05, .1, -.85)), .32, "basalt_light", "crown", pair=True)

    # Legs and stepped feet.
    drums("Leg_F_L", (1.3, -.2, 2.75), (1.42, -.1, .7), 1.0, (.55,), 0, "basalt_dark", True)
    a.column("Leg_F_L", (1.42, -.1, 1.5), (1.42, -.1, 1.62), 1.06, "glow_lava", pair=True)
    a.column("Leg_F_L", (1.45, .05, .0), (1.45, .05, .85), 1.22, "basalt_dark", "basalt", pair=True)
    for x, f, h, r in ((.82, 1.0, .55, .46), (1.62, 1.22, .68, .5), (2.36, .75, .5, .44)):
        a.column("Leg_F_L", (x, f, 0), (x, f, h), r, "basalt", "crown", pair=True)
    a.column("Leg_F_L", (2.05, -.2, 1.35), (2.25, -.15, 2.35), .42, "basalt_light", "crown_light", pair=True)

    # Head: one great drum with a jutting jaw and a broken crown of columns.
    a.column("Head", (0, .55, 5.9), (0, .55, 8.35), 1.85, "basalt", "basalt_light", chip=.1)
    a.column("Head", (0, .85, 5.72), (0, .85, 6.55), 1.78, "basalt_light", "crown", chip=.1)
    for i, (x, f, h, r) in enumerate(((0, -.35, 1.6, .62), (.98, -.55, 1.15, .56), (.55, .62, .75, .52), (1.45, .25, .62, .42))):
        a.column("Head", (x, f, 8.0), (x * 1.08, f - .1 * h, 8.3 + h), r, tones[(i + 2) % 3], "crown_light" if i % 2 else "crown", pair=x > 0)
    a.column("Head", (0, .7, 7.9), (0, .7, 8.75), .5, "basalt_dark", "crown")
    a.eyes("Head", (.86, 2.17, 7.35), (.1, 1, .02), .64, .6, iris=("glow_lava", "glow_hot"), skin="basalt_dark", lid=.3, slope=.5, look=(-.06, -.02), white="glow_hot", pupil=(.24, .5), iris_size=(.66, .82), rim="ink", e=.7)
    a.b.box("Head", P(0, 2.3, 7.82), (3.25, .62, .42), rot=(-6, 0, 0), bevel=.1, slot="basalt_light")
    a.b.box("Head", P(0, 2.36, 8.05), (1.9, .5, .3), rot=(-6, 0, 0), bevel=.08, slot="crown")
    a.b.box("Head", P(0, 2.26, 7.12), (.42, .4, .6), rot=(6, 0, 0), bevel=.1, slot="basalt_light")
    crack = [(-1.05, 2.42, 6.32), (-.72, 2.46, 6.12), (-.4, 2.47, 6.3), (0, 2.48, 6.08), (.4, 2.47, 6.3), (.72, 2.46, 6.12), (1.05, 2.42, 6.32)]
    a.sweep("Head", crack, [.06, .11, .11, .12, .11, .11, .06], "glow_hot", n=4, ends=(0, 0), up=(0, 1, 0))
    a.horn("Head", [(.98, 2.35, 5.98), (1.05, 2.62, 6.3), (1.0, 2.55, 6.8)], .26, ("tusk", "crown_light"), True, 6, 2)
    # Moss on the cool side and one brave ember bloom.
    for x, f, z, w, h in ((-3.98, -.86, 7.84, .55, .5), (-1.23, -.71, 6.52, .45, .4), (2.46, -1.42, 6.77, .5, .42), (-.55, .55, 9.06, .36, .3)):
        a.blob("Body" if z < 9 else "Head", (x, f, z), (w, h, .17), "moss", e=.8, n=9, k=5)
        a.blob("Body" if z < 9 else "Head", (x + w * .55, f + h * .5, z - .12), (w * .42, h * .42, .22), "moss_dark", e=.8, n=7, k=4)
    a.sweep("Head", [(-.55, .55, 9.1), (-.6, .6, 9.5), (-.5, .62, 9.85)], [.07, .06, .05], "moss_dark", n=5, ends=(0, 0))
    for i in range(5):
        q = 2 * pi * i / 5
        a.leaf("Head", (-.5, .62, 9.85), (-.5 + cos(q) * .42, .62 + sin(q) * .42, 10.12), .17, (0, 0, 1), ("glow_hot", "glow_lava", "glow_lava"), .08)
    a.finish()
