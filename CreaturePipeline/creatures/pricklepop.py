"""Pricklepop, an original Oasis armadillo whose armour bands carry a flowering cactus garden."""
import math

from mathutils import Vector

from generators.blocks import P
from creatures._early_kit import Kit

PALETTE = {
    "plate": "f5854f", "plate_light": "ffa868", "plate_dark": "c9583f", "scute": "ffbe80", "scute_teal": "38c7bd", "seam": "7a3550",
    "skin": "ffcfb5", "skin_light": "ffe6d2", "skin_dark": "dd9b8a", "blush": "ff8f9c", "claw": "6d3a52",
    "ink": "2b1830", "white": "fffaf2", "iris": "3a9ea0", "iris_light": "8cf0dc", "spark": "ffffff", "mouth": "7a2f48",
    "cactus": "2f9f73", "cactus_light": "5fcb8c", "cactus_dark": "1d7460", "spine": "fff0b8",
    "bloom": "ff4f9e", "bloom_light": "ff93c6", "violet": "9a5cf0", "violet_light": "c79bff", "core": "ffd84f", "sand": "e9b878",
}
PIVOTS = {"Leg_F_L": P(1.05, 1.05, 1.25), "Leg_F_R": P(-1.05, 1.05, 1.25), "Leg_B_L": P(1.1, -1.35, 1.25), "Leg_B_R": P(-1.1, -1.35, 1.25)}
CENTRE = (0, -.25, 1.75)


def dome(f, a, grow=0):
    """Armour surface: a is measured from straight up."""
    q = max(0, 1 - abs((f + .25) / 2.75) ** 2.6) ** .5
    r = (1.0 + 1.25 * q if f > -.25 else .32 + 1.93 * q) + grow
    return Vector((math.sin(a) * r * .98, f, CENTRE[2] + math.cos(a) * r * (1.06 if abs(a) < 1.6 else .7)))


def build(b):
    k = Kit(b)
    for leg, f in (("Leg_F_L", 1.05), ("Leg_B_L", -1.35)):
        x = PIVOTS[leg].x
        k.soft(leg, (x, f, .82), (.5, .55, .72), "skin_dark", 3, 3, pair=True)
        k.soft(leg, (x + .03, f + .2, .24), (.48, .66, .24), "skin", 3.2, 2, pair=True)
        for i in range(3):
            k.cone(leg, (x - .24 + i * .27, f + .68, .24), (x - .26 + i * .29, f + 1.12, .08), .24, .05, "claw", 5, True)
    k.soft("Body", (0, 0, 1.75), (1.75, 2.3, .95), "skin", 3, 4, paint=lambda x, f, z: "skin_light" if z < -.5 else None)

    # Overlapping armour: wide shoulder and hip shields with five narrow bands between them.
    edges = [2.25, .95, .5, .05, -.4, -.85, -2.85]
    arc = [math.radians(-104 + 208 * i / 14) for i in range(15)]
    for i in range(6):
        f1, f0 = edges[i], edges[i + 1]
        big = i in (0, 5)
        steps = 4 if big else 1
        rows = []
        for j in range(steps + 1):
            f = f1 + (f0 - f1) * j / steps
            rows.append([dome(f, a, .17 - (.12 * j / steps if not big else 0) + (.05 if big else 0)) for a in arc])
        if i == 0:
            rows.insert(0, [dome(f1 + .12, a, -.2) for a in arc])
        if i == 5:
            rows.append([dome(f0 - .1, a, -.35) for a in arc])
        else:
            rows.append([dome(f0 + .06, a, -.12) for a in arc])
        if not big:
            rows.insert(0, [dome(f1, a, -.08) for a in arc])
        vs = [v for row in rows for v in row]
        fs, cs = [], []
        for r in range(len(rows) - 1):
            for j in range(14):
                fs.append((r * 15 + j, r * 15 + j + 1, (r + 1) * 15 + j + 1, (r + 1) * 15 + j))
                lip = r == len(rows) - 2 or (r == 0)
                cs.append("seam" if lip and not big else "plate_dark" if j in (0, 13) or lip else
                          "plate" if big or i % 2 else "plate_light")
        k.put("Body", vs, fs, cs, ref=CENTRE)

    def scute(f, deg, r, slot, sides=6):
        a = math.radians(deg)
        p = dome(f, a, .2)
        k.disc("Body", p, (math.sin(a), .12 * (f + .25), math.cos(a) * .95), r, r * .92, slot, .09, sides, (0, 1, .01), sink=.16, chamfer=.5, plain=True)
    for f, off, r in ((1.75, 14, .3), (1.25, 0, .31), (-1.25, 0, .33), (-1.75, 14, .33), (-2.25, 0, .3)):
        for i in range(-3, 4):
            deg = i * 28 + off
            if abs(deg) < 98:
                scute(f, deg, r, "scute_teal" if (i * 2 + int(f * 4)) % 7 == 0 else "scute")
    for i, f in enumerate((.72, .28, -.18, -.62)):
        for s in (-1, 1):
            for deg in (48, 74):
                scute(f, deg * s, .13, "scute" if i % 2 else "scute_teal", 4)

    # Ringed tail.
    path = [(0, -2.6, 1.7), (.12, -3.2, 1.3), (.3, -3.75, 1.02), (.6, -4.2, .95), (1.0, -4.5, 1.1)]
    for i in range(4):
        k.cone("Body", path[i], path[i + 1], 1.05 - i * .22, .72 - i * .2, "plate" if i % 2 else "plate_light", 8)
    k.cone("Body", path[4], (1.25, -4.6, 1.35), .22, .04, "claw", 6)

    # Long inquisitive snout, forehead shield, tall ears and big glossy eyes.
    k.soft("Body", (0, 2.65, 2.65), (1.2, 1.12, 1.12), "skin", 2.9, 5, warp=lambda x, f, z: (x * (1 - .12 * f), f, z * (1 - .06 * f)))
    k.tube("Body", [(0, 3.2, 2.4), (0, 3.85, 2.2), (0, 4.5, 2.14), (0, 4.8, 2.2)], [.72, .55, .37, .27], ["skin", "skin", "skin_light"], 10)
    k.soft("Body", (0, 4.86, 2.28), (.29, .22, .24), "seam", 2.6, 2)
    k.disc("Body", (-.08, 5.06, 2.4), (0, 1, .5), .07, .05, "spark", .03, 6, plain=True)
    k.crease("Body", [(-.52, 3.9, 2.05), (-.3, 4.4, 1.95), (0, 4.75, 1.95), (.3, 4.4, 1.93), (.62, 3.75, 2.14)], .05, "mouth", .03)
    for r, slot, lift in ((1.0, "plate_dark", .1), (.8, "plate_light", .19)):
        k.decal("Body", (0, 2.9, 3.6), (0, .62, 1), .98 * r, 1.0 * r, slot, lift, 6, (0, -1, .6), rings=(1, .92, .5))
    k.decal("Body", (0, 3.1, 3.7), (0, .62, 1), .3, .34, "scute_teal", .28, 6, (0, -1, .6), rings=(1, .85))
    p, n = k.on("Body", (0, 2.7, 2.85), (.8, 1, .1))
    k.eye("Body", (p.x - .1, p.y - .12, p.z), (.62, 1, .1), .5, .56, white="white", tilt=4, look=(-.05, 0), gaze=.76)
    k.brow("Body", (p.x - .04, p.y - .02, p.z + .64), (.62, 1, .2), .36, .09, "plate_dark", 14)
    q, m = k.on("Body", (0, 2.7, 2.2), (1, .75, 0))
    k.disc("Body", q, m, .28, .17, "blush", .05, 8, pair=True, plain=True)
    for s, lean in ((1, .28), (-1, .62)):
        k.leaf("Body", (.78 * s, 2.1, 3.3), ((.95 + lean) * s, 1.75, 5.15 - lean * .5), .5, (.35 * s, 1, .15), ("skin", "skin_dark", "skin_dark"), .24, belly=.55)
        k.leaf("Body", (.82 * s, 2.28, 3.55), ((.95 + lean * .92) * s, 2.02, 4.8 - lean * .5), .29, (.35 * s, 1, .15), ("blush", "blush", "blush"), .12, belly=.55)

    # Cactus garden rooted in a sandy gap in the hump.
    top = dome(-.35, 0, .1)
    k.soft("Body", top, (.98, 1.05, .26), "sand", 3, 3)

    def cactus(base, tip, r, ribs=7, rows=6):
        a, d = Vector(base), Vector(tip) - Vector(base)
        axis = d.normalized()
        s = axis.cross(Vector((0, 1, .01))).normalized()
        u = axis.cross(s)
        n = ribs * 2
        vs, fs, cs = [], [], []
        for j in range(rows):
            t = j / (rows - 1)
            q = r * (math.sin(math.pi * (.16 + .84 * t)) ** .42 if t < 1 else .02) * (1 if t < 1 else 1)
            for i in range(n):
                g = q * (1.07 if i % 2 else .84)
                w = 2 * math.pi * i / n
                vs.append(a + d * t + (s * math.cos(w) + u * math.sin(w)) * g)
                if j:
                    m = (i + 1) % n
                    fs.append(((j - 1) * n + i, (j - 1) * n + m, j * n + m, j * n + i))
                    cs.append("cactus_light" if (i + 1) % 2 and i % 4 == 0 else "cactus" if i % 4 < 3 else "cactus_dark")
        k.put("Body", vs, fs, cs, ref=a + d * .5)
        for j in range(1, rows - 1):
            t = j / (rows - 1)
            q = r * math.sin(math.pi * (.16 + .84 * t)) ** .42
            for i in range(1, n, 4 if j % 2 else 2 * 2):
                w = 2 * math.pi * (i + (2 if j % 2 else 0)) / n
                o = s * math.cos(w) + u * math.sin(w)
                m = a + d * t + o * q * 1.0
                k.cone("Body", m, m + o * .26 + axis * .07, .09, .01, "spine", 3)
    x, f, z = top
    cactus((x, f, z - .1), (x + .05, f, z + 2.5), .74, 7, 7)
    cactus((x + .82, f + .3, z - .15), (x + 1.2, f + .45, z + 1.15), .42, 5, 5)
    cactus((x - .75, f - .35, z - .1), (x - 1.15, f - .5, z + 1.55), .46, 5, 5)
    cactus((x - .5, f + .75, z - .1), (x - .62, f + .95, z + .75), .36, 5, 5)
    k.flower("Body", (x + .05, f, z + 2.42), (.05, .1, 1), .82, ("bloom_light", "bloom", "core"), 7, layers=2, lift=.45, core=.27)
    k.flower("Body", (x + 1.2, f + .45, z + 1.1), (.4, .3, 1), .52, ("violet_light", "violet", "core"), 6, lift=.5, core=.3)
    k.flower("Body", (x - 1.15, f - .5, z + 1.5), (-.4, -.2, 1), .56, ("bloom_light", "bloom", "core"), 6, lift=.5, core=.3)
    k.flower("Body", (x - .63, f + .96, z + .72), (-.2, .5, 1), .42, ("violet_light", "violet", "core"), 5, lift=.5, core=.32)
