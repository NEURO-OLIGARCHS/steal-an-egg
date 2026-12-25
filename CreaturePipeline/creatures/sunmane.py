"""Suncrest (asset key Sunmane), a proud savanna ostrich with a radiant sun-ray crest and a beaded tribal collar."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit, oval

PALETTE = {
    "plume": "7c2f35", "plume_light": "a8433c", "plume_dark": "54202d", "ember": "e2623a", "cream": "fff1d3", "cream_shade": "f3cf9c", "ochre": "ffb63c",
    "skin": "f59b74", "skin_light": "ffbd96", "skin_shade": "d9744f", "bill": "ffcb58", "bill_shade": "e0922f", "claw": "5a2a30",
    "teal": "18b0a8", "teal_light": "5fe6d2", "teal_dark": "0f7b80", "gold": "f2ab2e", "gold_light": "ffe07c", "gold_dark": "b96c20", "clay": "d1492e",
    "ink": "28172a", "white": "ffffff", "iris": "d8741a", "iris_light": "ffd650", "spark": "ffffff", "cheek": "ff7f6b", "mouth": "7a2b35",
    "glow_sun": "ffc02e", "glow_core": "fff0a0",
}
PIVOTS = {"Leg_F_L": (1.0, -.25, 3.3), "Leg_F_R": (-1.0, -.25, 3.3)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))
RED, DARK, FIRE = ("plume_light", "plume", "ember"), ("plume", "plume_dark", "plume_light"), ("plume_light", "plume", "ochre")
SNOW, DAWN = ("cream", "cream_shade", "cream"), ("cream", "cream_shade", "ochre")


def build(b):
    k = Kit(b)
    B = "Body"

    # Round feathered body.
    k.block(B, (0, -.45, 4.35), (3.7, 4.3, 3.1), "plume", 1.2, 2, (6, 0, 0), bot=.86, bands=((.34, "plume_dark"),))
    for row, (z, rx, rf, n, tone, l) in enumerate(((3.75, 1.72, 2.0, 11, (DARK, RED), 1.05), (4.7, 1.62, 1.85, 10, (RED, FIRE), 1.1))):
        for i in range(n):
            a = radians(-215 + 250 * (i + .5) / n)
            out = Vector((cos(a), sin(a), 0))
            p = Vector((out.x * rx, -.45 + out.y * rf, z))
            k.quill(B, p, p + out * .42 + Vector((0, -.25, -l)), .36, out + Vector((0, 0, .3)), tone[i % 2], .13)

    # Wing plumes: three soft layers that sweep up and back.
    for i, (p, q, w, tone) in enumerate((((1.6, .55, 5.05), (2.3, -2.65, 5.75), .44, DAWN), ((1.75, .6, 4.65), (2.75, -2.6, 4.8), .46, SNOW), ((1.75, .55, 4.2), (2.75, -2.25, 3.85), .44, DAWN),
                                         ((1.72, .85, 4.95), (2.35, -1.35, 5.3), .44, RED), ((1.85, .9, 4.5), (2.65, -1.2, 4.4), .46, FIRE), ((1.72, 1.1, 4.85), (2.15, -.2, 4.75), .42, DARK))):
        k.quill(B, p, q, w, (1, .1, .25), tone, .15, True)
    # Tail fan.
    for i in range(5):
        x = (i - 2) * .5
        k.quill(B, (x * .8, -2.25, 4.75), (x * 2.5, -3.85 + .2 * abs(i - 2), 6.55 - .5 * abs(i - 2)), .5, (0, -1, -.35), DAWN if i % 2 == 0 else SNOW, .15)
    for x in (-.8, 0, .8):
        k.quill(B, (x * .7, -2.4, 4.35), (x * 1.8, -3.75, 5.0 - .2 * abs(x)), .46, (0, -1, -.4), FIRE, .14)

    # Bare neck rising out of a cream ruff.
    neck = [Vector((0, 1.25, 4.8)), Vector((0, 1.95, 5.7)), Vector((0, 2.05, 6.9)), Vector((0, 2.0, 8.4))]
    k.limb(B, neck, [(.95, .95), (.7, .72), (.6, .62), (.62, .62)], ["skin_shade", "skin", "skin"], 2, corner=.7)
    k.fringe(B, (0, 1.45, 5.15), (1.05, .95), (-40, 320), 11, .85, .34, (SNOW, DAWN), .75, .13)

    # Tribal collar: stacked rings and a hanging row of enamel teeth.
    for t, r_, h, tone in ((.02, 1.14, .26, "gold"), (.24, 1.05, .22, "teal"), (.44, .97, .2, "clay"), (.62, .9, .2, "gold"), (.8, .84, .18, "teal_light")):
        k.collar(B, Vector((0, 1.86, 5.62)) + Vector((0, .1, 1)) * t, (0, .3, 1), r_, h, tone, 14)
    for i in range(7):
        a = radians(-15 + 210 * i / 6)
        out = Vector((cos(a), sin(a), 0))
        with k.on((out.x * 1.18, 1.84 + out.y * 1.16, 5.58 - .3 * out.y), (out.x, out.y, .45)):
            k.panel(B, [(-.25, .12), (-.2, -.34), (0, -.62), (.2, -.34), (.25, .12)], .18, ("teal", "clay")[i % 2], "gold", .06, f=.1)
            k.chip(B, oval(.18, .22, 4, 2, 0, -.14), .1, "gold_light", .03, .15)
    for z in (7.35, 7.62):
        k.collar(B, (0, 2.04, z), (0, 0, 1), .74, .14, "gold", 12)

    # Head with a broad friendly bill and long lashes.
    with k.at((0, 2.25, 8.95), (-3, 0, 0)):
        k.block(B, (0, 0, 0), (2.6, 2.2, 2.05), "skin", .75, 2, top=.92, bands=((.3, "skin_light"),))
        k.block(B, (0, 1.32, -.36), (1.36, 1.5, .52), "bill", .24, 2, (-6, 0, 0), top=.82)
        k.block(B, (0, 1.24, -.72), (1.14, 1.3, .28), "bill_shade", .12, 1, (-4, 0, 0))
        k.dot(B, (.3, 1.72, -.16), (0, .3, 1), (.16, .3), "mouth", .03, 4, True)
        k.eyes(B, (.86, .98, .3), 1.12, 1.22, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=20, pitch=4, look=(-.07, -.02), lid="teal", cover=.13,
               slope=.16, iris=.8, pupil=.44, rim=.11, lash="ink")
        for z, l in ((.5, .42), (.26, .5)):
            k.limb(B, [(1.4, .9, z), (1.45 + l * .7, .95, z + l * .55)], [.07, .02], ["ink"], 0, True, tip=0)
        k.dot(B, (1.18, .82, -.5), (.8, 1, 0), (.46, .32), "cheek", .05, pair=True)
        # Down cap on the nape.
        k.fringe(B, (0, -.1, .75), (1.2, .98), (-165, -15), 5, 1.35, .42, (RED, DARK), .16)

        # Sun crest: a half disc with two tiers of rays, enamel gems and a lit rim.
        with k.at((0, -.35, .95), (10, 0, 0)):
            for tier, (count, r0, r1, w, back) in enumerate(((9, .9, 2.75, .34, -.16), (8, .85, 2.05, .3, .06))):
                for i in range(count):
                    a = radians(-8 + 196 * (i + (.5 if tier else 0)) / (count - (0 if tier else 1)))
                    d, s = Vector((cos(a), 0, sin(a))), Vector((-sin(a), 0, cos(a)))
                    long = r1 * (1.1 if tier == 0 and i % 2 == 0 else .9)
                    out = [d * r0 - s * w * .55, d * (r0 + (long - r0) * .45) - s * w, d * long, d * (r0 + (long - r0) * .45) + s * w, d * r0 + s * w * .55]
                    tone, rim = (("gold", "gold_dark") if i % 2 == 0 else ("clay", "gold_dark")) if tier == 0 else ("gold_light", "gold")
                    k.panel(B, [(q.x, q.z) for q in out], .22, tone, rim, .07, f=back)
                    if tier == 0 and i % 2 == 0:
                        k.chip(B, [(q.x, q.z) for q in (d * long * .72 - s * w * .34, d * long * .9, d * long * .72 + s * w * .34, d * long * .6)], .1, "glow_sun", .03, back + .05)
            half = [(1.2 * cos(radians(t)), 1.2 * sin(radians(t))) for t in range(-12, 193, 17)]
            k.panel(B, half, .5, "teal", "gold", .13, f=.2)
            k.panel(B, [(x * .62, z * .62) for x, z in half], .2, "glow_core", "gold_light", .08, f=.3)
            for i in range(5):
                a = radians(18 + 36 * i)
                k.chip(B, oval(.24, .24, 6, 2, .94 * cos(a), .94 * sin(a)), .12, "gold_light", .04, .25)
            # Back face: a dark enamel plate so the crest looks finished from behind.
            with k.at((0, -.36, 0), (0, 0, 180)):
                k.panel(B, [(-x * 1.02, z * 1.02) for x, z in half], .2, "clay", "gold_dark", .12, f=.12)
                k.chip(B, [(-x * .5, z * .5) for x, z in half], .1, "teal", .05, .18)

    # Powerful legs: feathered thighs, scaled shins, two-toed feet.
    leg = "Leg_F_L"
    k.block(leg, (1.0, -.25, 3.05), (1.5, 1.7, 1.5), "plume_light", .5, 2, bot=.72, pair=True, bands=((.35, "ember"),))
    k.limb(leg, [(1.02, -.22, 2.6), (1.08, -.5, 1.75), (1.12, -.15, .45)], [(.44, .46), (.38, .4), (.32, .34)], ["skin", "skin_shade"], 1, True, corner=.7)
    k.block(leg, (1.08, -.5, 1.75), (.92, .9, .62), "skin_light", .22, 1, pair=True)
    for t, tone in ((.4, "teal"), (.55, "gold"), (.7, "clay")):
        k.collar(leg, Vector((1.08, -.5, 1.75)).lerp(Vector((1.12, -.15, .45)), t), (.03, .27, -1), .47, .17, tone, 8, True)
    for x, f, w in ((.92, 1.15, .32), (1.55, .75, .24)):
        k.limb(leg, [(1.12, -.2, .36), ((1.12 + x) / 2 + .02, .4, .34), (x, f, .24)], [(w, .3), (w, .28), (w * .85, .2)], ["skin_shade", "skin"], 1, True, tip=.3)
        k.limb(leg, [(x, f + .02, .28), (x + .02, f + .42, .1)], [(w * .7, .17), (.06, .05)], ["claw"], 1, True, tip=0)
    k.report()
