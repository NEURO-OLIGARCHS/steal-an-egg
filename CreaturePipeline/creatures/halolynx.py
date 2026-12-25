"""Haloswan (asset key Halolynx), a heavenly swan: a tall S neck, layered wings, a star diadem and a floating halo."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit

PALETTE = {
    "ivory": "fffaf0", "ivory_shade": "e9e6f2", "pearl": "f6ecdc", "sky_pale": "d2ecff", "sky": "9dd2ff", "sky_deep": "5fa8f2", "blue": "3f7fdc",
    "gold": "f0b035", "gold_light": "ffe08a", "gold_dark": "bd7c27", "bill": "ff9a3d", "bill_light": "ffbf63", "mask": "2a2f5a", "foot": "f28b36", "foot_dark": "c9642a",
    "ink": "1c2147", "white": "ffffff", "iris": "2f7fe6", "iris_light": "8fe6ff", "spark": "ffffff", "cheek": "ffb3c6",
    "glow_halo": "ffe48a", "glow_star": "fff3c0", "glow_sky": "8fe3ff",
}
PIVOTS = {"Leg_F_L": (.95, -.1, 1.9), "Leg_F_R": (-.95, -.1, 1.9), "Wing_L": (1.75, .55, 3.9), "Wing_R": (-1.75, .55, 3.9)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))
WHITE, PALE, SKY, DEEP = ("ivory", "ivory_shade", "sky_pale"), ("ivory", "sky_pale", "sky"), ("sky_pale", "sky", "sky_deep"), ("sky", "sky_deep", "blue")


def build(b):
    k = Kit(b)
    B = "Body"

    # Boat-shaped body with a full breast.
    k.stack(B, [(1.35, 1.15, 1.7, .8, 0, -.1), (1.75, 1.75, 2.45, 1.2, 0, -.1), (2.6, 2.05, 2.85, 1.45, 0, 0), (3.6, 1.9, 2.7, 1.4, 0, 0), (4.3, 1.45, 2.1, 1.05, 0, .1), (4.65, .9, 1.4, .7, 0, .2)], "ivory", 2)
    k.block(B, (0, 2.1, 3.2), (2.9, 1.9, 2.7), "ivory", .9, 2, (-14, 0, 0), top=.8)
    # Breast feathers in three scalloped rows.
    for row, (z, f, n, w, tone) in enumerate(((4.15, 2.75, 3, .62, PALE), (3.45, 3.0, 4, .6, WHITE), (2.75, 2.95, 3, .62, PALE))):
        for i in range(n):
            x = (i - (n - 1) / 2) * .74
            p = Vector((x, f - .22 * x * x, z))
            k.quill(B, p, p + Vector((x * .12, .12 - .1 * row, -.95)), w * .55, (x * .4, 1, .15), tone, .1)

    # Arched neck and a proud head.
    neck = [Vector((0, 1.75, 3.9)), Vector((0, 2.55, 4.75)), Vector((0, 2.6, 5.7)), Vector((0, 1.85, 6.5)), Vector((0, 1.35, 7.35)), Vector((0, 1.55, 8.2))]
    k.limb(B, neck, [(1.05, 1.0), (.86, .8), (.7, .66), (.62, .6), (.62, .62), (.7, .7)], ["ivory"], 2, corner=.7)
    for i, (p, r) in enumerate(((neck[1].lerp(neck[2], .3), .98), (neck[1].lerp(neck[2], .62), .9))):
        k.collar(B, p, (0, .15, 1), r - .02, .2, "gold", 14)
    k.dot(B, (0, 3.42, 5.02), (0, 1, 0), (.62, .8), "gold_light", .2, 6)
    k.dot(B, (0, 3.58, 5.02), (0, 1, 0), (.36, .5), "glow_sky", .14, 6)
    with k.at((0, 1.95, 8.75), (-4, 0, 0)):
        k.block(B, (0, -.05, .05), (2.35, 2.3, 2.1), "ivory", .75, 2)
        k.block(B, (0, .95, -.32), (1.5, .8, .95), "mask", .3, 2)
        k.block(B, (0, 1.72, -.4), (1.08, 1.55, .5), "bill", .22, 2, (-9, 0, 0), top=.8)
        k.block(B, (0, 1.65, -.72), (.88, 1.25, .26), "gold_dark", .1, 1, (-9, 0, 0))
        k.block(B, (0, 1.05, .0), (.7, .62, .55), "mask", .2, 1)
        k.block(B, (0, 2.32, -.42), (.62, .34, .3), "bill_light", .12, 1)
        k.eyes(B, (.82, .92, .3), .82, .98, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=27, pitch=4, look=(-.05, 0), lid="ivory_shade", cover=.12,
               slope=.12, iris=.84, pupil=.46, rim=.1, lash="ink")
        k.dot(B, (1.02, .72, -.42), (1, .8, 0), (.42, .3), "cheek", .05, pair=True)
        # Crest feathers sweep back; the diadem sits in front of them.
        for x, z1, f1, w, tone in ((0, 1.35, -2.2, .34, PALE), (.45, 1.05, -2.0, .3, SKY), (.85, .55, -1.75, .28, PALE)):
            k.quill(B, (x * .8, -.6, .85 - x * .3), (x * 1.5, f1, z1), w, (x * .6, .2, 1), tone, .12, x > 0)
        band = [Vector((1.22, -.1, .62)), Vector((1.05, .75, .85)), Vector((.5, 1.12, 1.0)), Vector((0, 1.2, 1.05))]
        k.limb(B, band, [(.08, .15)] * 4, ["gold"], 0, True, axis=(0, 1, 0), tip=0)
        for x, f, z, r in ((0, 1.18, 1.42, .52), (.62, .98, 1.22, .32), (1.08, .5, 1.0, .24)):
            k.star(B, (x, f, z), (x * .9, 1, .1), r, "gold_light", .16, rim="gold", pair=x > 0)
        k.dot(B, (0, 1.24, 1.42), (0, 1, .1), .22, "glow_star", .1)
    # Halo tilted back above the crown.
    with k.at((0, 1.5, 10.75), (12, 0, 0)):
        k.ring(B, (0, 0, 0), (0, 0, 1), 1.3, .15, "glow_halo", 20, 5, up=(0, 1, 0))
        for i in range(4):
            a = pi / 4 + pi / 2 * i
            k.star(B, (1.3 * cos(a), 1.3 * sin(a), .02), (cos(a), sin(a), .3), .3, "gold_light", .16, rim="gold")

    # Raised wings: arm, coverts and two feather decks, each fanning from the wrist.
    w = "Wing_L"
    arm = [Vector((1.55, .75, 3.75)), Vector((2.75, .5, 4.9)), Vector((3.75, .1, 6.0)), Vector((4.35, -.4, 6.55))]
    k.limb(w, arm, [(.62, .55), (.56, .5), (.42, .4), (.24, .24)], ["ivory", "ivory", "ivory_shade"], 1, True, corner=.6)
    prim = (((3.95, -.2, 6.35), (5.35, -1.5, 7.75), .42, DEEP), ((3.85, -.2, 6.15), (5.75, -1.75, 6.85), .44, SKY), ((3.65, -.2, 5.85), (5.8, -1.9, 5.85), .46, DEEP),
            ((3.4, -.2, 5.5), (5.5, -2.0, 4.85), .46, SKY), ((3.05, -.15, 5.1), (5.0, -2.1, 3.95), .46, DEEP), ((2.65, -.1, 4.7), (4.3, -2.15, 3.2), .46, SKY), ((2.2, 0, 4.3), (3.45, -2.15, 2.65), .46, DEEP))
    for i, (p, q, width, tone) in enumerate(prim):
        k.quill(w, p, Vector(q) + Vector((0, -.06 * i, 0)), width, (.45, 1, .25), tone, .12, True)
    mid = (((3.9, .1, 6.25), (5.05, -.85, 6.95), .36, PALE), ((3.7, .12, 5.95), (5.15, -1.0, 6.05), .38, WHITE), ((3.4, .15, 5.6), (4.95, -1.1, 5.2), .4, PALE), ((3.0, .2, 5.15), (4.5, -1.2, 4.4), .4, WHITE),
           ((2.55, .25, 4.7), (3.85, -1.25, 3.65), .4, PALE), ((2.1, .35, 4.25), (3.05, -1.2, 3.1), .4, WHITE))
    for p, q, width, tone in mid:
        k.quill(w, p, q, width, (.45, 1, .25), tone, .14, True)
    for i in range(5):
        p = arm[0].lerp(arm[1], i / 2) if i < 3 else arm[1].lerp(arm[2], (i - 2) / 2.2)
        k.quill(w, p + Vector((.05, .42, .1)), p + Vector((.62, .15, -.85)), .34, (.35, 1, .2), WHITE if i % 2 else PALE, .12, True)
    k.star(w, (3.05, .82, 5.35), (.3, 1, .2), .42, "gold_light", .2, rim="gold", pair=True)

    # Fanned tail with gold-tipped plumes and shingled back feathers.
    gilt = ("ivory", "sky_pale", "gold")
    k.block(B, (0, -2.6, 3.35), (2.0, 1.8, 1.5), "ivory", .55, 2, (24, 0, 0), top=.8)
    for i in range(5):
        x = (i - 2) * .55
        k.quill(B, (x * .8, -3.0, 3.75), (x * 2.1, -4.95 + .22 * abs(i - 2), 5.75 - .42 * abs(i - 2)), .5, (0, -.8, -.6), gilt if i % 2 == 0 else SKY, .14)
    for x in (-.62, 0, .62):
        k.quill(B, (x, -2.95, 3.35), (x * 1.9, -4.5, 4.25), .46, (0, -.7, -.7), WHITE if x else PALE, .14)
    for row, (f, z, n) in enumerate(((-.6, 4.62, 2), (-1.5, 4.35, 3), (-2.3, 4.12, 2))):
        for i in range(n):
            x = (i - (n - 1) / 2) * .82
            k.quill(B, (x, f + .5, z + .06), (x * 1.1, f - .6, z - .12), .4, (x * .3, -.1, 1), PALE if row % 2 else SKY, .13)

    # Webbed feet.
    leg = "Leg_F_L"
    k.block(leg, (.95, -.1, 1.6), (1.15, 1.4, .9), "ivory_shade", .35, 1, pair=True, bot=.75)
    k.limb(leg, [(.95, -.1, 1.5), (.98, -.05, .35)], [.27, .25], ["foot"], 1, True, tip=0)
    with k.at((1.02, .3, .1)):
        k.stack(leg, [(-.1, .3, .5, .15), (.12, .28, .46, .15), (.2, .2, .38, .12)], "foot", 1, True)
    for x in (-.5, 0, .5):
        k.limb(leg, [(1.02, .35, .16), (1.02 + x, 1.15 - abs(x) * .4, .13)], [(.2, .12), (.2, .1)], ["foot", "foot_dark"], 1, True, tip=.4)
    k.mesh(leg, [(1.02, .2, .02), (1.62, .95, .02), (1.02, 1.2, .02), (.42, .95, .02), (1.02, .2, .16), (1.62, .95, .12), (1.02, 1.2, .12), (.42, .95, .12)],
           [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ["foot_dark"] * 6, True)
    k.report()
