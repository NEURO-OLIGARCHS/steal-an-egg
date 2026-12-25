"""Mossloth (asset key Mossbun), a sleepy baby jungle sloth: shaggy amber fur, a moss mantle, a hibiscus and long claws."""
from mathutils import Vector

from creatures._middle_kit import Kit

PALETTE = {
    "fur": "e08f3e", "fur_light": "ffb95a", "fur_dark": "b5622b", "fur_deep": "84431f",
    "face": "ffe6b8", "face_shade": "f3c98c", "mask": "6d3b2b", "nose": "33202b", "mouth": "5a2a2c", "cheek": "ff8f78",
    "ink": "271c2c", "white": "ffffff", "iris": "a35a1c", "iris_light": "ffb63e", "spark": "ffffff",
    "moss": "86c534", "moss_light": "b7e04a", "moss_dark": "4f9434", "fern": "3d8a45", "claw": "fff0cf", "claw_shade": "e0bd86",
    "petal": "ff5b57", "petal_shade": "ff8d72", "pollen": "ffd24a", "bud": "ffb02e",
}
PIVOTS = {"Leg_F_L": (1.7, .2, 4.6), "Leg_F_R": (-1.7, .2, 4.6), "Leg_B_L": (1.0, .05, 1.5), "Leg_B_R": (-1.0, .05, 1.5)}
for name, (x, f, z) in PIVOTS.items():
    PIVOTS[name] = Vector((x, -f, z))


def build(b):
    k = Kit(b)
    B = "Body"
    fur, warm, deep = ("fur_light", "fur", "fur_dark"), ("fur", "fur_dark", "fur_deep"), ("fur_dark", "fur_deep", "fur_deep")
    green, lime = ("moss", "moss_dark", "moss_dark"), ("moss_light", "moss", "moss_dark")

    # Pear-shaped body with a pale tummy and two rows of hanging locks.
    k.block(B, (0, -.1, 2.95), (3.7, 3.2, 3.9), "fur", 1.0, 2, top=(.8, .8), bands=((.34, "fur_dark"),))
    k.block(B, (0, 1.2, 2.75), (2.35, .9, 2.5), "face", .45, 2, top=.86, bands=((.3, "face_shade"),))
    k.fringe(B, (0, -.1, 2.35), (1.72, 1.5), (-198, 18), 11, 1.35, .42, (warm, deep), .16)
    k.fringe(B, (0, -.1, 3.55), (1.6, 1.42), (-205, 25), 10, 1.3, .44, (fur, warm), .2)
    for x, z in ((0, 3.6), (-.42, 3.0), (.42, 3.0), (0, 2.45)):
        k.leaf(B, (x, 1.58, z), (x * .9, 1.8, z - .72), .3, (0, 1, .1), ("face", "face_shade", "face_shade"), .1)
    k.block(B, (0, -1.8, 1.65), (.8, .7, .8), "fur_dark", .28, 1)

    # Stubby hind legs that peek out under the fur.
    leg = "Leg_B_L"
    k.block(leg, (1.05, .1, 1.05), (1.35, 1.4, 1.5), "fur_dark", .4, 1, pair=True)
    k.block(leg, (1.1, .55, .38), (1.3, 1.9, .76), "fur_deep", .3, 1, (0, 0, 8), pair=True)
    for i in range(3):
        x = .72 + .4 * i
        k.limb(leg, [(x, 1.35, .42), (x + .03, 1.85, .36), (x + .05, 2.15, .1)], [.17, .15, .04], ["claw_shade", "claw"], 1, True, tip=0)

    # Long arms that swing from the shoulder and rest on hooked claws.
    arm = "Leg_F_L"
    k.limb(arm, [(1.45, .1, 4.75), (2.2, .2, 3.95), (2.6, .55, 2.7), (2.5, 1.05, 1.5)], [(.62, .68), (.7, .75), (.62, .66), (.55, .6)], ["fur", "fur", "fur_light"], 2, True)
    k.block(arm, (2.48, 1.16, 1.2), (1.35, 1.3, .8), "fur_dark", .3, 1, (-12, 0, 0), pair=True)
    for x, f, z, dx, l, tone in ((2.75, .3, 3.9, .5, 1.3, warm), (2.95, .75, 3.0, .32, 1.35, fur), (2.45, -.35, 3.75, .1, 1.4, deep), (2.75, -.05, 2.75, .2, 1.3, warm), (2.2, .95, 3.3, .05, 1.2, fur)):
        k.leaf(arm, (x - .12, f, z), (x + dx, f + (.25 if f > 0 else -.35), z - l), .42, (1, f * .8, .2), tone, .15, True)
    for i in range(3):
        x = 2.06 + .42 * i
        k.limb(arm, [(x, 1.55, 1.12), (x + .02, 2.12, .98), (x + .02, 2.42, .52), (x, 2.3, .06)], [.19, .19, .15, .04], ["claw_shade", "claw", "claw"], 1, True, tip=0)

    # Wide head, heart-shaped face and the drooping sloth mask.
    with k.at((0, .55, 6.25), (0, 5, 0)):
        k.block(B, (0, 0, 0), (4.3, 3.1, 3.3), "fur", 1.15, 2, top=.92, bands=((.3, "fur_dark"),))
        k.panel(B, [(-1.62, .5), (-1.2, 1.12), (-.45, 1.18), (0, .86), (.45, 1.18), (1.2, 1.12), (1.62, .5), (1.58, -.45), (1.0, -1.12), (0, -1.36), (-1.0, -1.12), (-1.58, -.45)],
                .8, "face", "face_shade", .16, f=1.74)
        k.block(B, (0, 1.75, -.48), (1.75, .75, 1.15), "face", .36, 2)
        for s in (1, -1):
            with k.at((1.0 * s, 1.8, .02), (0, -52 * s, 7 * s)):
                k.panel(B, [(-.5, -.95), (-.1, -1.12), (.42, -.95), (.62, .1), (.5, .72), (0, .92), (-.5, .72), (-.62, .1)], .3, "mask", bevel=.09, f=.1)
        k.eyes(B, (.86, 2.02, .22), .98, 1.04, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=7, roll=0,
               lid="mask", cover=.12, slope=-.26, look=(-.04, -.04), iris=.84, pupil=.48, rim=.08)
        k.block(B, (0, 2.12, -.18), (.74, .42, .46), "nose", .16, 1, top=1.12)
        k.block(B, (-.14, 2.34, -.04), (.2, .06, .1), "spark", .02, 0)
        k.smile(B, (0, 2.1, -.82), 1.5, .3, .065, "mouth", .1)
        k.grin(B, (0, 2.2, -.76), .56, .3, "mouth", "cheek")
        for x in (1.18,):
            k.dot(B, (x, 1.86, -.62), (.3, 1, -.1), (.52, .36), "cheek", .04, pair=True)
        # Shaggy cheeks and a parted fringe.
        for x, f, z, dx, dz, w in ((2.0, .85, .75, .5, -1.25, .46), (2.05, .6, -.1, .42, -1.15, .46), (1.75, .75, -.8, .32, -1.0, .42), (2.0, -.2, .3, .45, -1.4, .5), (1.85, -.3, -.55, .4, -1.2, .46)):
            k.leaf(B, (x, f, z), (x + dx, f - .05, z + dz), w, (1, .5, .2), fur if z > .2 else warm, .18, True)
        k.fringe(B, (0, -.05, .55), (2.0, 1.45), (-168, -12), 7, 1.5, .5, (warm, deep), .1)
        k.fringe(B, (0, -.05, -.45), (1.95, 1.42), (-165, -15), 6, 1.35, .5, (deep, warm), .08)
        for x, dx, w in ((.25, .55, .4), (.75, .75, .42), (1.25, .75, .4)):
            k.leaf(B, (x, 1.0, 1.52), (x + dx, 1.92, .98 - .1 * x), w, (0, .8, .7), fur, .18, True)
        k.leaf(B, (-.1, 1.0, 1.55), (-.02, 2.05, 1.02), .3, (0, .8, .7), warm, .16)

        # Moss cap with fern sprouts and a hibiscus over one ear.
        for x, f, z, w, d, h, tone, tilt in ((0, -.1, 1.62, 2.5, 2.0, .5, "moss", 0), (-1.15, .15, 1.4, 1.3, 1.5, .55, "moss_light", -22), (1.0, -.45, 1.5, 1.4, 1.4, .5, "moss_dark", 16),
                                           (-.35, -.6, 1.9, 1.3, 1.1, .45, "moss_light", -5), (.55, .45, 1.72, .95, .9, .4, "moss_light", 8)):
            k.block(B, (x, f, z), (w, d, h), tone, .2, 1, (0, tilt, 12 * x))
        for x, f, z, l, tone in ((-1.75, .5, 1.25, .85, lime), (-1.35, -.5, 1.3, 1.0, green), (1.65, -.5, 1.3, .9, green), (.6, -1.35, 1.45, 1.0, lime), (-.5, -1.3, 1.5, .9, green)):
            k.leaf(B, (x, f, z), (x * 1.12, f * 1.25, z - l), .34, (x, f, .5), tone, .13)
        for tip, w in (((-.75, -.55, 3.05), .3), ((-.1, -.8, 3.3), .32), ((.5, -.6, 2.85), .28)):
            k.leaf(B, (-.15, -.45, 1.95), tip, w, (0, .7, .4), ("moss_light", "fern", "fern"), .1, belly=.55)
        k.flower(B, (1.5, .95, 1.32), (.62, .7, .5), 1.0, "petal", "pollen", 5, shade="petal_shade")
        k.leaf(B, (1.75, .75, 1.1), (2.75, .45, 1.5), .32, (0, .8, .6), ("moss", "fern", "fern"), .1)

    # Moss mantle over the shoulders and down the back, with amber buds.
    for x, f, z, w, d, h, tone, rot in ((1.62, .2, 4.72, 1.75, 1.9, .55, "moss", (4, 26, 8)), (-1.62, .15, 4.72, 1.75, 1.9, .6, "moss_light", (4, -26, -8)),
                                       (0, -1.42, 4.1, 2.4, .6, 1.3, "moss_dark", (-14, 0, 0)), (.55, -1.6, 3.35, 1.2, .5, 1.3, "moss", (-4, 0, 6)), (-.7, -1.6, 3.6, 1.0, .5, 1.0, "moss_light", (-6, 0, -8))):
        k.block(B, (x, f, z), (w, d, h), tone, .2, 1, rot)
    k.fringe(B, (0, -.2, 4.45), (1.95, 1.65), (-190, 10), 9, 1.0, .42, (green, lime), .22)
    for x, f, z, l, tone in ((2.3, .75, 4.6, .8, green), (1.75, 1.15, 4.62, .75, lime), (2.45, .1, 4.5, .95, lime)):
        k.leaf(B, (x, f, z), (x + .22, f + .16, z - l), .34, (.8, .6, .4), tone, .13, True)
    for x, f, z in ((.75, -1.92, 3.7), (-.55, -1.92, 3.85), (.35, -1.9, 2.95)):
        k.dot(B, (x, f, z), (0, -1, .2), .3, "bud", .1)
    k.report()
