"""Aurumlong, Secret of the Gilded Vault: a golden eastern dragon coiled in the air around a jade pearl."""
from math import cos, pi, sin

from creatures._secret_kit import Sculpt, V, mix, place, spline


PALETTE = {
    "gold": "f0a92b", "gold_lit": "ffd45e", "gold_pale": "ffe9a3", "gold_dark": "c0741c", "bronze": "7d4216",
    "red": "d32c34", "red_lit": "ff5b4a", "red_dark": "8d1630", "belly": "fff0c9", "belly_shade": "f2c98a",
    "jade": "43c793", "jade_lit": "9cf0c6", "jade_dark": "1f9070", "cloud": "fff6e3", "cloud_shade": "ecd9c2",
    "ivory": "fff4d8", "mouth": "6b1428", "tongue": "ff7480", "ink": "1c1220", "white": "ffffff", "iris": "24c48a",
    "glow_pearl": "8dffcf", "glow_flame": "ffb63d",
}

PIVOTS = {}
PEARL = V((0, .15, 5.15))
SPINE = [(.05, 1.15, 7.75, .52), (-.45, .15, 8.15, .56), (-1.65, -.5, 7.75, .62), (-2.55, -.1, 6.55, .68), (-2.35, .95, 5.2, .72),
         (-1.05, 1.8, 4.05, .75), (.85, 1.8, 3.55, .75), (2.3, .85, 3.85, .72), (2.6, -.6, 4.95, .68), (1.6, -1.65, 5.9, .62),
         (-.1, -1.95, 5.4, .56), (-1.55, -1.5, 4.15, .49), (-1.7, -.45, 2.9, .42), (-.6, .35, 2.1, .35), (.85, .35, 1.7, .28),
         (1.95, -.25, 1.85, .20), (2.55, -.55, 2.55, .13)]


def back(p):
    """The spine always turns away from the pearl, and upwards near the head."""
    return (p - PEARL) + V((0, 0, 3.2 * max(0, p.z - 7.0)))


def build(b):
    k = Sculpt(b)
    pearl(k)
    body(k)
    legs(k)
    k.section("Crest", head)
    clouds(k)


def pearl(k):
    k.ball("Body", PEARL, (1.18, 1.18, 1.18), "jade", n=14, k=9, low=("jade_dark", .4))
    k.shell_cap("Body", PEARL, 1.215, (-.35, .75, .6), 30, "jade_lit", n=10, k=2)
    k.shell_cap("Body", PEARL, 1.235, (-.42, .72, .72), 13, "glow_pearl", n=8, k=1)
    # Three curling flames lick around the pearl.
    for a in (0, 120, 240):
        pts = []
        for i in range(6):
            t = i / 5
            q = (a + 95 * t) * pi / 180
            r = 1.24 + .22 * t * t
            pts.append((*(PEARL + V((r * cos(q), .30 - .2 * t, r * sin(q)))), .17 * sin(pi * (.12 + .86 * t)) + .012))
        k.rope("Body", pts, "glow_flame", 5, 1, jitter=0)


def body(k):
    k.rope("Body", SPINE, lambda j, i, n: ("belly", "belly_shade")[j % 2] if i in (5, 6, 7) else "bronze", 9, 3, up=back, jitter=0)
    tones = ("gold", "gold_lit", "gold_dark")

    def hide(r, q):
        return "gold_pale" if (r + 2 * abs(q - 2)) % 9 == 0 else tones[(r + q) % 3]
    k.scales("Body", SPINE, 62, 5, -18, 198, hide, lift=.045, up=back)
    fine = spline(SPINE, 4)
    fr = k.frames(fine, back)
    for i in range(3, len(fr) - 2, 2):
        c, d, s, t = fr[i]
        r = fine[i][3]
        k.leaf("Body", c + t * r * .9 - d * .12, c + t * (r * 1.0 + .22 + r * .9) + d * .72, .13 + .14 * r, s, (("red_lit", "red", "red_dark"), ("red", "red_dark", "red_dark"))[(i // 2) % 2], .17, belly=.35)
    # Flame tuft at the tail.
    c, d, s, t = fr[-1]
    for i, (sx, l) in enumerate(((0, 1.7), (.45, 1.25), (-.45, 1.25), (.9, .85), (-.9, .85))):
        k.plume("Body", c - d * .15, c + (d + s * sx * .9) * l * .5 + t * .1, c + (d + s * sx * .45) * l - t * .15 * i, .17, t, (("red_lit", "red", "red_dark"), ("glow_flame", "gold", "red"))[i % 2])
    k.ring("Body", c - d * .2, d, .2, .07, "gold_pale", 9, 4)


def legs(k):
    fine = spline(SPINE, 4)
    fr = k.frames(fine, back)
    for i, sg, reach in ((14, 1, V((.25, .55, -.85))), (17, -1, V((-.75, .75, .35))), (30, 1, V((.75, .15, -.7))), (33, -1, V((.35, -.65, .55)))):
        c, d, s, t = fr[i]
        r = fine[i][3]
        go = reach.normalized()
        a = c + s * sg * r * .75
        e = a + (s * sg * .8 + go * .55).normalized() * .72
        w = e + (go * .95 + V((0, .35, 0))).normalized() * .62
        k.rope("Body", [(*a, .36), (*e, .25), (*w, .16)], ["gold", "gold_lit", "gold_dark", "gold"], 7, 2)
        k.leaf("Body", e, e - go * .75 + s * sg * .3, .17, t, ("red_lit", "red", "red_dark"), .1, belly=.4)
        f = (w - e).normalized()
        u = f.cross(s).normalized()
        k.ring("Body", w - f * .05, f, .17, .06, "gold_pale", 8, 4)
        for j in range(4):
            q = (j - 1.5) * .88
            way = (f + s * sin(q) + u * .25).normalized()
            m = w + way * .30
            hook = (way - u * .75).normalized()
            k.rope("Body", [(*w, .1), (*m, .1), (*(m + hook * .16), .07)], "gold_lit", 5, 1)
            k.horn("Body", m + hook * .12, m + (way * .5 - u).normalized() * .44, .14, "ivory", 0, 4)


def head(k):
    o, axis = V((.12, 1.25, 7.72)), V((.16, 1, -.20))
    at, way = place(o, axis)
    up = way(0, 0, 1)

    def tint(j, i, slot):
        return "belly" if i in (7, 8, 9, 10) and j > 3 else slot
    k.form("Body", at(0, -.35, .12), axis, up, [
        (0, .46, .46, .46, "gold_dark"), (.35, .80, .68, .56, "gold"), (.9, .92, .74, .54, "gold_lit"), (1.3, .76, .56, .40, "gold"),
        (1.65, .56, .36, .28, "gold_lit"), (2.05, .56, .36, .26, "gold"), (2.35, .52, .40, .24, "gold_lit", .02), (2.55, .30, .24, .16, "gold_dark", .02)], 12, tint)
    k.form("Body", at(0, .30, -.30), way(0, 1, -.42), way(0, .42, 1), [
        (0, .62, .1, .26, "gold_dark"), (.75, .55, .08, .22, "gold"), (1.45, .44, .08, .18, "gold_lit"), (1.85, .22, .06, .1, "gold")], 10,
        lambda j, i, slot: "mouth" if i in (1, 2, 3) else "belly" if i in (6, 7, 8) else slot)
    k.plume("Body", at(0, .7, -.36), at(0, 1.5, -.55), at(0, 2.25, -.72), .15, way(0, .3, 1), ("tongue", "tongue", "mouth"))
    for sg in (1, -1):
        k.ball("Body", at(sg * .27, 2.02, .34), (.24, .26, .20), "gold_pale", n=7, k=5)
        k.drop("Body", at(sg * .31, 2.26, .30), (.13, .1, .1), "bronze")
        for d, x, h in ((1.95, .42, .40), (1.6, .46, .22), (1.32, .52, .20), (2.18, .24, .22)):
            k.horn("Body", at(sg * x, d, -.14), at(sg * x, d + .05, -.18 - h), .17, "ivory", 0, 4)
        for d, x in ((1.75, .3), (1.35, .4)):
            q = at(sg * x, d, -.28 - .40 * (d - .3))
            k.horn("Body", q, q + way(0, .05, .27), .14, "ivory", 0, 4)
        # Eyes under flaming brows.
        k.orb("Body", at(sg * .60, .72, .30), .40, way(sg * .56, .82, .06), "iris", "ink", lid="gold_dark", stern=.55, open_=54, wide=60, slit=True, n=11, glint=(-.42, .12), up=up)
        for i in range(3):
            k.leaf("Body", at(sg * (.30 + .18 * i), 1.12 - .22 * i, .62 + .02 * i), at(sg * (.78 + .30 * i), .45 - .35 * i, 1.12 - .02 * i), .15, way(sg * .3, .5, 1), ("red_lit", "red", "red_dark"), .1, belly=.45)
        # Branching antlers.
        horn = [(*at(sg * .36, .10, .68), .17), (*at(sg * .62, -.30, 1.25), .14), (*at(sg * .78, -.85, 1.70), .11), (*at(sg * 1.05, -1.15, 2.30), .03)]
        k.rope("Body", horn, ["bronze", "gold_dark", "gold", "gold_lit", "gold_pale", "gold_pale"], 7, 2)
        k.rope("Body", [(*at(sg * .60, -.27, 1.22), .11), (*at(sg * .78, .10, 1.62), .08), (*at(sg * .82, .20, 2.02), .02)], ["gold", "gold_pale"], 5, 1)
        k.rope("Body", [(*at(sg * .77, -.82, 1.66), .09), (*at(sg * 1.18, -.72, 1.86), .06), (*at(sg * 1.45, -.78, 2.2), .02)], ["gold_lit", "gold_pale"], 5, 1)
        # Whiskers and cheek mane.
        k.rope("Body", [(*at(sg * .46, 2.0, .16), .085), (*at(sg * 1.0, 2.25, .38), .07), (*at(sg * 1.55, 1.95, .05), .06), (*at(sg * 2.0, 1.95, -.5), .05), (*at(sg * 2.45, 2.25, -.35), .015)], "gold_pale", 5, 3)
        for i in range(6):
            a = (75 - 32 * i) * pi / 180
            p = at(sg * .74 * cos(a * .8), .10, .10 + .52 * sin(a))
            q = at(sg * (.74 * cos(a * .8) + .95 * cos(a) + .1), -1.05 + .10 * i, .10 + 1.32 * sin(a))
            k.leaf("Body", p, q, .25, way(sg * cos(a), .9, sin(a)), ("glow_flame", "gold", "red_dark") if i % 2 else ("red_lit", "red", "red_dark"), .12, belly=.45)
        k.leaf("Body", at(sg * .82, .30, .30), at(sg * 1.5, -.25, .52), .2, way(sg * .2, 1, .3), ("gold_lit", "gold", "red_dark"), .08, belly=.4)
    for i in range(4):
        k.leaf("Body", at(0, .42 - .32 * i, .78), at(0, -.55 - .34 * i, 1.52 - .16 * i), .2, way(1, 0, 0), ("red_lit", "red", "red_dark"), .2, belly=.4)
    # Beard.
    for sx, l in ((0, 1.05), (.26, .8), (-.26, .8)):
        k.leaf("Body", at(sx * .7, 1.45, -.92), at(sx * 1.4, 1.35, -.95 - l), .13, way(0, 1, 0), ("red_lit", "red", "red_dark"), .1, belly=.4)
    k.jewel("Body", at(0, .98, .70), way(0, .6, 1), .19, "glow_pearl", "gold_pale", n=6, tall=1.3)


def clouds(k):
    """Auspicious clouds carry the lowest coil."""
    for x, f, z, r in ((-.55, .3, .85, .95), (.75, .2, .72, .82), (1.75, -.1, .55, .62), (-1.6, .1, .55, .66), (.1, 1.0, .50, .66),
                       (.2, -.75, .55, .66), (-2.25, .35, .3, .42), (2.45, .2, .3, .40)):
        k.ball("Body", (x, f, z), (r, r * .86, z if z < r else r * .8), "cloud", n=9, k=5, low=("cloud_shade", .4))
    for x, f, z, r, sg in ((-.62, 1.22, .95, .36, 1), (1.0, 1.08, .78, .32, -1), (2.1, .42, .55, .24, -1)):
        pts = []
        for i in range(12):
            a = i / 11 * 1.5 * 2 * pi
            q = r * (1 - .72 * i / 11)
            pts.append((x + sg * q * cos(a), f + .02 * i, z + q * sin(a), .055))
        k.rope("Body", pts, "gold_lit", 3, 1, jitter=0)
