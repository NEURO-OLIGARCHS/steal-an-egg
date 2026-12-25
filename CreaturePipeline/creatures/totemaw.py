"""Totemaw, Secret of the Sunbaked Savanna: a living totem of three carved masks with straw manes and a sun disc."""
from math import cos, pi, sin

from creatures._secret_kit import Sculpt, V, around, mix
from generators.blocks import P


PALETTE = {
    "wood": "9a5430", "wood_lit": "c67a45", "wood_dark": "5c2f1f", "char": "2a1914", "ink": "1a100d",
    "ochre": "eda436", "ochre_lit": "ffcb62", "terra": "cf4f2c", "terra_lit": "f27a48", "terra_dark": "8c2c20",
    "chalk": "fff2d6", "chalk_shade": "e6cfa4", "turq": "1fb3a6", "turq_lit": "6be3cd", "turq_dark": "0f6f72",
    "straw": "f6d77c", "straw_mid": "dcae4c", "straw_dark": "a87430", "ivory": "fff4dc", "ivory_shade": "e3cc9f", "white": "ffffff",
    "glow_sun": "ffc43d", "glow_eye": "ffe873",
}

PIVOTS = {"Leg_F_L": P(.95, .1, 1.35), "Leg_F_R": P(-.95, .1, 1.35)}


class Mask:
    """Domed shield mask. surf(x, z) gives its front, so that paint and features can follow the carving."""

    def __init__(self, c, w, h, depth, power, chin=1.0, wall=.42):
        self.c, self.w, self.h, self.depth, self.power, self.chin, self.wall = V(c), w, h, depth, power, chin, wall

    def rim(self, a, t=1.0):
        x, z = cos(a), sin(a)
        q = 2 / self.power
        x, z = abs(x) ** q * (1 if x > 0 else -1), abs(z) ** q * (1 if z > 0 else -1)
        w = self.w * (1 if z > 0 else mix(1, self.chin, -z))
        return self.c.x + w * t * x, self.c.z + self.h * t * z

    def surf(self, x, z):
        z = (z - self.c.z) / self.h
        w = self.w * (1 if z > 0 else mix(1, self.chin, min(1, -z)))
        d = 1 - min(1, abs((x - self.c.x) / w) ** self.power + abs(z) ** self.power)
        return self.c.y + self.depth * d ** .5

    def at(self, x, y):
        return self.c.x + x * self.w, self.c.z + y * self.h

    def pts(self, points):
        return [self.at(*q) for q in points]


def carve(k, m, paint, n=20):
    """The dome, a thick wooden wall and a flat back."""
    steps = (0, .36, .64, .86, 1)
    vs, fs, cs, look = [V((m.c.x, m.surf(m.c.x, m.c.z), m.c.z))], [], [], []
    for t in steps[1:]:
        for i in range(n):
            x, z = m.rim(2 * pi * (i + .5) / n, t)
            vs.append(V((x, m.surf(x, z), z)))
    for i in range(n):
        x, z = m.rim(2 * pi * (i + .5) / n, .94)
        vs.append(V((x, m.c.y - m.wall, z)))
    for j in range(len(steps)):
        for i in range(n):
            q = (i + 1) % n
            if j == 0:
                f = (0, 1 + i, 1 + q)
            else:
                b = 1 + (j - 1) * n
                f = (b + i, b + q, b + n + q, b + n + i)
            c = sum((vs[v] for v in f), V((0, 0, 0))) / len(f)
            fs.append(f)
            cs.append("wood_dark" if j == 4 else paint((c.x - m.c.x) / m.w, (c.z - m.c.z) / m.h, j))
            look.append(V((c.x - m.c.x, 1.2 if j < 4 else 0, c.z - m.c.z)))
    fs.append(tuple(range(1 + 4 * n, 1 + 5 * n)))
    cs.append("wood_dark")
    look.append(V((0, -1, 0)))
    k._faced("Body", vs, fs, cs, look)


def straw(k, m, count, l0, l1, back, slots, skip=lambda a: False, bone="Body", droop=.0, width=.20):
    for i in range(count):
        a = 2 * pi * (i + .5) / count
        if skip(a):
            continue
        x, z = m.rim(a, .90)
        l = l0 if i % 2 else l1
        d = V((x - m.c.x, 0, z - m.c.z)).normalized()
        p = V((x, m.c.y - back, z))
        k.leaf(bone, p, p + d * l + V((0, -.18 - .1 * (i % 3), -droop * l)), width, (d.x * .2, 1, d.z * .2), slots[i % len(slots)], .10, belly=.55)


def eyes(k, m, x, y, r, layers, tilt=0.0, pair=True, squash=1.0):
    """Concentric carved discs. layers = ((scale, slot, lift), ...)."""
    for scale, slot, lift in layers:
        pts = []
        for i in range(10):
            a = 2 * pi * i / 10
            u, v = r * scale * cos(a), r * scale * sin(a) * squash
            pts.append((m.c.x + x + u, m.c.z + y + v + u * tilt))
        k.decal("Body", pts, m.surf, lift, slot, pair, .14, .0)


LOW = Mask((0, 1.05, 2.72), 1.95, 1.50, .95, 2.6, .86)
MID = Mask((0, .82, 5.10), 1.52, 1.02, .78, 2.8, .92)
TOP = Mask((0, .78, 7.28), 1.30, 1.18, .85, 2.3, .72)


def build(b):
    k = Sculpt(b)
    trunk(k)
    legs(k)
    beast(k)
    owl(k)
    elder(k)
    sun(k)
    arms(k)


def trunk(k):
    # Carved post with painted bands, visible from behind.
    k.drape("Body", [(1.15, 1.30, 1.10, "char"), (1.45, 1.52, 1.30, "wood_dark"), (2.5, 1.55, 1.32, "wood"), (3.55, 1.40, 1.18, "wood_lit"), (3.85, 1.28, 1.08, "turq"), (4.15, 1.22, 1.02, "chalk"), (4.4, 1.28, 1.06, "char"),
                     (5.6, 1.18, .98, "wood"), (5.95, 1.08, .90, "terra"), (6.2, 1.02, .85, "ochre"), (7.6, .95, .78, "wood_lit"), (8.2, .70, .58, "wood_dark")], 14)
    # Zigzag inlay and a carved spiral on the back.
    for z, r, slot in ((2.05, 1.37, "ochre"), (5.0, 1.06, "turq_lit")):
        pts = []
        for i in range(11):
            a = 200 + 14 * i
            q = around((0, 0), r * 1.16, r * .99, a, z + (.20 if i % 2 else -.20))
            pts.append((*q, .065))
        k.rope("Body", pts, slot, 4, 1, jitter=0)
    pts = []
    for i in range(15):
        a = i / 14 * 2.1 * 2 * pi
        q = .62 * (1 - .82 * i / 14)
        pts.append((q * cos(a), -1.30, 3.02 + q * sin(a), .07))
    k.rope("Body", pts, "chalk", 4, 1, jitter=0)


def legs(k):
    leg = "Leg_F_L"
    k.form(leg, (.95, .05, 1.70), (.05, .05, -1), (0, 1, 0), [(0, .52, .60, .60, "wood_dark"), (.55, .58, .66, .62, "wood"), (.70, .64, .70, .66, "ochre"), (.85, .60, .66, .62, "terra"), (1.30, .66, .80, .62, "wood_lit")], 10, power=.8, pair=True)
    k.box(leg, (1.02, .32, .26), (1.36, 1.72, .52), "wood_lit", .16, pair=True)
    k.box(leg, (1.02, .30, .07), (1.44, 1.82, .14), "char", .04, pair=True)
    for i in (-1, 0, 1):
        k.box(leg, (1.02 + i * .42, 1.12 - .06 * abs(i), .30), (.38, .42, .46), "terra" if i else "ochre", .12, pair=True)
        k.horn(leg, (1.02 + i * .42, 1.28 - .06 * abs(i), .28), (1.02 + i * .46, 1.66 - .06 * abs(i), .08), .26, "ivory", .04, 5, True)


def beast(k):
    """Lowest mask: a roaring lion boar."""
    m = LOW
    straw(k, m, 26, 1.05, .78, .10, (("straw", "straw_mid", "straw_dark"), ("ochre_lit", "ochre", "straw_dark")), lambda a: 4.05 < a < 5.35, droop=.12, width=.25)
    straw(k, m, 20, .55, .70, -.10, (("terra_lit", "terra", "terra_dark"), ("straw", "straw_mid", "straw_dark")), lambda a: 4.1 < a < 5.3, droop=.06, width=.20)

    def paint(x, y, j):
        if j == 3:
            return "char" if abs(x) > .3 else "ochre"
        if abs(x) < .20 and y > -.1:
            return "ochre"
        return "terra_lit" if y > .2 else "terra"
    carve(k, m, paint)
    s = m.surf
    # Chalk war paint.
    for y0, y1 in ((.02, -.10), (-.14, -.30)):
        k.stroke("Body", [(*m.at(.42, y0), .055), (*m.at(.62, (y0 + y1) / 2), .07), (*m.at(.84, y1), .02)], s, .05, "chalk", True, .1)
    for i in range(3):
        k.decal("Body", m.pts([(-.06 + 0, .88 - .2 * i), (0, .78 - .2 * i), (.06, .88 - .2 * i), (0, .96 - .2 * i)]), s, .05, "chalk", depth=.1)
    eyes(k, m, .78, .42, .46, ((1.0, "char", .06), (.80, "chalk", .11), (.56, "glow_eye", .16), (.26, "ink", .21)), -.10, squash=.86)
    # Heavy scowling brows carved from dark wood.
    for sg in (1, -1):
        k.slab("Body", [(sg * .18, s(.18, 3.12) + .10, 3.02), (sg * .30, s(.3, 3.4) + .12, 3.42), (sg * 1.02, s(1.02, 3.62) + .14, 3.72), (sg * 1.52, s(1.5, 3.5) + .10, 3.55), (sg * 1.08, s(1.05, 3.4) + .18, 3.42)], .22, "wood_dark", "ochre", normal=(0, 1, .2))
    # Muzzle and nose.
    k.form("Body", (0, 1.72, 2.42), (0, 1, -.06), (0, 0, 1), [(0, .62, .52, .40, "ochre"), (.38, .56, .40, .32, "ochre_lit"), (.58, .48, .30, .26, "char"), (.70, .26, .16, .14, "char")], 10, power=.8)
    # Open jaws: dark hollow, tongue, two rows of teeth.
    k.decal("Body", m.pts([(-.62, -.24), (-.30, -.20), (0, -.24), (.30, -.20), (.62, -.24), (.56, -.62), (.28, -.82), (0, -.86), (-.28, -.82), (-.56, -.62)]), s, .06, "ink", depth=.14)
    k.decal("Body", m.pts([(-.26, -.56), (0, -.48), (.26, -.56), (.18, -.78), (0, -.83), (-.18, -.78)]), s, .12, "terra_lit", depth=.12, dome=.08)
    for x, h in ((-.50, .34), (-.30, .24), (-.12, .20), (.12, .20), (.30, .24), (.50, .34)):
        a, z = m.at(x, -.24)
        k.horn("Body", (a, s(a, z) + .10, z + .04), (a, s(a, z) + .20, z - h), .24, "ivory", .02, 4)
    for x in (-.36, -.14, .14, .36):
        a, z = m.at(x, -.76)
        k.horn("Body", (a, s(a, z) + .12, z - .06), (a, s(a, z) + .18, z + .24), .20, "ivory_shade", .02, 4)
    for sg in (1, -1):
        # Great banded tusks.
        a, z = m.at(sg * .66, -.52)
        k.rope("Body", [(a, s(a, z) - .05, z, .24), (a + sg * .42, s(a, z) + .62, z - .10, .22), (a + sg * .78, s(a, z) + .92, z + .42, .15), (a + sg * .80, s(a, z) + .86, z + 1.02, .03)], ["ivory_shade", "ochre", "ivory", "ivory", "ivory", "ivory"], 8, 2)
        # Round ears with a turquoise ring.
        k.lathe("Body", (sg * 1.55, .78, 3.95), ((-.12, .40), (.12, .44, "wood"), (.18, .34, "ochre"), (.14, .24, "terra_dark"), (.15, .02, "turq")), "wood_dark", 10, axis=(sg * .25, 1, 0))


def owl(k):
    """Middle mask: a wide eyed owl that watches the grassland."""
    m = MID
    straw(k, m, 22, .62, .82, .10, (("turq_lit", "turq", "turq_dark"), ("straw", "straw_mid", "straw_dark"), ("chalk", "chalk_shade", "straw_dark")), lambda a: 1.2 < a < 1.94, droop=.08, width=.19)

    def paint(x, y, j):
        return "turq_dark" if j == 3 else "chalk" if abs(x) < .16 else "turq"
    carve(k, m, paint, 18)
    s = m.surf
    eyes(k, m, .62, .16, .52, ((1.0, "chalk", .06), (.82, "terra", .10), (.66, "chalk", .14), (.46, "char", .18), (.22, "glow_eye", .22)))
    k.form("Body", (0, 1.52, 5.12), (0, .62, -.78), (0, .78, .62), [(0, .24, .20, .20, "ochre_lit"), (.28, .22, .18, .16, "ochre"), (.62, .04, .04, .04, "char")], 7)
    for sg in (1, -1):
        k.leaf("Body", (sg * .22, 1.50, 5.62), (sg * 1.50, 1.05, 6.32), .20, (0, 1, .3), ("chalk", "wood_lit", "wood_dark"), .16, belly=.45)
    for i in range(5):
        k.decal("Body", m.pts([((i - 2) * .26 - .10, -.62), ((i - 2) * .26, -.86), ((i - 2) * .26 + .10, -.62)]), s, .06, "ochre" if i % 2 else "chalk", depth=.12)


def elder(k):
    """Highest mask: the serene sun elder."""
    m = TOP

    def paint(x, y, j):
        if j == 3:
            return "terra_dark"
        return "ochre_lit" if x > 0 else "ochre"
    carve(k, m, paint)
    s = m.surf
    k.stroke("Body", [(*m.at(0, y), .05) for y in (.92, .62, .34)], s, .05, "terra")
    # Long carved nose and closed crescent eyes that still glow.
    k.form("Body", (0, 1.50, 7.66), (0, .10, -1), (0, 1, .1), [(0, .12, .12, .2, "wood_dark"), (.35, .14, .22, .2, "terra"), (.78, .24, .32, .2, "terra_lit"), (.92, .16, .16, .2, "terra_dark")], 7)
    for sg in (1, -1):
        k.decal("Body", [(sg * x, z) for x, z in m.pts([(.16, .10), (.30, .24), (.52, .27), (.74, .16), (.66, .02), (.46, -.05), (.26, .0)])], s, .06, "char", depth=.12)
        k.decal("Body", [(sg * x, z) for x, z in m.pts([(.22, .09), (.34, .14), (.52, .15), (.66, .11), (.58, .035), (.45, .0), (.30, .035)])], s, .11, "glow_eye", depth=.1)
        k.stroke("Body", [(*m.at(sg * .12, .30), .05), (*m.at(sg * .44, .46), .075), (*m.at(sg * .82, .32), .02)], s, .08, "wood_dark", thick=.12)
        for i in range(3):
            k.decal("Body", [(m.c.x + sg * (.58 + .17 * i) + .055 * cos(j * pi / 3), m.c.z - .26 - .05 * i + .055 * sin(j * pi / 3)) for j in range(6)], s, .05, "chalk", depth=.1)
        k.ring("Body", (sg * 1.30, .72, 7.02), (sg * .4, 1, 0), .20, .06, "turq_lit", 9, 3)
        k.drop("Body", (sg * 1.32, .74, 6.70), (.17, .13, .26), "terra_lit")
    k.decal("Body", m.pts([(-.34, -.46), (-.16, -.38), (0, -.41), (.16, -.38), (.34, -.46), (.18, -.60), (0, -.63), (-.18, -.60)]), s, .06, "terra_dark", depth=.12)
    k.stroke("Body", [(*m.at(-.30, -.475), .014), (*m.at(0, -.50), .022), (*m.at(.30, -.475), .014)], s, .09, "chalk")
    # Straw beard bound with beads.
    for i in range(5):
        x = (i - 2) * .24
        l = .78 - .12 * abs(i - 2)
        k.leaf("Body", (x, 1.12, 6.34), (x * 1.5, 1.55, 6.34 - l), .16, (0, 1, .3), (("straw", "straw_mid", "straw_dark"), ("chalk", "chalk_shade", "straw_dark"))[i % 2], .1, belly=.5)
        k.bead("Body", (x * 1.18, 1.34, 6.12), .09, "turq_lit" if i % 2 else "terra", n=6, k=4)


def sun(k):
    c = V((0, .10, 7.95))
    k.lathe("Body", c, ((-.16, 1.70), (-.06, 1.86, "terra_dark"), (.06, 1.86, "ochre"), (.14, 1.72, "ochre_lit"), (.10, 1.52, "terra"), (.14, 1.40, "turq"), (.12, .5, "ochre")), "wood", 20, axis=(0, 1, 0))
    for i in range(16):
        a = i * pi / 8 + pi / 16
        d = V((cos(a), 0, sin(a)))
        if d.z < -.72:
            continue
        l = .98 if i % 2 else .62
        k.leaf("Body", c + d * 1.78, c + d * (1.80 + l), .24, (0, 1, 0), ("glow_sun", "ochre", "terra_dark") if i % 2 else ("terra_lit", "terra", "terra_dark"), .13, belly=.3)
    for i in range(9):
        a = (i - 1) * pi / 7 + 0
        d = V((cos(a), 0, sin(a)))
        if abs(d.x) * 1.6 < 1.18 and d.z < .55:
            continue
        k.drop("Body", c + d * 1.61 + V((0, .15, 0)), (.24, .20, .24), "turq_lit")
    # Back of the disc: a painted sun wheel.
    k.star("Body", c + V((0, -.20, 0)), (0, -1, 0), 1.45, "ochre", .10, 8, .55, rim="terra_dark")
    k.jewel("Body", c + V((0, -.38, 0)), (0, -1, 0), .36, "turq", "chalk", n=10)


def arms(k):
    for sg in (1, -1):
        s, e, w = V((sg * 1.25, .12, 4.45)), V((sg * 2.35, .30, 3.98)), V((sg * 2.72, 1.18, 4.42))
        k.bead("Body", s, .36, "wood_dark", n=8, k=5)
        k.rope("Body", [(*s, .24), (*s.lerp(e, .5), .27), (*e, .23)], ["wood", "chalk", "wood", "wood_lit"], 8, 2)
        k.bead("Body", e, .29, "terra", n=8, k=5)
        d = w - e
        k.rope("Body", [(*e, .20), (*(e + d * .5), .23), (*w, .18)], ["wood_lit", "ochre", "wood", "wood"], 8, 2)
        n = d.normalized()
        for i in range(7):
            q = i * 2 * pi / 7
            o = n.cross(V((0, 0, 1))).normalized()
            r = o * cos(q) + o.cross(n) * sin(q)
            k.leaf("Body", e + d * .66 + r * .18, e + d * .30 + r * .50, .13, r + n * .3, ("straw", "straw_mid", "straw_dark"), .07, belly=.6)
        k.hand("Body", w, (0, .55, .25), (-sg, .1, .1), .92, "wood_lit", curl=(1.1, 1.2, 1.2, 1.1), thumb=1, spread=.12)
    # Feathered spear on her left side, painted hide shield on the other.
    x, f = 2.66, 1.72
    k.rope("Body", [(x + .10, f, .12, .085), (x + .02, f, 4.4, .09), (x - .04, f, 7.9, .08)], ["wood_dark", "wood"], 6, 2)
    k.leaf("Body", (x - .04, f, 7.75), (x - .06, f, 9.25), .24, (0, 1, 0), ("chalk", "chalk_shade", "chalk_shade"), .12, belly=.35)
    k.leaf("Body", (x - .04, f - .02, 7.75), (x - .06, f - .02, 9.25), .24, (0, -1, 0), ("chalk", "chalk_shade", "chalk_shade"), .08, belly=.35)
    for z in (7.62, 7.80):
        k.ring("Body", (x - .035, f, z), (0, 0, 1), .11, .055, "terra" if z < 7.7 else "ochre", 8, 4)
    for sg, l, slot in ((1, .95, ("terra_lit", "terra", "terra_dark")), (-1, .80, ("turq_lit", "turq", "turq_dark")), (.3, 1.15, ("chalk", "chalk_shade", "char"))):
        k.leaf("Body", (x - .03, f + .06, 7.58), (x - .03 + sg * .38, f + .16, 7.58 - l), .13, (0, 1, .2), slot, .06, belly=.6)
    c = V((-2.86, 1.72, 4.30))
    n = V((-.34, 1, .04))
    k.lathe("Body", c, ((-.05, 1.02), (.06, 1.05, "wood_dark"), (.12, .92, "ochre"), (.17, .74, "chalk"), (.20, .58, "terra"), (.24, .34, "char"), (.34, .16, "turq_lit")), "wood", 12, axis=n)
    for i in range(3):
        k.leaf("Body", c + V(((i - 1) * .42, .05, -.90)), c + V(((i - 1) * .60, .02, -1.72 + .12 * abs(i - 1))), .15, n, (("terra_lit", "terra", "terra_dark"), ("chalk", "chalk_shade", "char"), ("turq_lit", "turq", "turq_dark"))[i], .07, belly=.6)
