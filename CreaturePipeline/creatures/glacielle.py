"""Glacielle, Secret of the Frostpine Hollow: the ice sorceress queen with a crown of icicles and a frozen gown."""
from math import cos, pi, sin

from creatures._secret_kit import Face, Sculpt, V, around, mix


PALETTE = {
    "skin": "fdeef3", "skin_lit": "ffffff", "skin_shade": "e8d6ee", "lip": "b03a78", "lip_lit": "d9609c", 
    "ink": "1d1b3f", "shadow": "6d6fd0", "white": "ffffff", "brow": "8fa3dc",
    "hair": "f4f8ff", "hair_mid": "cfdcf7", "hair_shade": "a9bbe8",
    "sapphire": "2c49b8", "sapphire_lit": "4c74e0", "sapphire_dark": "1b2b7a",
    "ice": "a9dcff", "ice_lit": "dcf4ff", "ice_mid": "7db8f2", "frost": "ffffff", "silver": "c3cbe6", "silver_dark": "8d97c4",
    "lining": "2a2f86", "glow_ice": "a6f3ff", "glow_eye": "7fe6ff",
}

PIVOTS = {}
FACE = Face((0, .04, 7.62), .80, .78, .80, 1.0, nose=.15, socket=.08, cheek=.05, eye=(.44, .04), nose_y=(.12, -.30), nose_w=.10, muzzle=.05, chin=.06,
            wide=((-1, .16), (-.93, .28), (-.8, .46), (-.6, .68), (-.3, .88), (0, .97), (.3, 1), (.6, .93), (.84, .66), (.96, .34), (1, .1)))


def build(b):
    k = Sculpt(b)
    gown(k)
    bodice(k)
    k.section("Crest", arms)
    head(k)
    k.section("Crest", collar)
    k.section("Crest", staff)


def gown(k):
    # Bell gown: sapphire at the waist melts into frost at the hem. The train spreads behind.
    rings = [(4.35, .72, .58, "sapphire_dark"), (3.8, 1.05, .92, "sapphire", 0, -.05, .03), (3.0, 1.48, 1.4, "sapphire_lit", 0, -.16, .06),
             (2.1, 1.88, 1.9, "ice_mid", 0, -.34, .075), (1.2, 2.25, 2.42, "ice", 0, -.55, .085), (.45, 2.6, 2.95, "ice_lit", 0, -.8, .095), (.06, 2.82, 3.25, "frost", 0, -.95, .10)]
    k.drape("Body", rings, 27, 9, ("lining", .25))
    # Snow crystals drift over the lower skirt.
    for a, z, r in ((128, 1.05, .30), (52, 1.05, .30), (155, 1.75, .22), (25, 1.75, .22), (-20, 1.1, .3), (200, 1.1, .3), (235, 1.6, .24), (305, 1.6, .24)):
        t = (z - .45) / 1.65
        c = around((0, mix(-.8, -.34, t)), mix(2.6, 1.88, t) + .10, mix(2.95, 1.9, t) + .10, a, z)
        k.star("Body", c, (c.x, c.y + .5, .9), r, "frost", .05, 6, .34)
    # Icicle hem and frozen overskirt petals.
    for i in range(18):
        a = i * 20 + 10
        p = around((0, -.92), 2.68, 3.1, a, .62)
        q = around((0, -.98), 2.98 + .1 * (i % 2), 3.42 + .1 * (i % 2), a, .05)
        k.leaf("Body", p, q, .24, V((p.x, p.y + .9, .8)), (("ice_lit", "ice", "ice_mid"), ("frost", "ice_lit", "ice"))[i % 2], .12, belly=.4)
    for i in range(9):
        a = 90 + (i - 4) * 36 + (18 if i > 4 else 0) * 0
        if i == 4:
            continue
        p = around((0, -.02), .84, .70, a, 4.28)
        q = around((0, -.35), 1.95, 1.92, a, 2.0 - .28 * (i % 2))
        k.plume("Body", p, p.lerp(q, .5) + V((p.x, p.y, 0)) * .30, q, .36, V((p.x, p.y, .5)), (("ice", "ice_mid", "sapphire"), ("silver", "silver_dark", "sapphire"))[i % 2], thick=.09, tipslot="frost")
    # Snowflake embroidery on the front panel.
    k.slab("Body", [(-.30, .62, 4.25), (.30, .62, 4.25), (.52, 1.60, 2.1), (0, 2.02, 1.15), (-.52, 1.60, 2.1)], .13, "frost", "silver", bulge=.12)
    for z, f, r in ((3.35, 1.22, .24), (2.45, 1.66, .30)):
        flake(k, V((0, f, z)), V((0, 1, .42)), r, "sapphire", .05)


def flake(k, c, n, r, slot, w, arms_=6):
    """Six armed crystal star with side barbs."""
    from creatures._secret_kit import basis
    s, u, n = basis(n)
    for i in range(arms_):
        a = i * 2 * pi / arms_ + pi / 2
        d = s * cos(a) + u * sin(a)
        k.leaf("Body", c, c + d * r, w * 1.2, n, (slot, slot, slot), w, belly=.75)
        e = s * cos(a + 1.0) + u * sin(a + 1.0)
        g = s * cos(a - 1.0) + u * sin(a - 1.0)
        for q in (e, g):
            k.horn("Body", c + d * r * .55, c + d * r * .62 + q * r * .34, w * 1.2, slot, 0, 3, jitter=0)


def bodice(k):
    rings = [(4.2, .84, .68, "silver"), (4.4, .72, .58, "silver"), (4.75, .60, .48, "sapphire"), (5.1, .66, .52, "sapphire_dark"), (5.42, .82, .64, "sapphire"),
             (5.72, .92, .68, "sapphire_dark"), (6.0, .90, .58, "sapphire"), (6.2, .66, .44, "sapphire_dark"), (6.34, .36, .34, "silver")]
    k.drape("Body", rings, 14)
    k.rope("Body", [(0, -.02, 6.2, .33), (0, .02, 6.5, .245), (0, .06, 6.95, .27)], "skin_shade", 9, 1)
    k.ring("Body", (0, .0, 6.38), (0, .1, 1), .34, .075, "silver", 12, 4)
    k.jewel("Body", (0, .56, 4.36), (0, 1, 0), .2, "glow_ice", "frost", n=6)
    # Fan of ice crystals over the chest.
    for i in range(7):
        a = (i - 3) * 24 * pi / 180
        p = V((.30 * sin(a), .62 - .10 * abs(sin(a)), 5.42))
        k.leaf("Body", p, p + V((.62 * sin(a), .04 - .12 * abs(sin(a)), .30 + .32 * cos(a))), .13, (sin(a) * .5, 1, .1), ("frost", "ice_lit", "ice_mid"), .1, belly=.55)
        k.leaf("Body", p + V((0, .02, -.02)), p + V((.26 * sin(a), -.03, -.30 - .28 * cos(a))), .10, (sin(a) * .5, 1, 0), ("ice", "ice_mid", "ice_mid"), .08, belly=.5)
    k.jewel("Body", (0, .74, 5.42), (0, 1, .05), .21, "glow_ice", "silver", n=8, tall=1.25)
    # Fur and crystal shoulders.
    for i in range(5):
        a = (-70 + 35 * i) * pi / 180
        c = V((.98, .42 * sin(a), 6.02 + .10 * cos(a)))
        k.ball("Body", c, (.30, .24, .24), "frost" if i % 2 else "hair_mid", True, 7, 4)
    for i, (x, f, h) in enumerate(((1.0, .18, .75), (1.18, -.08, 1.05), (.98, -.32, .85))):
        k.horn("Body", (x, f, 6.1), (x + .34 + .1 * i, f - .12, 6.1 + h), .26, ("ice_lit", "ice", "ice_mid")[i], 0, 5, True)


def arms(k):
    for s, e, w, aim, palm, curl in (((.98, 0, 5.85), (1.72, .18, 5.05), (2.25, .92, 5.62), (.1, .35, 1), (-.6, .7, 0), (1.2, 1.25, 1.3, 1.3)),
                                     ((-.98, 0, 5.85), (-1.82, .12, 5.15), (-2.42, .92, 5.15), (-.45, .8, .30), (.2, -.1, 1), (.15, .25, .4, .55))):
        k.rope("Body", [(*s, .27), (*[mix(a, c, .5) for a, c in zip(s, e)], .245), (*e, .22)], ["sapphire", "sapphire_lit", "sapphire", "sapphire_lit"], 8, 2)
        # Trailing sleeve opens like a frozen bell flower.
        d = (V(w) - V(e))
        k.rope("Body", [(*e, .20), (*(V(e) + d * .4), .27), (*(V(e) + d * .82), .40)], ["sapphire_lit", "ice_mid", "ice", "ice_lit"], 9, 2)
        m = V(e) + d * .74
        for i, (o, l) in enumerate(((-.16, 1.0), (.02, 1.55), (.18, 1.1))):
            k.plume("Body", m + V((0, o, -.18)), m + V((0, o * 2.2 - .15, -.75 * l * .7)), m + V((0, o * 2.2 - .30, -1.05 * l)), .24, V((1 if w[0] > 0 else -1, .25, .1)), ("ice_lit", "ice", "ice_mid"), thick=.06, tipslot="frost")
        k.ring("Body", V(e) + d * .82, d, .40, .055, "silver", 10, 4)
        k.rope("Body", [(*(V(e) + d * .75), .15), (*w, .115)], "skin", 7, 1)
        k.hand("Body", w, aim, palm, .72, "skin", curl=curl, thumb=1)


def head(k):
    F = FACE
    s, p = F.at, F.pts

    def paint(x, y, front):
        u = abs(x)
        if not front:
            return "skin_shade"
        if u < .13 and -.32 < y < .2 or u < .5 and .3 < y or u < .16 and y < -.8:
            return "skin_lit"
        return "skin_shade" if y < -.93 or .1 < u < .26 and -.3 < y < 0 or u < .2 and -.45 < y < -.32 else "skin"
    k.head("Body", F, "skin", slot_at=paint, rows=F.rows[:-2], back=5)
    k.decal("Body", p([(.13, -.02), (.2, .15), (.38, .245), (.62, .25), (.86, .24), (.78, .06), (.66, -.09), (.44, -.15), (.24, -.13)]), s, .025, "shadow", True)
    k.decal("Body", p([(.15, -.02), (.22, .12), (.38, .195), (.58, .19), (.82, .19), (.73, .04), (.62, -.08), (.44, -.125), (.26, -.10)]), s, .05, "ink", True)
    k.decal("Body", p([(.19, -.02), (.25, .08), (.38, .14), (.54, .13), (.67, .07), (.60, -.045), (.45, -.09), (.29, -.075)]), s, .075, "white", True)
    k.decal("Body", p([(.29, .03), (.33, .125), (.42, .145), (.51, .125), (.55, .03), (.50, -.07), (.42, -.09), (.34, -.07)]), s, .095, "glow_eye", True)
    k.decal("Body", p([(.365, .03), (.39, .09), (.45, .09), (.475, .03), (.45, -.04), (.39, -.04)]), s, .115, "ink", True)
    k.decal("Body", p([(.31, .08), (.35, .125), (.39, .085), (.35, .045)]), s, .13, "white", True)
    k.stroke("Body", [(*p([(.12, .30)])[0], .018), (*p([(.36, .385)])[0], .045), (*p([(.62, .40)])[0], .04), (*p([(.86, .30)])[0], .01)], s, .05, "brow", True)
    k.decal("Body", p([(0, -.50), (.07, -.475), (.16, -.505), (.26, -.555), (.14, -.575), (0, -.57), (-.14, -.575), (-.26, -.555), (-.16, -.505), (-.07, -.475)]), s, .05, "lip", depth=.1)
    k.decal("Body", p([(.24, -.565), (.13, -.585), (0, -.58), (-.13, -.585), (-.24, -.565), (-.15, -.65), (0, -.68), (.15, -.65)]), s, .055, "lip_lit", depth=.1, dome=.02)
    for x, y in ((.74, -.02), (.80, -.12)):
        k.decal("Body", p([(x - .05, y), (x, y - .06), (x + .05, y), (x, y + .06)]), s, .03, "glow_ice", True, .08, .02)
    # Hair: smooth cap, face framing locks, a heavy braid over the right shoulder.
    k.cap("Body", (0, -.10, 8.0), .90, (0, -.55, 1), 104, "hair_mid", n=12, k=4)
    for sg in (1, -1):
        for pts, tone in ((((.10, .62, 8.52, .20), (.55, .60, 8.42, .24), (.88, .28, 7.95, .20), (.92, .20, 7.3, .14), (.80, .34, 6.75, .03)), "hair"),
                          (((.20, .30, 8.78, .24), (.75, .12, 8.45, .26), (.98, -.12, 7.7, .24), (.95, -.18, 6.95, .16), (1.05, -.05, 6.5, .03)), "hair_mid")):
            k.rope("Body", [(x * sg, f, z, r) for x, f, z, r in pts], lambda j, i, n, t=tone: t if i % 2 else "hair_shade" if t != "hair" else "hair_mid", 6, 2)
    # Long hair falls down the back in broad locks with frosted tips.
    for i in range(7):
        u = (i - 3) / 3
        k.plume("Body", (u * .72, -.62 + .25 * u * u, 8.15), (u * 1.0, -1.18 + .30 * u * u, 6.4), (u * .95, -1.35 + .1 * u * u, 4.3 + .55 * abs(u)), .30, (u * .4, -1, .1),
                ("hair", "hair_mid", "hair_shade") if i % 2 else ("hair_mid", "hair_shade", "hair_shade"), thick=.14, tipslot="ice")
    # Crown of icicles on a silver band.
    band = []
    for i in range(15):
        a = (90 + (i - 7) * 19) * pi / 180
        band.append((.86 * cos(a), -.02 + .84 * sin(a), 8.36 + .05 * sin(a), .075))
    k.rope("Body", band, "silver", 5, 1, up=(0, 0, 1))
    for i, (x, f, z, _) in enumerate(band):
        h = (1.75, .72, 1.2, .55, .85, .45, .6, .4)[abs(i - 7)]
        o = V((x, f, 0)) * .28
        k.horn("Body", (x, f, z - .02), V((x, f, z + h)) + o, .20 if i % 2 else .15, ("ice_lit", "ice", "frost")[i % 3] if i != 7 else "ice_lit", 0, 5)
        if i % 2:
            k.horn("Body", V((x, f, z + .04)) * 1.0 + o * .15, V((x, f, z + h * .45)) + o * .8, .12, "ice_mid", 0, 4)
    k.jewel("Body", (0, .90, 8.50), (0, 1, .1), .17, "glow_ice", "silver", n=6, tall=1.5)
    for i in (4, 10):
        x, f, z, _ = band[i]
        k.jewel("Body", (x * 1.05, f * 1.06, z + .04), (x, f, 0), .10, "sapphire_lit", "silver", n=6)
    k.drop("Body", (.84, .10, 7.08), (.11, .11, .30), "silver", True)
    k.drop("Body", (.84, .10, 6.84), (.13, .13, .22), "glow_ice", True)


def collar(k):
    """Standing collar of ice blades behind the head."""
    for i in range(9):
        a = (i - 4) * 23 * pi / 180
        p = V((.62 * sin(a), -.46, 6.18 + .12 * cos(a)))
        l = 2.15 - .20 * abs(i - 4)
        q = p + V((sin(a) * l * .98, -.52, cos(a) * l * .92))
        k.leaf("Body", p, q, .30, (sin(a) * -.2, 1, .35), (("ice", "ice_mid", "sapphire_lit"), ("ice_lit", "ice", "sapphire"))[i % 2], .13, belly=.55)
        k.drop("Body", q + V((0, .02, .02)), (.12, .12, .2), "glow_ice" if i % 2 == 0 else "frost")


def staff(k):
    x, f = 2.32, 1.12
    k.rope("Body", [(x + .16, f - .12, .1, .07), (x + .06, f - .05, 3.0, .085), (x, f, 5.9, .085), (x - .02, f, 8.0, .10)], ["silver", "silver_dark", "silver"], 6, 1)
    k.horn("Body", (x + .16, f - .12, .3), (x + .17, f - .13, .0), .16, "ice_mid", 0, 5)
    for z, r in ((5.25, .14), (6.25, .14), (7.75, .17)):
        k.ring("Body", (x + .02, f, z), (0, 0, 1), r, .055, "frost", 8, 4)
    c = V((x - .02, f, 8.75))
    # Crescent of ice cradles a hovering snow crystal.
    for sg in (1, -1):
        k.rope("Body", [(c.x + sg * .02, f, 7.95, .13), (c.x + sg * .55, f, 8.10, .14), (c.x + sg * .82, f, 8.7, .11), (c.x + sg * .62, f, 9.35, .02)], ["ice_mid", "ice", "ice_lit", "frost"], 5, 2)
        k.horn("Body", (c.x + sg * .74, f, 8.42), (c.x + sg * 1.22, f, 8.72), .16, "ice_lit", 0, 4)
    flake(k, c, V((.15, 1, 0)), .60, "glow_ice", .075)
    flake(k, c + V((-.01, -.10, 0)), V((-.15, -1, 0)), .46, "ice_lit", .07)
    k.jewel("Body", c + V((.01, .05, 0)), (.15, 1, 0), .15, "sapphire_lit", "frost", n=6)
