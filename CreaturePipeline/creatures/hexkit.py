"""Hexkit, an original Cursed Lands raven: crooked witch hat, chained grimoire and spectral runes."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit, basis

PALETTE = {
    "plume": "3a3170", "plume_light": "584a9c", "plume_dark": "28214f", "plume_deep": "1b1638", "sheen": "7a63cf", "sheen_light": "a48cf0",
    "beak": "8d88b4", "beak_light": "b9b4da", "beak_dark": "5d5888", "bone": "efe0c2", "bone_shade": "cbb58f", "bone_dark": "9a8163", "ink": "140f26", "white": "f4efff", "iris": "35e6e0", "iris_light": "c4fff4", "spark": "ffffff",
    "hat": "5b2f8f", "hat_light": "7d49b8", "hat_dark": "3f1f69", "hat_lining": "2a1548", "band": "1f1838", "gold": "f0b64e", "gold_dark": "a9743a",
    "cover": "8c2f62", "cover_light": "b34a80", "cover_dark": "5e1c45", "page": "f3e6c6", "page_shade": "cdb58c", "mouth": "4a1d3c",
    "glow_rune": "45f5ea", "glow_soft": "9dfff2",
}
PIVOTS = {"Leg_F_L": P(.68, -.05, 1.75), "Leg_F_R": P(-.68, -.05, 1.75), "Wing_L": P(1.35, -.25, 4.45), "Wing_R": P(-1.35, -.25, 4.45)}


def build(b):
    k = Kit(b)
    # Scaly bird legs with feather trousers.
    k.soft("Leg_F_L", (.7, -.05, 1.6), (.52, .58, .62), "plume_dark", 2.6, 3, pair=True)
    k.tube("Leg_F_L", [(.7, -.05, 1.3), (.72, -.1, .7), (.72, .05, .2)], [.2, .17, .2], ["bone_dark", "bone_shade"], 6, True)
    for a in (-30, 2, 34):
        d = (math.sin(math.radians(a)), math.cos(math.radians(a)))
        k.tube("Leg_F_L", [(.72, .05, .2), (.72 + d[0] * .45, .05 + d[1] * .5, .24), (.72 + d[0] * .85, .05 + d[1] * .92, .15)], [.17, .17, .13], ["bone_shade"], 6, True)
        k.cone("Leg_F_L", (.72 + d[0] * .82, .05 + d[1] * .9, .16), (.72 + d[0] * 1.12, .05 + d[1] * 1.2, .05), .2, .03, "ink", 5, True)
    k.tube("Leg_F_L", [(.72, .0, .2), (.72, -.5, .13)], [.15, .06], ["bone_shade"], 5, True)

    # Upright body with layered breast plumage and a fan tail.
    k.soft("Body", (0, -.2, 3.15), (1.5, 1.4, 1.95), "plume", 2.8, 4, rot=(8, 0, 0), warp=lambda x, f, z: (x * (1 - .1 * z), f, z),
           paint=lambda x, f, z: "plume_light" if f > .55 else "plume_dark" if f < -.6 else None)
    for i, a in enumerate((-34, -17, 0, 17, 34)):
        s = math.sin(math.radians(a))
        k.leaf("Body", (s * .8, -1.0, 2.3), (s * 2.6, -3.05 + abs(s) * .5, 1.0 + abs(s) * .55), .5, (0, -.5, 1), ("plume_light", "plume_dark", "plume_deep"), .14, belly=.62)
    for row, (z, r, n) in enumerate(((3.05, 1.42, 6), (3.6, 1.38, 7), (4.15, 1.32, 6))):
        for i in range(n):
            if row == 0 and i in (2, 3):
                continue  # hidden behind the book
            a = math.radians((i - (n - 1) / 2) * 24)
            d = Vector((math.sin(a), math.cos(a), 0))
            o = Vector((0, -.2, z)) + Vector((d.x * r, d.y * r * .92, 0))
            k.leaf("Body", o - d * .15 + Vector((0, 0, .45)), o + d * .22 - Vector((0, 0, .55)), .32, d + Vector((0, 0, .25)),
                   ("sheen", "plume_light", "plume") if (i + row) % 3 == 0 else ("plume_light", "plume", "plume_dark"), .12, belly=.55)

    for row, (z, n, size) in enumerate(((3.1, 3, .95), (3.75, 4, .9), (4.4, 5, .85))):
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * 25)
            q, d = k.on("Body", (0, -.2, z), (math.sin(a), -math.cos(a), .05))
            k.leaf("Body", q + Vector((0, 0, .4)) - d * .1, q + d * .24 - Vector((0, 0, size * .75)), .36, d + Vector((0, 0, .3)),
                   ("sheen", "plume_light", "plume") if row == 2 else ("plume_light", "plume", "plume_dark"), .12, belly=.55)

    # Head, shaggy cheeks and a heavy hooked beak.
    k.soft("Body", (0, .3, 5.65), (1.55, 1.42, 1.35), "plume", 2.7, 5, paint=lambda x, f, z: "plume_light" if z < -.5 and f > 0 else None)
    for s in (1, -1):
        for i in range(4):
            a = math.radians(14 - i * 24)
            k.leaf("Body", (1.2 * s, .35 - i * .12, 5.4 - i * .22), (1.2 * s + math.cos(a) * .95 * s, .1 - i * .22, 5.4 - i * .22 + math.sin(a) * .95), .27, (.2 * s, 1, .1),
                   ("sheen", "plume_light", "plume_dark"), .13)
    k.soft("Body", (0, 1.45, 5.4), (.72, .5, .6), "plume_deep", 2.6, 3)
    k.tube("Body", [(0, 1.4, 5.5), (0, 2.1, 5.56), (0, 2.85, 5.42), (0, 3.4, 5.12), (0, 3.62, 4.78)], [.6, .54, .4, .24, .04], ["beak_light", "beak_light", "beak", "beak_dark"], 8, flat=.95)
    k.tube("Body", [(0, 1.4, 5.0), (0, 2.2, 4.88), (0, 3.0, 4.86)], [.42, .34, .06], ["beak"], 7, flat=.6)
    k.crease("Body", [(.6, 1.6, 5.16), (.5, 2.2, 5.12), (.28, 2.9, 4.98)], .05, "mouth", .0, (1, 0, 0), pair=True)
    k.disc("Body", (.36, 2.25, 5.88), (.7, .1, .8), .13, .07, "ink", .05, 6, pair=True, plain=True)
    p, n = k.on("Body", (0, .35, 5.85), (.85, 1, 0))
    k.eye("Body", (p.x, p.y - .08, p.z), (.6, 1, .04), .56, .58, "iris", "iris_light", lid="plume_deep", lid_at=.3, tilt=12, look=(-.08, -.05), pupil=(.34, .5))
    k.brow("Body", (p.x + .02, p.y + .0, p.z + .55), (.6, 1, .2), .6, .13, "sheen", 20, snap=False)

    # Crooked hat: slumped cone, wavy brim, rune band and patches.
    tilt = Vector((.12, -.16, 1)).normalized()
    spine = [Vector(v) for v in ((0, .18, 6.55), (.02, .1, 7.15), (.1, -.02, 7.8), (.3, -.2, 8.45), (.72, -.4, 8.95), (1.25, -.52, 9.05), (1.7, -.5, 8.72))]
    radii = [1.42, 1.2, .95, .72, .5, .3, .05]

    def cone(u, t):
        i = round(u * 9)
        a = 2 * math.pi * t
        if i <= 6:
            j = 6 - i
            d = (spine[min(j + 1, 6)] - spine[max(j - 1, 0)]).normalized()
            s, v, _ = basis(d, (0, 1, 0))
            return spine[j] + (s * math.cos(a) + v * math.sin(a)) * radii[j] * (1 + .04 * math.sin(3 * a + j))
        q = (i - 6) / 3
        s, v, w = basis(tilt, (0, 1, 0))
        r = 1.42 + 1.3 * q
        wave = .24 * math.sin(3 * a + .6) * q * q + .12 * q
        return Vector((0, .18, 6.5)) + (s * math.cos(a) + v * math.sin(a) * .94) * r + w * wave

    def tone(u, t, outside):
        if not outside:
            return "hat_lining"
        return "hat_dark" if u >= 8 else "hat_light" if u in (2, 5) and t % 4 == 0 else "hat"
    k.shell("Body", cone, 9, 16, tone, .1)
    rim = [cone(1, t / 16) for t in range(17)]
    k.tube("Body", rim, [.1] * 17, ["sheen"], 4)
    s, v, w = basis(tilt, (0, 1, 0))
    k.ring("Body", (0, .17, 6.72), tilt, 1.4, .2, "band", 18, 4, up=(0, 1, 0))

    def glyph(o, d, up, size, strokes):
        side, u, m = basis(d, up)
        for stroke in strokes:
            k.tube("Body", [Vector(o) + (side * x + u * z) * size for x, z in stroke], [size * .14] * len(stroke), ["glow_rune"], 4)
    marks = (((0, .5), (.4, 0), (0, -.5), (-.4, 0), (0, .5)),), (((-.35, -.5), (0, .5), (.35, -.5)), ((-.3, .0), (.3, .0))), (((-.35, .5), (.35, .15), (-.35, -.15), (.35, -.5)),), (((0, .5), (0, -.5)), ((-.35, .3), (.35, -.1)))
    for i, deg in enumerate((-58, -29, 29, 58, 122, 180, 238)):
        a = math.radians(deg)
        d = s * math.sin(a) + v * math.cos(a)
        glyph(Vector((0, .17, 6.72)) + d * 1.6, d, tilt, .27, marks[i % 4])
    d = v
    o = Vector((0, .17, 6.72)) + d * 1.6
    k.disc("Body", o, d, .36, .36, "gold", .1, 10, tilt)
    k.crescent("Body", o + d * .09, d, .24, "glow_soft", 35, .62, .05, 7, tilt, project=False)
    c = spine[2] + Vector((.72, .62, .1))
    q, m = k.cast("Body", spine[2] + Vector((3, 3, .1)), (-1, -1, 0))
    k.decal("Body", q, m, .32, .3, "cover_light", .06, 6)
    k.stitches("Body", [q + Vector((.3 * math.cos(t), -.3 * math.cos(t), .3 * math.sin(t))) for t in [math.pi * i / 6 for i in range(13)]], "bone", m, (.16, .06), .14, across=True)
    k.b.gem("Body", P(1.78, -.5, 8.42), (.32, .32, .5), slot="glow_rune")

    # Grimoire hugged on the chest by a strap and a chain.
    centre, face = Vector((.05, 1.72, 2.75)), Vector((.12, 1, .24)).normalized()
    s, u, m = basis(face, (.1, 0, 1))

    def book(x, z, y):
        return centre + s * x + u * z + m * y

    def slab(x, z, y, w, h, d, slot, edge=None):
        vs = [book(x + i * w / 2, z + j * h / 2, y + q * d / 2) for q in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        k.put("Body", vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [slot, slot] + [edge or slot] * 4)
    slab(0, 0, -.27, 2.0, 2.4, .12, "cover_dark")
    slab(.04, 0, 0, 1.78, 2.2, .46, "page", "page_shade")
    slab(0, 0, .28, 2.0, 2.4, .13, "cover")
    slab(-.93, 0, 0, .2, 2.4, .66, "cover_dark")
    slab(0, 0, .36, 1.62, 2.0, .05, "cover_light")
    slab(0, 0, .385, 1.46, 1.84, .05, "cover")
    for x in (-1, 1):
        for z in (-1, 1):
            tri = [(x * 1.03, z * 1.23), (x * .48, z * 1.23), (x * 1.03, z * .62)]
            k.put("Body", [book(*q, y) for y in (.2, .43) for q in tri], [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], ["gold_dark", "gold"] + ["gold_dark"] * 3)
    k.disc("Body", book(0, 0, .4), m, .56, .56, "gold", .07, 14, u)
    k.disc("Body", book(0, 0, .46), m, .46, .46, "plume_deep", .04, 14, u, plain=True)
    k.crescent("Body", book(.02, 0, .49), m, .37, "glow_rune", 200, .62, .06, 8, u, project=False)
    k.star("Body", book(.16, .02, .52), m, .17, "glow_soft", .06, 4, .4, up=u)
    for z in (.92, -.92):
        glyph(book(0, z * .86, .43), m, u, .2, marks[0 if z > 0 else 2])
    slab(.98, 0, .05, .14, .5, .8, "gold", "gold_dark")
    k.leaf("Body", book(.35, -1.1, 0), book(.5, -1.9, .1), .16, m, ("glow_rune", "glow_soft", "glow_rune"), .06)
    k.tube("Body", [book(.8, 1.15, -.1), Vector((1.35, .95, 4.3)), Vector((1.3, .1, 4.75))], [.1, .11, .1], ["gold_dark"], 5)
    k.tube("Body", [book(-.8, 1.15, -.1), Vector((-1.35, .95, 4.3)), Vector((-1.3, .1, 4.75))], [.1, .11, .1], ["gold_dark"], 5)

    # Half-open wings: shoulder, coverts and glowing-edged primaries.
    k.soft("Wing_L", (1.72, -.3, 4.3), (.62, .5, .62), "plume_light", 2.5, 3, pair=True)
    k.tube("Wing_L", [(1.55, -.3, 4.45), (2.5, -.4, 4.95), (3.4, -.5, 4.85)], [.36, .32, .2], ["plume_light", "plume"], 7, True)
    root = Vector((2.0, -.42, 4.5))
    for i, (a, length) in enumerate(((8, 2.75), (-12, 2.95), (-32, 2.95), (-52, 2.75), (-71, 2.45), (-88, 2.1))):
        q = math.radians(a)
        d = Vector((math.cos(q), -.12, math.sin(q)))
        o = root + Vector((.95 - i * .2, -.02 * i, .3 - i * .12))
        k.leaf("Wing_L", o, o + d * length, .42, (0, 1, .1), ("plume", "plume_dark", "plume_dark"), .13, True, .62)
        k.leaf("Wing_L", o + d * length * .72 + Vector((0, .07, 0)), o + d * (length + .06) + Vector((0, .05, 0)), .2, (0, 1, .1), ("glow_rune" if i % 2 == 0 else "sheen",) * 3, .1, True)
    for i, a in enumerate((2, -24, -50, -76)):
        q = math.radians(a)
        d = Vector((math.cos(q), .0, math.sin(q)))
        o = root + Vector((.6 - i * .16, .16, .28 - i * .1))
        k.leaf("Wing_L", o, o + d * 1.55, .38, (0, 1, .15), ("sheen", "plume_light", "plume"), .13, True, .58)
        k.leaf("Wing_L", o - Vector((0, .3, 0)), o + d * 1.7 - Vector((0, .3, 0)), .4, (0, -1, .15), ("plume_light", "plume", "plume"), .12, True, .58)
