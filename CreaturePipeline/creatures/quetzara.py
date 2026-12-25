"""Quetzara, Secret of the Primal Jungle: a feathered serpent deity rising from her own coil."""
from math import cos, pi, sin

from creatures._secret_kit import Sculpt, V, mix, place
from generators.blocks import P


PALETTE = {
    "teal": "13a89e", "teal_lit": "3fd6bd", "teal_dark": "0b6f78", "deep": "0a4652",
    "cobalt": "2b55d4", "cobalt_lit": "5b8bf2", "cobalt_dark": "1b2f86",
    "lime": "b6e34a", "lime_dark": "6fae2c", "scarlet": "e23b3b", "scarlet_lit": "ff6f58", "scarlet_dark": "9a1f36",
    "belly": "ffe2a6", "belly_shade": "f0b968", "gold": "eaa733", "gold_lit": "ffd86b", "gold_dark": "a8651d",
    "beak": "ffcf5c", "beak_dark": "d98a2b", "mouth": "6b1630", "tongue": "ff7a8a", "ivory": "fff6df",
    "ink": "151225", "white": "ffffff", "iris": "ffb524", "glow_jade": "5dffc4",
}

PIVOTS = {"Wing_L": P(.72, -.45, 4.95), "Wing_R": P(-.72, -.45, 4.95)}

COIL = [(2.55, -2.35, 1.75, .13), (2.75, -1.75, 1.05, .22), (2.72, -.9, .55, .34)] + [
    (mix(2.55, 1.55, t) * cos(a), mix(2.4, 1.5, t) * sin(a), mix(.52, .98, t), mix(.45, .92, t))
    for t in (0, .125, .25, .375, .5, .625, .75, .875, 1) for a in [(-2 + 372 * t) * pi / 180]] + [(.95, .92, 1.12, .9), (.1, .78, 1.12, .8)]
NECK = [(.1, -.2, .7, 1.05), (.06, -.95, 1.9, 1.12), (.02, -1.12, 2.9, 1.06), (0, -.52, 3.95, 1.0), (0, .04, 4.85, .92),
        (0, -.28, 5.75, .74), (0, -.66, 6.55, .62), (0, -.5, 7.2, .6)]


def build(b):
    k = Sculpt(b)
    body(k)
    wings(k)
    head(k)
    regalia(k)


def body(k):
    tones = ("teal", "teal_lit", "teal_dark")
    k.rope("Body", COIL, lambda j, i, n: "belly_shade" if i in (5, 6) else "deep", 8, 3, up=(0, 0, 1), jitter=0)

    def hide(r, q):
        d = abs(r % 12 - 6) + 2 * abs(q - (2 if r % 2 == 0 else 2.5))
        return "scarlet" if d < 1.2 else "cobalt" if d < 3.2 else "lime" if d < 4.6 else tones[(r + q) % 3]
    k.scales("Body", COIL, 40, 5, -50, 142, hide, lift=.04)
    k.rope("Body", NECK, lambda j, i, n: ("belly", "belly_shade")[j % 2] if i in (7, 8, 9, 10) else "deep", 12, 2, lateral=(1, 0, 0), jitter=0)
    k.scales("Body", NECK, 19, 7, -32, 212, lambda r, q: "lime" if (r + 2 * abs(q - 3)) % 7 == 0 else tones[(r + q) % 3], lift=.04, lateral=(1, 0, 0), start=.14, stop=1)
    # Tail fan.
    tip = V(COIL[0][:3])
    for i in range(5):
        a = (i - 2) * 27 * pi / 180
        way = V((.25 * sin(a) + .1, -.5 * cos(a) + .1 * i * 0, 0)) + V((sin(a) * .9, 0, cos(a) * .9))
        n = V((.3, .9, .1))
        k.plume("Body", tip - way * .1, tip + way * .75 + V((0, .1, 0)), tip + way * (1.75 - .16 * abs(i - 2)) + V((.05, -.35, 0)), .24, n,
                (("cobalt_lit", "cobalt", "cobalt_dark"), ("scarlet_lit", "scarlet", "scarlet_dark"))[i % 2], ("gold_lit", "cobalt_dark"), tipslot="lime")
    k.ring("Body", tip + V((.03, .15, -.18)), (.0, -.55, .7), .2, .07, "gold_lit", 9, 4)


def wings(k):
    root, elbow, wrist, end = V((.7, -.45, 4.95)), V((1.75, -.75, 5.55)), V((2.75, -.80, 6.55)), V((3.35, -.75, 7.35))
    k.rope("Wing_L", [(*root, .36), (*elbow, .31), (*wrist, .24), (*end, .08)], lambda j, i, n: ("teal", "teal_lit")[j % 2] if i < 5 else "teal_dark", 8, 2, pair=True)
    n = V((0, 1, .12))
    # Primaries, secondaries and coverts overlap like roof tiles, the smallest row in front.
    for i in range(8):
        t = i / 7
        base = wrist.lerp(end, min(1, t * 1.15)) + V((0, -.07, 0)) if i > 1 else elbow.lerp(wrist, .55 + .4 * i)
        a = mix(-72, 58, t) * pi / 180
        size = mix(2.2, 2.75, 1 - abs(t - .45) * 1.4)
        d = V((cos(a), -.10, sin(a)))
        k.plume("Wing_L", base, base + d * size * .52 + V((0, .1, -.04)), base + d * size + V((0, -.12, -.12)), .30, n,
                ("cobalt_lit", "cobalt", "cobalt_dark"), pair=True, tipslot="scarlet" if i % 2 else "lime")
    for i in range(7):
        t = i / 6
        base = root.lerp(elbow, t * 1.6) if t < .6 else elbow.lerp(wrist, (t - .6) * 2)
        a = mix(-98, -40, t) * pi / 180
        d = V((cos(a), -.06, sin(a)))
        k.leaf("Wing_L", base + V((0, .02, 0)), base + d * mix(1.5, 1.8, t), .24, n, ("teal_lit", "teal", "teal_dark"), .08, True, .6)
    for i in range(9):
        t = i / 8
        base = root.lerp(elbow, t * 2) if t < .5 else elbow.lerp(end, (t - .5) * 2)
        a = mix(-86, 12, t) * pi / 180
        d = V((cos(a), .0, sin(a)))
        k.leaf("Wing_L", base + V((0, .27, .10)), base + d * .95 + V((0, .16, 0)), .22, n, ("lime", "lime_dark", "teal_dark") if i % 2 else ("scarlet_lit", "scarlet", "scarlet_dark"), .08, True, .6)
        # Back row, so that the wing is finished from behind.
        k.leaf("Wing_L", base + V((0, -.27, .10)), base + d * 1.15 + V((0, -.24, 0)), .25, -n, ("teal_lit", "teal", "teal_dark"), .07, True, .6)
    for c, r in ((root.lerp(elbow, .55), .37), (elbow.lerp(wrist, .72), .31)):
        k.ring("Wing_L", c, elbow - root if r > .35 else wrist - elbow, r, .075, "gold_lit", 10, 4, pair=True)
    k.jewel("Wing_L", elbow.lerp(wrist, .72) + V((-.02, .29, .02)), (0, 1, .1), .15, "glow_jade", "gold", True, 6)


def head(k):
    o, axis, up = V((0, -.72, 7.55)), V((0, 1, -.13)), V((0, .13, 1))
    at, way = place(o, axis, up)

    def tint(j, i, slot):
        if i in (2, 3) and j < 6:
            return "cobalt" if j % 2 else "cobalt_lit"
        if 6 < i < 11 and j < 6:
            return "belly"
        return slot
    k.form("Body", o, axis, up, [
        (0, .34, .36, .40, "teal_dark"), (.28, .70, .64, .56, "teal_dark"), (.75, .88, .76, .58, "teal"), (1.2, .84, .66, .5, "teal"),
        (1.55, .64, .46, .36, "teal_lit"), (1.85, .50, .36, .24, "gold", -.02), (2.2, .38, .32, .16, "beak", -.05),
        (2.55, .24, .26, .12, "beak", -.12), (2.78, .09, .12, .16, "beak_dark", -.24)], 12, tint)
    # Lower jaw, tongue and fangs: a calm half open beak.
    jaw = V((0, 1, -.42))
    k.form("Body", at(0, .75, -.36), jaw, V((0, .42, 1)), [
        (0, .55, .12, .22, "belly"), (.5, .52, .1, .24, "belly_shade"), (1.0, .36, .08, .2, "beak_dark"), (1.45, .12, .05, .1, "beak_dark")], 10,
        lambda j, i, slot: "mouth" if i in (1, 2, 3) else slot)
    k.leaf("Body", at(0, 1.1, -.5), at(0, 2.2, -.80), .16, way(0, .2, 1), ("tongue", "tongue", "mouth"), .05)
    for d, x, h in ((1.72, .40, .34), (2.05, .33, .24)):
        k.horn("Body", at(x, d, -.16), at(x * .92, d + .05, -.18 - h), .16, "ivory", 0, 5, True)
    for sx in (1, -1):
        k.box("Body", at(sx * .2, 2.42, .10), (.09, .16, .08), "gold_dark", .02)
    k.orb("Body", at(.60, 1.10, .20), .43, way(.52, .84, .06), "iris", "ink", lid="cobalt_dark", pair=True, stern=.6, open_=57, wide=60, slit=True, glint=(-.42, .12))
    # Feathered brows sweep back over the temples.
    for i, (l, z, slots) in enumerate(((1.75, .85, ("gold_lit", "gold", "gold_dark")), (1.55, .45, ("scarlet_lit", "scarlet", "scarlet_dark")), (1.35, .05, ("cobalt_lit", "cobalt", "cobalt_dark")))):
        k.leaf("Body", at(.70, 1.42 - .34 * i, .60 - .25 * i), at(1.62 + .10 * i, .62 - .3 * i, .98 - .52 * i), .22, way(.3, .5, 1), slots, .1, True, .4)
    # Headdress: two fans of long plumes.
    root = at(0, .15, .35)
    for i in range(11):
        a = (i - 5) * 17.5 * pi / 180
        size = 2.75 - .11 * abs(i - 5)
        d = V((sin(a), 0, cos(a)))
        r = root + d * .35 + V((0, -.12, 0))
        k.plume("Body", r, r + d * size * .55 + V((0, -.28, 0)), r + d * size + V((0, -.05 - .35 * cos(a), 0)), .30, V((0, 1, .25)),
                (("cobalt_lit", "cobalt", "cobalt_dark"), ("teal_lit", "teal", "teal_dark"))[i % 2], ("gold_lit", "scarlet"), tipslot="lime")
    for i in range(10):
        a = (i - 4.5) * 17.5 * pi / 180
        d = V((sin(a), 0, cos(a)))
        r = root + d * .38 + V((0, .14, 0))
        k.leaf("Body", r, r + d * 1.35 + V((0, -.05, 0)), .20, V((0, 1, .25)), ("scarlet_lit", "scarlet", "scarlet_dark"), .08, belly=.6)
    # Gold brow plate with a jade stone.
    for i in range(9):
        a = (i - 4) * 20 * pi / 180
        d = V((sin(a), 0, cos(a)))
        r = root + d * .52 + V((0, .30, 0))
        k.leaf("Body", r, r + d * (.62 if i % 2 else .44), .15, V((0, 1, .2)), ("gold_lit", "gold", "gold_dark"), .08, belly=.4)
    k.ring("Body", root + V((0, .26, 0)), (0, 1, .1), .60, .11, "gold", 16, 5, arc=(-.06, .56))
    k.jewel("Body", at(0, .95, .74), way(0, .45, 1), .2, "glow_jade", "gold_lit", n=6, tall=1.4)
    k.leaf("Body", at(0, 1.1, .66), at(0, 2.05, .30), .17, way(0, .3, 1), ("gold_lit", "gold", "gold_dark"), .1, belly=.35)


def regalia(k):
    # Broad collar of feathers, gold and jade on the chest.
    c = V((0, -.10, 5.38))
    for i in range(11):
        a = (90 + (i - 5) * 27) * pi / 180
        p = c + V((.74 * cos(a), .72 * sin(a), 0))
        q = c + V((1.32 * cos(a), 1.28 * sin(a), -.72))
        k.leaf("Body", p, q, .23, V((cos(a), sin(a), .7)), (("scarlet_lit", "scarlet", "scarlet_dark"), ("cobalt_lit", "cobalt", "cobalt_dark"))[i % 2], .1, belly=.6)
    k.ring("Body", c + V((0, 0, .02)), (0, -.1, 1), .84, .13, "gold", 16, 5)
    k.ring("Body", c + V((0, -.03, .2)), (0, -.1, 1), .79, .08, "gold_lit", 16, 4)
    k.jewel("Body", c + V((0, .98, -.12)), (0, 1, .15), .3, "glow_jade", "gold_lit", n=8, tall=1.2)
    for sg in (1, -1):
        k.jewel("Body", c + V((sg * .55, .78, -.06)), (sg * .55, .8, .15), .15, "scarlet", "gold_lit", n=6)
    k.drop("Body", c + V((0, 1.10, -.68)), (.24, .16, .42), "gold_lit")
