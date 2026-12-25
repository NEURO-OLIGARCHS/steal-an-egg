"""Nullmantis, a mantis blown from black glass. Void Eclipse.

Hard facets with violet light in the seams, folded glass wings and two scythes that hold the light longest.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "glass": "1a1628", "glass_mid": "2c2542", "glass_light": "473c66", "glass_edge": "6d5c96", "glass_shine": "a99ad6", "core": "3d1f66", "under": "55318c",
    "ink": "0a0812", "white": "ffffff", "eye_rim": "120d20", "mouth": "26103a", "wing": "372a63", "wing_light": "57448f",
    "glow_violet": "a957ff", "glow_hot": "e7c9ff", "glow_eye": "a94dff", "glow_seam": "8f3dff",
}
PIVOTS = {"Leg_F_L": P(.8, .3, 3.5), "Leg_F_R": P(-.8, .3, 3.5), "Leg_B_L": P(.85, -1.0, 3.3), "Leg_B_R": P(-.85, -1.0, 3.3),
          "Wing_L": P(1.05, 1.25, 5.55), "Wing_R": P(-1.05, 1.25, 5.55)}


def build(b):
    k = Kit(b)

    # Walking legs: a high knee, a needle shin and a lit joint.
    for bone, hip, knee, foot in (("Leg_F_L", (.8, .3, 3.45), (2.35, 1.0, 4.3), (3.0, 1.75, .06)), ("Leg_B_L", (.85, -1.0, 3.25), (2.5, -2.1, 4.35), (3.15, -3.15, .06))):
        h, n, f = map(Vector, (hip, knee, foot))
        k.tube(bone, [h, h.lerp(n, .45) + Vector((0, 0, .1)), n], [.34, .4, .2], ["glass_mid", "glass_light"], 5, True)
        k.ball(bone, n, (.27, .27, .27), "glass_shine", True, 6, 4)
        k.tube(bone, [n, n.lerp(f, .3), n.lerp(f, .8), f], [.2, .3, .15, .03], ["glass_light", "glass", "glass_edge"], 5, True)
        out = Vector((f.x - n.x, f.y - n.y, 0)).normalized()
        for q in (.35, .55):
            c = n.lerp(f, q) + out * .12
            k.tube(bone, [c, c + out * .5 + Vector((0, 0, .18))], [.13, .01], ["glass_edge"], 4, True)
        k.tube(bone, [n.lerp(f, .92) - out * .1, f + out * .5], [.13, .03], ["glass_mid"], 4, True)

    # Abdomen: segmented glass that rises to a hooked end, with light between the plates.
    spine = [Vector(p) for p in ((0, -.5, 3.55), (0, -1.45, 3.45), (0, -2.4, 3.55), (0, -3.25, 3.9), (0, -3.95, 4.5), (0, -4.35, 5.25))]
    size = (.95, 1.2, 1.15, .95, .66, .2)
    k.tube("Body", spine, [q * .84 for q in size], ["glow_seam"], 8)
    for i in range(5):
        a, c = spine[i], spine[i + 1]
        k.tube("Body", [a.lerp(c, .06), a.lerp(c, .3), a.lerp(c, .84)], [size[i] * .96, size[i] * 1.08, (size[i + 1] * .95)], ["glass_light", "glass_mid" if i % 2 else "glass"], 8)
        d = (c - a).normalized()
        up = Vector((0, -d.z, d.y)) * -1
        up = up if up.z > 0 else -up
        k.crystal("Body", a.lerp(c, .4) + up * size[i] * .8, a.lerp(c, .4) + up * (size[i] * .95 + .5) - d * -.35, .34, ["glass_mid", "glass_edge", "glow_violet"], 4)
    k.crystal("Body", spine[-1] - Vector((0, -.1, .15)), spine[-1] + Vector((0, .45, .95)), .34, ["glass_edge", "glow_violet"], 5)

    # Folded wings of glass, one pair over the other.
    for side in (1, -1):
        k.slab("Body", [(side * .2, .35, 5.5), (side * 1.15, -.2, 5.25), (side * 1.9, -2.2, 4.75), (side * 1.55, -4.3, 4.35), (side * .75, -3.3, 4.75), (side * .15, -1.4, 5.2)], .16, "wing", "glass_edge", normal=(side * .45, -.1, 1), bulge=.14)
        k.slab("Body", [(side * .3, .3, 5.72), (side * .95, -.1, 5.6), (side * 1.45, -1.7, 5.3), (side * 1.05, -3.2, 5.05), (side * .5, -2.3, 5.35), (side * .2, -1.0, 5.6)], .14, "wing_light", "glass_shine", normal=(side * .45, -.1, 1), bulge=.12)
        for a, c in (((.45, .0, 5.92), (1.02, -2.9, 5.32)), ((.75, -.4, 5.86), (1.3, -1.9, 5.5)), ((1.3, -.9, 5.32), (1.55, -3.9, 4.62))):
            k.tube("Body", [(side * a[0], a[1], a[2]), (side * c[0], c[1], c[2])], [.055, .02], ["glow_violet"], 3)

    # Thorax: an upright faceted breastplate over a lit core.
    k.tube("Body", [(0, -.6, 3.4), (0, .3, 4.1), (0, .85, 5.2), (0, 1.0, 6.2)], [.95, .9, .8, .5], ["glow_seam"], 7)
    for i, (f, z, w, h) in enumerate(((.95, 3.75, .82, .72), (1.45, 4.55, .95, .78), (1.62, 5.45, .82, .72))):
        for side in (1, -1):
            k.slab("Body", [(side * .06, f + .06, z - h * .62), (side * w * .72, f - .28, z - h * .3), (side * w * 1.02, f - .5, z + h * .28), (side * w * .5, f - .12, z + h * .62), (side * .06, f + .04, z + h * .4)], .3,
                   "glass_mid" if i % 2 else "glass_light", "glass", normal=(side * .45, 1, .1), bulge=.16)
    for z, r in ((3.9, 1.12), (4.75, 1.12), (5.6, .95)):
        for side in (1, -1):
            k.slab("Body", [(side * r * .55, .4 + (z - 3.9) * .3, z + .4), (side * r * 1.05, .1 + (z - 3.9) * .3, z + .1), (side * r * .95, -.4 + (z - 3.9) * .3, z - .38), (side * r * .5, .2 + (z - 3.9) * .3, z - .42)], .22, "glass", "glass_edge", normal=(side, .2, .1), bulge=.1)
    k.jewel("Body", (0, 1.78, 5.02), (0, 1, .1), .34, "glow_hot", "glass_edge", n=6, tall=1.4)
    for side in (1, -1):
        k.crystal("Body", (side * .8, .7, 6.0), (side * 1.75, .35, 6.75), .55, ["glass_mid", "glass_edge", "glow_violet"], 5)

    # Head: a wide wedge with huge lit eyes set on its corners.
    head = (0, 1.55, 7.35)
    k.chunk("Body", head, (1.55, 1.0, .95), "glass_mid", .9, ev=1.0, n=10, k=7, paint=lambda x, f, z: "glass_light" if z > .35 else "glass" if z < -.4 else None)
    k.slab("Body", [(-1.1, 2.25, 7.95), (0, 2.55, 7.72), (1.1, 2.25, 7.95), (.55, 2.0, 8.4), (0, 2.1, 8.75), (-.55, 2.0, 8.4)], .26, "glass_light", "glass_edge", normal=(0, 1, .5), bulge=.14)
    k.slab("Body", [(-.55, 2.45, 7.05), (.55, 2.45, 7.05), (.28, 2.55, 6.4), (0, 2.6, 6.2), (-.28, 2.55, 6.4)], .4, "glass", "glass_mid", normal=(0, 1, -.1), bulge=.1)
    for side in (1, -1):
        c = Vector((side * 1.42, 1.95, 7.62))
        n = Vector((side * .62, 1, .12))
        k.chunk("Body", c - n * .1, (.92, .72, 1.02), "eye_rim", .95, ev=1, n=12, k=8, rot=(0, side * 20, 0))
        k.pad("Body", c + n * .42, n, 1.36, 1.6, .26, "glow_eye", 12, .95, .8, turn=side * -.3)
        k.pad("Body", c + n * .65, n, .62, .8, .1, "ink", 10, 1, .85, turn=side * -.3, shift=(-.14 * side, -.04))
        k.pad("Body", c + n * .64, n, .8, .34, .09, "glow_hot", 9, 1, .85, shift=(-.1 * side, -.46))
        k.pad("Body", c + n * .72, n, .3, .3, .07, "white", 7, 1, shift=(-.28, .3))
        k.pad("Body", c + n * .7, n, .15, .15, .07, "white", 6, 1, shift=(.16, -.3))
        k.slab("Body", [(side * .55, 2.72, 7.98), (side * 1.4, 2.72, 8.36), (side * 2.3, 1.95, 8.95), (side * 1.5, 2.3, 8.72), (side * .7, 2.45, 8.4)], .26, "glass", "glass_edge", normal=(side * .3, 1, .3), bulge=.08)
        # Mandibles.
        k.tube("Body", [(side * .42, 2.62, 6.75), (side * .62, 2.95, 6.35), (side * .2, 3.1, 6.05)], [.17, .15, .02], ["glass_edge", "glow_violet"], 5)
        # Antennae made of stacked slivers.
        feeler = curve([(side * .45, 1.9, 8.5, .13), (side * .9, 1.7, 9.5, .1), (side * 1.75, 1.35, 10.2, .08), (side * 2.6, 1.3, 9.95, .03)], 2)
        k.tube("Body", [p[:3] for p in feeler], [p[3] for p in feeler], ["glass_edge", "glass_mid"], 4)
        k.gem("Body", feeler[-1][:3], .17, "glow_violet")
    k.crystal("Body", (0, 1.7, 8.35), (0, 1.3, 9.75), .6, ["glass_mid", "glass_edge", "glow_violet"], 5)

    # Scythe arms: folded in front, long blades with a burning edge.
    k.ball("Wing_L", (1.1, 1.25, 5.55), (.44, .44, .44), "glass_edge", True, 7, 5)
    k.tube("Wing_L", [(1.1, 1.25, 5.55), (1.95, 1.75, 4.75), (2.5, 2.35, 4.25)], [.36, .46, .26], ["glass_mid", "glass_light"], 5, True)
    k.ball("Wing_L", (2.52, 2.38, 4.25), (.32, .32, .32), "glow_violet", True, 6, 4)
    k.tube("Wing_L", [(2.52, 2.38, 4.25), (2.95, 2.6, 5.4), (3.05, 2.85, 6.55)], [.28, .42, .3], ["glass_light", "glass_mid"], 5, True)
    for z in (4.9, 5.4, 5.9):
        k.tube("Wing_L", [(2.85, 2.85, z), (2.72, 3.3, z + .14)], [.13, .01], ["glass_shine"], 4, True)
    outer = curve([(3.0, 2.55, 6.35), (3.4, 2.9, 7.6), (3.75, 3.8, 7.95), (3.6, 4.6, 6.95), (2.95, 4.95, 5.4), (2.2, 4.75, 4.2)], 2)
    inner = curve([(3.05, 3.05, 6.25), (3.15, 3.3, 6.7), (3.2, 3.7, 6.8), (3.1, 4.05, 6.2), (2.7, 4.4, 5.25), (2.2, 4.75, 4.18)], 2)
    mid = [tuple(p + (q - p) * .68 for p, q in zip(a, c)) for a, c in zip(outer, inner)]
    k.sheet("Wing_L", [[a, m, c] for a, m, c in zip(outer, mid, inner)], lambda i, j: (.1, .34, .06)[j] * (1 - .06 * i), lambda i, j, front: "glass_edge" if i < 0 else ("glass_light" if i % 2 else "glass_mid") if j == 0 else "glow_violet", True)
    k.tube("Wing_L", outer, [.12, .13, .13, .12, .11, .1, .09, .08, .06, .04, .02], ["glass_shine", "glass_edge"], 4, True)
    k.ball("Wing_L", (3.04, 2.85, 6.5), (.36, .34, .36), "glass_edge", True, 7, 5)
