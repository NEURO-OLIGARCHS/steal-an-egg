"""Puffrost, a ball-shaped seal pup of Frostpine Hollow that wears a broken ice floe as a swim ring."""
from math import sin, cos, pi, radians

from mathutils import Vector
from generators.blocks import P
from creatures._late_kit import Kit

PALETTE = dict(
    fur="a9c1e0", fur_dark="7f9ac4", spot="6a84b4", white="fbfdff", cream="eef5ff", shade="c9d9ee", ink="161a33", nose="2a2f52", mouth="43325c",
    iris="26356f", glint="7fb7ff", spark="ffffff", blush="f4a6bd", ice="6cc8f0", ice_deep="3a97d6", ice_light="b4ecff", snow="ffffff",
    glow_ice="a5f1ff", flipper="6b86b8", flipper_dark="4d659a", claw="2f3a63")
PIVOTS = {}


def build(b):
    k = Kit(b)

    # Ball body, white belly, darker saddle.
    def coat(d):
        if d.y > .25 and d.z < .5 or d.z < -.72:
            return "white"
        return "fur_dark" if d.z > .1 and d.y < -.35 else None
    body = k.blob("Body", (0, -.55, 3.05), (3.35, 3.6, 3.05), "fur", 2.7, 18, 10, paint=coat)
    for d, w, h, t in (((.9, -.75, .75), .85, .6, 20), ((-.6, -1, .95), .95, .68, -15), ((.25, -1, .35), .62, .5, 5), ((1, -.25, .15), .42, .32, 0),
                       ((-1, -.2, .3), .7, .52, 12), ((-1, -.75, -.05), .36, .28, 0), ((.95, -.9, .05), .3, .24, 0)):
        k.disc("Body", *body.at(d), w, h, .08, "spot", 10, turn=t, sink=.25)

    # Fore flippers planted like chubby hands, with ridges and claws.
    k.slate("Body", [(2.6, .9, 2.7), (3.5, 1.05, 2.35), (4.5, 1.3, 1.25), (4.95, 1.75, .45), (4.6, 2.2, .3), (3.9, 2.35, .35), (3.1, 2.25, 1.0), (2.5, 1.8, 1.9)],
            .72, "flipper", "flipper_dark", "flipper_dark", .2, (.55, .35, .8), True)
    for i, (x, f) in enumerate(((4.75, 1.95), (4.35, 2.2), (3.95, 2.3))):
        b.spike("Body", P(x, f, .42), P(x + .16, f + .38, .14), width=.26, tip_width=.05, sides=5, slot="claw", mirror=True)
    k.slate("Body", [(2.9, 1.3, 2.75), (3.5, 1.4, 2.5), (4.2, 1.6, 1.62), (4.0, 1.95, 1.4), (3.3, 1.9, 1.85), (2.85, 1.7, 2.35)], .2, "fur_dark", "flipper", inset=.08,
            normal=(.55, .35, .8), pair=True)

    # Hind flippers fan up behind.
    k.sweep("Body", [((0, -3.6, 1.75), 1.2, 1.0), ((0, -4.7, 1.6), .7, .6)], "fur_dark", 10, dome=(0, .2))
    for x0, x1, f1, z1, w in ((.35, 1.95, -6.2, 2.75, .62), (.25, 1.2, -6.4, 3.45, .56), (.1, .45, -6.35, 3.75, .5)):
        k.lock("Body", (x0, -4.6, 1.6), (x1, f1, z1), w, ("flipper", "flipper_dark", "flipper_dark"), (0, .5, 1), True, .3)

    # Head melts into the ball.
    def mask(d):
        if d.y > .1 and d.z < .1 and abs(d.x) < .85 or d.z < -.35:
            return "white"
        return "fur_dark" if d.z > .45 and d.y < .1 else None
    with k.pose((0, .8, 5.4), 1.0, (0, 4, 0)):
        head = k.blob("Head", (0, .95, 6.35), (2.75, 2.45, 2.15), "fur", 2.4, 18, 10, paint=mask)
        k.blob("Head", (.52, 3.28, 5.88), (.68, .55, .52), "cream", 2.3, 10, 7, pair=True)
        k.blob("Head", (0, 3.2, 5.5), (.42, .42, .36), "white", 2.3, 8, 5)
        k.blob("Head", (0, 3.72, 6.3), (.4, .26, .27), "nose", 2.6, 10, 6)
        k.box("Head", (-.12, 3.97, 6.4), (.17, .05, .08), "spark", 0, jitter=0)
        k.rope("Head", [(.62, 3.76, 5.66), (.34, 3.88, 5.52), (0, 3.78, 5.76)], .055, "mouth", 4, True)
        p, n = head.at((.6, 1, .2))
        k.eye("Head", p, (n.x * .8, n.y, .1), .66, .78, "iris", "glint", pupil=(.5, .56), turn=-6)
        for s in (1, -1):
            k.blob("Head", (1.0 * s, 2.92, 7.72 + .06 * s), (.3, .2, .17), "cream", 2.4, 8, 5, (18, 10 * s, 0))
        k.disc("Head", *head.at((1, 1, -.22)), .4, .24, .08, "blush", 8, pair=True)
        # Frosted whiskers: icicles with a bright core.
        for i, (z0, x1, f1, z1) in enumerate(((6.05, 2.75, 3.65, 6.55), (5.85, 2.95, 3.6, 5.8), (5.65, 2.6, 3.7, 5.1))):
            k.shard("Head", (.85, 3.55, z0), (x1, f1, z1), .13, ("glow_ice",) if i == 1 else ("ice_light", "ice"), 4, .3, .5, True)
        # Snowdrift tuft on the crown.
        k.blob("Head", (0, .75, 8.35), (1.15, 1.05, .34), "snow", 2.2, 10, 5)
        for x, f, x1, f1, z1, w in ((0, .9, .1, .1, 9.55, .42), (.45, .75, .95, .15, 9.05, .32), (-.45, .75, -.85, .2, 9.1, .34)):
            k.lock("Head", (x, f, 8.4), (x1, f1, z1), w, ("snow", "cream", "shade"), (0, 1, .4), thick=.3)

    # Ice floe collar: broken slabs, snow on top, bright seams between them and icicles below.
    c = Vector((0, .35, 4.75))
    count = 9
    k.ring("Body", c, (0, .2, 1), 2.95, .3, "glow_ice", 18, 5)
    for i in range(count):
        a0, a1 = radians(360 / count * i + 3), radians(360 / count * (i + 1) - 3)
        r1 = 4.05 + (.35, -.05, .2, .1, .4, 0, .25, -.1, .3)[i]
        lift = (.06, -.05, .1, 0, -.08, .08, -.03, .05, -.06)[i]
        at = lambda a, r, z: c + Vector((sin(a) * r, cos(a) * r, z + lift + .2 * cos(a) * r * -.9))
        mid = (a0 + a1) / 2
        rim = [at(a0, 2.55, 0), at(a0, r1 - .25, 0), at(mid, r1 + .12, 0), at(a1, r1 - .1, 0), at(a1, 2.55, 0)]
        k.slate("Body", rim, .78, "ice_light", "ice", "ice_deep", .12, (0, 0, 1))
        k.slate("Body", [c + (q - c) * (.985 if j in (0, 4) else .93) + Vector((0, 0, .46)) for j, q in enumerate(rim)], .24, "snow", "cream", "cream", .1, (0, 0, 1))
        if i % 2 == 0:
            q = at(mid + .1, r1 - .45, -.35)
            k.shard("Body", q, q - Vector((0, 0, .8 + .25 * (i % 4 == 0))), .2, ("ice_light", "ice"), 5, .2, .9)
