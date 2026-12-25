"""ButtonSnout, an original Plush World piglet: quilted satin, a giant button for a nose and polka-dot ears."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "satin": "ff9fb6", "satin_light": "ffc0cd", "satin_dark": "ec7896", "satin_deep": "c9527a", "cream": "fff2de", "cream_shade": "f0d9bd",
    "button": "ff4f7f", "button_light": "ff86a4", "hole": "7a1f4d", "thread": "fff6e6", "mint": "7fe0c5", "mint_light": "b8f5e2", "mint_dark": "45b89c",
    "ink": "331a38", "white": "fffaf6", "iris": "7a4bc0", "iris_light": "c79bff", "spark": "ffffff", "mouth": "8a2c55", "tongue": "ff6d8c",
    "gold": "ffcf5e", "hoof": "8f4a7a",
}
PIVOTS = {"Leg_F_L": P(1.0, .75, 1.45), "Leg_F_R": P(-1.0, .75, 1.45), "Leg_B_L": P(1.05, -1.5, 1.45), "Leg_B_R": P(-1.05, -1.5, 1.45)}


def build(b):
    k = Kit(b)
    for leg, f in (("Leg_F_L", .75), ("Leg_B_L", -1.5)):
        x = PIVOTS[leg].x
        k.soft(leg, (x, f, .98), (.62, .66, .88), "satin", 2.7, 3, pair=True)
        k.soft(leg, (x, f + .06, .3), (.6, .66, .31), "mint", 3, 3, pair=True)
        k.band(leg, (x, f, .62), (0, 0, 1), "thread", .08, .03, 10, up=(0, 1, 0), pair=True)

    # Pillow body: quilted diamonds pinned with little buttons, cream tummy.
    k.soft("Body", (0, -.45, 2.95), (1.9, 2.2, 1.75), "satin", 2.6, 5,
           paint=lambda x, f, z: "cream" if z < -.7 else "satin_light" if z > .78 else None)
    nodes = {}
    for i in range(-2, 3):
        for j in range(4):
            a = math.radians(i * 36 + (18 if j % 2 else 0))
            if abs(a) < 1.6:
                nodes[i, j] = k.on("Body", (0, .3 - j * .62, 2.95), (math.sin(a), 0, math.cos(a)))
    for (i, j), (p, n) in nodes.items():
        for step in ((i, j + 1), (i + (1 if j % 2 else -1), j + 1)):
            if step in nodes:
                q, m = nodes[step]
                k.crease("Body", [p, p.lerp(q, .33), p.lerp(q, .67), q], .055, "satin_dark", .015, (n + m), 3, ends=1)
        k.disc("Body", p, n, .13, .13, "gold" if (i + j) % 2 else "mint", .1, 7)

    # Round head with a seam, cheeks and the button snout.
    k.soft("Body", (0, 1.55, 4.75), (1.85, 1.45, 1.6), "satin", 2.7, 5, paint=lambda x, f, z: "satin_light" if z > .7 else None)
    k.stitches("Body", [(0, 3, 5.75), (0, 2.6, 6.2), (0, 2, 6.6), (0, 1.2, 6.7), (0, .4, 6.4)], "thread", (0, .3, 1), (.24, .08), .2, across=True)
    k.crease("Body", [(0, 3, 5.6), (0, 2.6, 6.0), (0, 2, 6.4), (0, 1.2, 6.5), (0, .3, 6.2)], .045, "satin_deep", 0, (0, .3, 1), 4)
    k.soft("Body", (0, 2.85, 4.45), (.98, .5, .86), "satin_dark", 2.5, 4)
    snout = Vector((0, 3.24, 4.5))
    face = Vector((0, 1, .06)).normalized()
    k.disc("Body", snout, face, 1.06, .98, "button", .3, 16, edge="button_light", chamfer=.13, sink=.2)
    k.disc("Body", snout + face * .29, face, .76, .69, "button_light", .05, 14, plain=True)
    k.disc("Body", snout + face * .325, face, .69, .62, "button", .05, 14, plain=True)
    for s in (-1, 1):
        k.disc("Body", snout + face * .37 + Vector((.29 * s, 0, 0)), face, .15, .24, "hole", .04, 10, plain=True)
    k.tube("Body", [snout + face * .36 + Vector((-.29, 0, .08)), snout + face * .5 + Vector((0, 0, .1)), snout + face * .36 + Vector((.29, 0, .08))], [.06, .07, .06], ["thread"], 5)
    k.tube("Body", [snout + face * .36 + Vector((-.29, 0, -.1)), snout + face * .5 + Vector((0, 0, -.08)), snout + face * .36 + Vector((.29, 0, -.1))], [.06, .07, .06], ["thread"], 5)
    k.crease("Body", [(-.85, 3, 3.62), (-.45, 3, 3.42), (0, 3, 3.38), (.45, 3, 3.42), (.95, 3, 3.72)], .065, "mouth", .02)
    k.decal("Body", (.3, 2.8, 3.32), (0, 1, -.3), .22, .2, "tongue", .1, 8)
    p, n = k.on("Body", (0, 1.6, 5.35), (.88, 1, 0))
    k.eye("Body", (p.x, p.y - .12, p.z), (.52, 1, .06), .52, .62, white="white", tilt=3, look=(-.05, 0), gaze=.8, lash=.8)
    k.brow("Body", (p.x + .02, p.y - .12, p.z + .84), (.52, 1, .3), .34, .09, "satin_deep", -16)
    q, m = k.on("Body", (0, 1.7, 4.45), (1, .62, 0))
    k.disc("Body", q, m, .36, .24, "button_light", .05, 10, pair=True, plain=True)
    for i in (-1, 0, 1):
        k.stitches("Body", [q + Vector((-.12 * i, .16 * i, -.16)), q + Vector((-.12 * i, .16 * i, .16))], "button", m, (.2, .06), .1, lift=.09, pair=True)

    # Folded satin ears lined with polka-dot cotton.
    for s, z in ((1, 0), (-1, -.12)):
        root, tip = Vector((1.05 * s, 1.35, 5.95)), Vector((2.3 * s, 2.3, 7.25 + z * 5))
        k.leaf("Body", root, tip, .7, (-.1 * s, 1, .05), ("satin", "satin_dark", "satin_dark"), .3, belly=.42)
        k.leaf("Body", root.lerp(tip, .1) + Vector((0, .3, 0)), root.lerp(tip, .92) + Vector((0, .2, 0)), .48, (-.1 * s, 1, .05), ("mint_light", "mint", "mint_dark"), .16, belly=.42)
        for t, w in ((.32, .22), (.36, -.24), (.58, .04), (.52, .34), (.76, -.06)):
            d = (tip - root).normalized()
            side = d.cross(Vector((-.1 * s, 1, .05))).normalized()
            q, m = k.cast("Body", root.lerp(tip, t) + side * w + Vector((0, 4, 0)), (0, -1, 0))
            if q is not None:
                k.disc("Body", q, m, .1, .1, "white", .03, 6, plain=True)

    # Bow at the nape, heart patch and a ribbon curl for a tail.
    for s in (1, -1):
        k.soft("Body", (.78 * s, .15, 5.75 + .1), (.62, .26, .46), "mint", 2.3, 3, (0, -18 * s, 0), warp=lambda x, f, z, s=s: (x, f, z * (.62 + .45 * x * s)))
        k.leaf("Body", (.15 * s, .0, 5.7), (.85 * s, -.55, 4.75), .26, (0, -1, .5), ("mint", "mint_dark", "mint_dark"), .1)
    k.soft("Body", (0, .1, 5.85), (.27, .3, .3), "mint_dark", 2.6, 2)

    def heart(a):
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        return x / 17, y / 17
    pts = [heart(2 * math.pi * i / 14) for i in range(14)]
    for s in (1, -1):
        c = Vector((1.9 * s, -.6, 2.55))
        k.cell("Body", [c + Vector((0, x * .62, y * .62)) for x, y in pts], (s, 0, 0), "cream", .09, "cream_shade", dome=.04, inset=.9)
        ring = [c + Vector((0, x * .78, y * .78 - .02)) for x, y in pts + pts[:1]]
        k.stitches("Body", ring, "button", (s, 0, 0), (.18, .065), .15)
    coil = []
    for i in range(19):
        a = i / 18 * 2 * math.pi * 1.75
        q = .42 - .012 * i
        coil.append((math.sin(a) * q, -2.55 - i * .055, 3.55 + q - math.cos(a) * q + i * .02 - .1))
    k.tube("Body", coil, [.17] * 14 + [.15, .13, .11, .08, .04], ["satin_dark", "satin"], 6)
