"""Rimehound, the winter wolf of Frostpine Hollow: deep chest, long muzzle, storm coat and a mane of living ice shards."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    coat="4a6388", coat_dark="2f4164", coat_deep="202c49", coat_light="6f8db4", frost="dcebf8", white="f6fbff", shade="a9c3df",
    ink="131a30", nose="1a2036", mouth="3a1f3b", tongue="e77f95", fang="fffbea", ear="8fa3c9",
    ice="7fd6f5", ice_light="c4f3ff", ice_deep="3f9fdc", spark="ffffff", glow_eye="6ff2ff", glint="e2ffff", glow_core="9df6ff", claw="d7f3ff",
    strap="2a3354", steel="9fb4cf")

PIVOTS = {"Leg_F_L": P(1.35, 2.0, 4.1), "Leg_F_R": P(-1.35, 2.0, 4.1), "Leg_B_L": P(1.25, -2.4, 4.2), "Leg_B_R": P(-1.25, -2.4, 4.2)}
ICE = ("ice", "ice_light", "ice_deep")


def build(b):
    k = Kit(b)

    # Deep chest that narrows to the waist, frosted underside, dark saddle.
    def coat(s, a):
        if 60 < a < 120:
            return "coat_dark"
        if 215 < a < 325:
            return "frost" if s > 1 else "shade"
        return None
    k.sweep("Body", [((0, -3.1, 4.55), 1.25, 1.3), ((0, -2.2, 4.6), 1.55, 1.5), ((0, -.8, 4.65), 1.3, 1.3), ((0, .6, 4.8), 1.8, 1.9),
                     ((0, 1.9, 4.95), 2.08, 2.15), ((0, 2.9, 5.35), 1.65, 1.75)], "coat", 14, 2.5, paint=coat, dome=(.7, .6))
    k.sweep("Body", [((0, 2.0, 5.4), 1.5, 1.5), ((0, 3.3, 6.6), 1.25, 1.3)], "coat_dark", 12, 2.3, paint=lambda s, a: "frost" if 200 < a < 340 else None)

    # Legs.
    for leg, x, f in (("Leg_F_L", 1.4, 2.0),):
        k.blob(leg, (x + .1, f, 3.95), (.95, 1.15, 1.4), "coat", 2.5, 10, 7, (-8, 0, 0), True)
        k.sweep(leg, [((x + .02, f - .1, 3.3), .7, .78), ((x + .04, f - .15, 2.2), .58, .62, "coat_light"), ((x + .04, f, .85), .52, .54, "frost")], "coat", 10, pair=True, up=(0, 1, 0))
    leg, x, f = "Leg_B_L", 1.3, -2.45
    k.blob(leg, (x, f + .1, 3.9), (.8, 1.3, 1.4), "coat", 2.5, 10, 7, (18, 0, 0), True)
    k.sweep(leg, [((x + .05, f + .5, 3.0), .58, .7), ((x + .08, f - .55, 2.0), .4, .48, "coat_light"), ((x + .08, f - .25, .8), .4, .42, "frost")], "coat", 10, pair=True, up=(0, 1, 0))
    k.lock(leg, (x + .08, f - .7, 2.35), (x + .08, f - 1.45, 1.75), .28, ("coat_light", "coat", "coat"), (0, 0, 1), True)
    for leg, x, f in (("Leg_F_L", 1.44, 2.1), ("Leg_B_L", 1.38, -2.6)):
        k.blob(leg, (x, f + .22, .42), (.8, .95, .44), "white", 2.6, 10, 6, pair=True)
        k.toes(leg, (x, f + .95, .36), .5, .44, "white", 3, "claw", .3)
        k.lock(leg, (x + .1, f + .42, 2.0), (x + .1, f + .52, .8), .4, ("white", "frost", "shade"), (.2, 1, 0), True)
        k.shard(leg, (x + .42, f - .1, 1.7), (x + .85, f - .75, 2.45), .19, ICE, 5, .4, pair=True)

    # Chest bib of frosted fur.
    for row, (z, f, n, l) in enumerate(((5.7, 3.75, 3, 1.25), (4.95, 3.6, 4, 1.2), (4.2, 3.2, 3, 1.05))):
        for i in range(n):
            x = (i - (n - 1) / 2) * .66
            k.lock("Body", (x, f - abs(x) * .28, z + .3), (x * 1.08, f + .28 - abs(x) * .3, z - l), .44, (("white", "frost", "shade") if (i + row) % 2 else ("frost", "white", "shade")), (0, 1, .15), thick=.3)

    # Mane: two crowns of ice shards leaning back from the neck, fur collar underneath.
    c, ax = Vector((0, 2.75, 6.15)), Vector((0, .72, .69))
    s, u = Vector((1, 0, 0)), Vector((0, -.69, .72))
    for row, (count, r0, long, w, back, span) in enumerate(((11, 1.1, 3.05, .52, .7, 262), (10, 1.2, 2.2, .42, .1, 240))):
        for i in range(count):
            a = radians(90 - span / 2 + span * i / (count - 1))
            d = s * cos(a) + u * sin(a)
            q = c + d * r0 - ax * (.45 - .75 * row)
            size = long * (1 if i % 2 else .74) * (.78 + .22 * sin(a))
            k.shard("Body", q, q + d * size - ax * back * size * .6, w, ("glow_core",) if row and i % 3 == 1 else ICE, 5, .45, .75)
    for i in range(12):
        a = radians(30 * i + 15)
        d = s * cos(a) + u * sin(a)
        q = c + d * 1.0 + ax * .75
        k.lock("Body", q, q + d * .95 - ax * .55, .42, ("coat_light", "coat", "coat_dark") if d.dot(u) > -.4 else ("white", "frost", "shade"), ax + d * .3, thick=.26)
    # Shards that continue along the spine.
    for i, (f, z, h) in enumerate(((.9, 6.4, 1.8), (-.1, 6.0, 1.5), (-1.1, 5.9, 1.25), (-2.1, 5.95, .95))):
        k.shard("Body", (0, f, z - .15), (0, f - .75, z + h), .32, ICE, 5, .4, .8)
        k.shard("Body", (.42, f - .3, z - .25), (.85, f - .9, z + h * .5), .2, ICE, 4, .4, .8, True)

    # Brush tail held high with a rimed tip.
    k.sweep("Body", [((0, -3.5, 5.0), .5, .5), ((0, -4.5, 5.2), .8, .8), ((0, -5.5, 5.9), .98, .98), ((0, -6.2, 6.9), .86, .86, "coat_light"), ((0, -6.5, 7.8), .45, .45, "white")],
            "coat", 10, 2.2, paint=lambda s, a: "coat_dark" if 50 < a < 130 and s < 3 else None, dome=(.3, .5))
    for a in (20, 90, 160, 235, 305):
        x, z = cos(radians(a)), sin(radians(a))
        k.lock("Body", (x * .75, -5.65 - z * .3, 6.1 + z * .6), (x * .86, -6.72 - z * .3, 7.1 + z * .5), .38, ("coat_light", "coat", "coat_dark"), (x, 0, z))

    # Head: broad skull, long muzzle, bared fangs.
    with k.pose((0, 3.6, 6.8), 1.16, (0, 0, 0)):
        def mask(d):
            if d.z < -.2 or (abs(d.x) > .72 and d.z < .15 and d.y > -.2):
                return "frost"
            if abs(d.x) < .28 and d.z > .1:
                return "coat_dark"
            return None
        head = k.blob("Head", (0, 4.15, 7.35), (1.62, 1.45, 1.36), "coat", 2.6, 16, 10, paint=mask)
        k.sweep("Head", [((0, 5.1, 7.05), 1.0, .78), ((0, 6.0, 6.9), .76, .6), ((0, 6.85, 6.82), .58, .46)], "frost", 12, 2.8,
                paint=lambda s, a: "coat_dark" if 60 < a < 120 else ("coat_light" if 30 < a < 150 else None), dome=(0, .3))
        k.blob("Head", (0, 7.12, 7.1), (.38, .3, .27), "nose", 2.5, 10, 6)
        k.box("Head", (-.1, 7.36, 7.22), (.16, .05, .07), "spark", 0, jitter=0)
        k.sweep("Head", [((0, 5.0, 6.2), .72, .3), ((0, 6.0, 6.05), .55, .26), ((0, 6.6, 6.08), .4, .2)], "white", 10, 2.6, dome=(0, .2), up=(0, 0, 1))
        k.blob("Head", (0, 5.95, 6.36), (.6, .75, .16), "mouth", 2.6, 10, 4)
        k.blob("Head", (0, 6.25, 6.43), (.32, .52, .1), "tongue", 2.4, 8, 4)
        b.spike("Head", P(.47, 6.65, 6.62), P(.5, 6.72, 6.02), width=.26, tip_width=.03, sides=5, slot="fang", mirror=True)
        b.spike("Head", P(.36, 6.45, 6.2), P(.4, 6.5, 6.62), width=.2, tip_width=.03, sides=5, slot="fang", mirror=True)
        for f in (6.2, 5.8):
            b.spike("Head", P(.56, f, 6.6), P(.57, f, 6.28), width=.2, tip_width=.03, sides=4, slot="fang", mirror=True)
        p, n = head.at((.6, 1, .14))
        k.eye("Head", p, (n.x * .75, n.y, .12), .5, .44, "glow_eye", "glint", lid=(.3, .42), skin="coat_dark", turn=14, pupil=(.36, .66), slit=True)
        k.slate("Head", [(.3, 5.62, 7.9), (.85, 5.6, 8.12), (1.5, 5.15, 8.42), (1.42, 5.2, 8.12), (.85, 5.66, 7.86), (.36, 5.72, 7.68)], .2, "white", inset=.05, normal=(0, 1, .3), pair=True)
        # Cheek ruff.
        for i, (z, l) in enumerate(((7.35, .95), (6.9, 1.1), (6.45, 1.0))):
            k.lock("Head", (1.35 - .12 * i, 4.5, z), (1.5 + l * .7 - .1 * i, 3.75, z - .55), .46, ("white", "frost", "shade") if i else ("coat_light", "coat", "coat_dark"), (.6, 1, .1), True, .28)
        # Upright ears with frosted inner fur and one notched edge.
        ear = [(.62, 4.0, 8.45), (.72, 3.75, 9.5), (1.12, 3.55, 10.35), (1.55, 3.65, 9.5), (1.62, 3.9, 8.3)]
        k.slate("Head", ear, .42, "coat", "coat_dark", inset=.14, normal=(0, 1, 0), pair=True, both=True)
        k.slate("Head", [(.82, 4.2, 8.55), (.86, 3.98, 9.35), (1.12, 3.8, 9.85), (1.38, 3.9, 9.3), (1.42, 4.12, 8.45)], .14, "ear", inset=.05, normal=(0, 1, 0), pair=True)
        k.lock("Head", (1.0, 4.35, 8.35), (1.12, 4.12, 9.25), .22, ("white", "frost", "shade"), (0, 1, 0), True)
        k.shard("Head", (0, 4.75, 8.5), (0, 4.45, 9.6), .24, ("glow_core",), 4, .4, .7)
        k.shard("Head", (.32, 4.6, 8.5), (.45, 4.25, 9.15), .16, ICE, 4, .4, .7, True)
