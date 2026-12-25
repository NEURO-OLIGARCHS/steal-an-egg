"""Astraphim, Secret of the Celestial Kingdom: a six winged seraph of interlocking rings around one calm eye."""
from math import cos, pi, sin

from creatures._secret_kit import Sculpt, V, basis, mix
from generators.blocks import P


PALETTE = {
    "ivory": "fffaf0", "ivory_mid": "f0e6dc", "ivory_shade": "cfc3d6", "sky": "9fd3ff", "sky_mid": "5a9df0", "sky_dark": "2e4fb4",
    "rose": "ffc2cf", "rose_mid": "f08fb0", "dusk": "7d63c8",
    "gold": "eeb040", "gold_lit": "ffe08c", "gold_dark": "aa7026", "white": "ffffff", "ink": "17173c", "iris": "2f6fe0", "iris_lit": "6fc4ff",
    "glow_halo": "fff0a8", "glow_star": "fffbe0", "glow_iris": "8fe9ff",
}

PIVOTS = {"Wing_L": P(1.05, -.55, 5.3), "Wing_R": P(-1.05, -.55, 5.3)}
C = V((0, .15, 5.25))


def build(b):
    k = Sculpt(b)
    eye(k)
    rings(k)
    for spec in WINGS:
        wing(k, *spec)
    crown(k)
    pendant(k)


def eye(k):
    r = 1.18
    k.ball("Body", C, (r, r, r), "white", n=12, k=8)
    look = V((0, 1, -.04))
    for scale, angle, slot in ((1.03, 44, "sky_dark"), (1.05, 39, "iris"), (1.07, 29, "iris_lit"), (1.085, 23, "iris"), (1.10, 16, "ink")):
        k.shell_cap("Body", C, r * scale, look, angle, slot, n=16, k=2)
    # Spokes of light in the iris.
    s, u, w = basis(look)
    for i in range(6):
        a = (i + .5) * pi / 3
        d = s * cos(a) + u * sin(a)
        p, q = [(w * cos(t) + d * sin(t)).normalized() * r * 1.105 for t in (.31, .60)]
        k.leaf("Body", C + p, C + q, .055, w, ("glow_iris", "glow_iris", "iris_lit"), .03, belly=.5)
    k.shell_cap("Body", C, r * 1.135, w + s * -.30 + u * .33, 9, "white", n=8, k=1)
    k.shell_cap("Body", C, r * 1.12, w + s * .24 + u * -.26, 5, "white", n=6, k=1)
    # Serene lids with a gold rim and fine lashes.
    k.cap("Body", C, r * 1.13, (0, .10, 1), 68, "ivory", n=16, k=3, depth=.05)
    k.cap("Body", C, r * 1.12, (0, .02, -1), 50, "ivory_mid", n=16, k=2, depth=.05)
    for axis, angle, rad in ((V((0, .10, 1)), 68, 1.14), (V((0, .02, -1)), 50, 1.13)):
        n = axis.normalized()
        k.ring("Body", C + n * r * rad * cos(angle * pi / 180), n, r * rad * sin(angle * pi / 180), .055, "gold", 20, 3)
    n = V((0, .10, 1)).normalized()
    s, u, _ = basis(n, (0, 1, 0))
    for i in range(7):
        a = (90 + (i - 3) * 19) * pi / 180
        d = s * cos(a) + u * sin(a)
        p = C + n * r * 1.14 * cos(68 * pi / 180) + d * r * 1.12
        k.leaf("Body", p, p + d * .34 + V((0, 0, .26 - .03 * abs(i - 3))), .055, V((0, .4, 1)), ("gold_lit", "gold", "gold_dark"), .05, belly=.35)
    # Star on the closed forehead of the lid.
    k.star("Body", C + V((0, .82, 1.08)), (0, .60, .80), .27, "gold_lit", .09, 4, .32)


def watcher(k, c, n, r, up=(0, 0, 1)):
    """Small gold rimmed eye set in a ring or a feather."""
    n = V(n).normalized()
    c = V(c)
    k.shell_cap("Body", c - n * r * .3, r * 1.22, n, 66, "gold_lit", n=8, k=1, up=up)
    k.shell_cap("Body", c - n * r * .12, r * 1.12, n, 56, "white", n=8, k=1, up=up)
    k.shell_cap("Body", c + n * r * .02, r * 1.10, n, 33, "iris", n=7, k=1, up=up)
    k.shell_cap("Body", c + n * r * .09, r * 1.10, n, 16, "ink", n=6, k=1, up=up)


def rings(k):
    for axis, r, w, slot, count, turn in (((0, 1, .05), 1.86, .19, ("gold_lit", "gold"), 8, .39), ((.25, .80, -.55), 2.32, .17, ("gold", "gold_dark"), 8, .1), ((-.18, .80, .58), 2.74, .17, ("gold_lit", "gold"), 8, .35)):
        s, u, n = basis(axis)
        if n.y < 0:
            n = -n
        # Flat bevelled band: a front face, an inner and an outer lip.
        m = 20
        vs, fs, cs, look = [], [], [], []
        for i in range(m):
            a = 2 * pi * i / m
            d = s * cos(a) + u * sin(a)
            for q, h in ((r - w, 0), (r - w * .45, .10), (r + w * .45, .10), (r + w, 0), (r, -.10)):
                vs.append(C + d * q + n * h)
            j = (i + 1) % m
            mid = s * cos(a + pi / m) + u * sin(a + pi / m)
            for q, o in enumerate((n - mid * .6, n, n + mid * .6, mid * .5 - n, -mid * .5 - n)):
                e = (q + 1) % 5
                fs.append((i * 5 + q, i * 5 + e, j * 5 + e, j * 5 + q))
                cs.append((slot[1], "ivory" if i % 4 == 2 else slot[0], slot[1], "gold_dark", "gold_dark")[q])
                look.append(o)
        k._faced("Body", vs, fs, cs, look)
        for i in range(count):
            a = 2 * pi * i / count + turn
            d = s * cos(a) + u * sin(a)
            watcher(k, C + d * r + n * .10, n, .20 if r < 2 else .22)
            if r > 2.5:
                k.horn("Body", C + d * (r + w * .8), C + d * (r + .52), .17, "gold_lit", 0, 4)


# joint, elbow, tip direction, first and last feather angle, length, tint
WINGS = (
    ((1.0, -.75, 6.05), (2.05, -.98, 7.25), (2.95, -.92, 8.55), 22, 92, 2.35, 0),
    ((1.10, -.85, 5.35), (2.45, -1.10, 5.75), (4.05, -.95, 5.95), -72, 14, 2.05, 1),
    ((1.0, -.75, 4.55), (1.95, -.90, 3.65), (2.75, -.80, 2.75), -108, -34, 1.95, 2),
)
TINTS = ((("ivory", "ivory_mid", "ivory_shade"), "sky", ("sky", "sky_mid", "sky_dark")), (("ivory", "ivory_mid", "ivory_shade"), "rose", ("rose", "rose_mid", "dusk")),
         (("ivory", "ivory_mid", "ivory_shade"), "sky_mid", ("sky", "sky_mid", "dusk")))


def wing(k, root, elbow, end, a0, a1, size, tint):
    root, elbow, end = V(root), V(elbow), V(end)
    main, tip, second = TINTS[tint]
    n = V((0, 1, .05))
    w = "Wing_L"
    k.rope(w, [(*root, .26), (*elbow, .22), (*end, .08)], ["ivory", "ivory_mid"], 7, 2, pair=True)

    def on(t):
        return root.lerp(elbow, t * 2) if t < .5 else elbow.lerp(end, t * 2 - 1)
    flip = tint == 2
    for i in range(7):
        t = i / 6
        p = on(mix(.34, 1, t)) + V((0, -.06 - .012 * i, 0))
        a = (mix(a0, a1, t) if not flip else mix(-20, -92, t)) * pi / 180
        l = size * (1 - .55 * (t - .62) ** 2 * 2)
        d = V((cos(a), -.05, sin(a)))
        k.plume(w, p, p + d * l * .5 + V((0, .08, .05)), p + d * l + V((0, -.12, 0)), .265, n, main, ("gold_lit", "iris") if i in (3, 5) and tint == 0 else None, True, .06, tipslot=tip)
    for i in range(6):
        t = i / 5
        p = on(mix(.12, .92, t)) + V((0, .06, 0))
        a = (mix(a0, a1, t) if not flip else mix(-14, -96, t)) * pi / 180
        d = V((cos(a), 0, sin(a)))
        k.leaf(w, p, p + d * size * .56, .23, n, second, .07, True, .62)
    for i in range(5):
        t = i / 4
        p = on(mix(.06, .88, t)) + V((0, .19, 0))
        a = (mix(a0, a1, t) if not flip else mix(-14, -96, t)) * pi / 180
        d = V((cos(a), 0, sin(a)))
        k.leaf(w, p, p + d * size * .30, .20, n, ("ivory", "ivory_mid", "ivory_shade"), .08, True, .6)
        if i % 2 == 0:
            k.leaf(w, p + V((0, -.40, 0)), p + V((0, -.40, 0)) + d * size * .48, .36, -n, ("ivory", "ivory_mid", "ivory_shade"), .06, True, .6)
    k.ring(w, root.lerp(elbow, .30), elbow - root, .28, .06, "gold_lit", 8, 3, True)
    if tint == 1:
        k.jewel(w, elbow + V((0, .24, 0)), (0, 1, 0), .13, "glow_iris", "gold", True, 6)


def crown(k):
    c = C + V((0, -.30, 3.42))
    k.ring("Body", c, (0, .32, 1), 1.05, .085, "glow_halo", 18, 4)
    k.ring("Body", c, (0, .32, 1), 1.22, .05, "gold", 18, 3)
    s, u, n = basis((0, .32, 1), (0, 1, 0))
    for i in range(10):
        a = i * pi / 5 + pi / 2
        d = s * cos(a) + u * sin(a)
        l = .62 if i % 2 == 0 else .36
        k.leaf("Body", c + d * 1.24, c + d * (1.24 + l) + n * l * .55, .09, n, ("gold_lit", "gold", "gold_dark"), .07, belly=.3)
    k.star("Body", c + V((0, .10, .95)), (0, 1, 0), .52, "glow_star", .10, 4, .26)
    k.star("Body", c + V((0, .02, .95)), (0, 1, 0), .40, "gold_lit", .10, 4, .34, turn=pi / 4)


def pendant(k):
    """A spear of light hangs below, wrapped by two ribbons."""
    k.lathe("Body", (0, .1, 0), ((.05, .01), (.75, .13, "glow_star"), (1.35, .17, "glow_halo"), (1.45, .32, "gold_dark"), (1.58, .36, "gold_lit"), (1.72, .22, "gold"), (2.05, .16, "ivory_mid"), (2.35, .20, "ivory"), (2.45, .42, "gold"), (2.62, .46, "gold_lit"), (2.85, .22, "gold"), (3.95, .20, "ivory")), "gold", 7)
    k.jewel("Body", (0, .58, 2.53), (0, 1, 0), .19, "glow_iris", "gold_lit", n=6)
    for i in range(8):
        a = i * pi / 4 + pi / 8
        d = V((cos(a), sin(a), 0))
        p = V((0, .1, 2.45)) + d * .36
        k.leaf("Body", p, p + d * .55 + V((0, 0, -.62)), .16, d + V((0, 0, .5)), ("ivory", "ivory_mid", "gold") if i % 2 else ("gold_lit", "gold", "gold_dark"), .08, belly=.5)
    for sg in (1, -1):
        k.plume("Body", (sg * .16, .1, 1.62), (sg * .95, .25, 1.35), (sg * .75, .1, .42), .20, (0, 1, .1), ("sky", "sky_mid", "sky_dark"), thick=.06, tipslot="gold_lit")
        k.plume("Body", (sg * .16, -.05, 1.66), (sg * .62, -.30, .95), (sg * 1.05, -.25, .22), .17, (0, 1, .1), ("rose", "rose_mid", "dusk"), thick=.06, tipslot="gold_lit")
    # Back plate, so that the eye is closed from behind: a sun with a cross of feathers.
    k.lathe("Body", C + V((0, -1.02, 0)), ((0, .72), (.12, .76, "gold"), (.20, .56, "gold_lit"), (.16, .40, "gold_dark"), (.34, .14, "gold_lit")), "gold_dark", 14, axis=(0, -1, 0))
    for i in range(12):
        a = i * pi / 6
        d = V((cos(a), 0, sin(a)))
        k.leaf("Body", C + V((0, -1.10, 0)) + d * .66, C + V((0, -1.02, 0)) + d * (1.30 if i % 2 else 1.55), .13, (0, -1, 0), ("gold_lit", "gold", "gold_dark") if i % 2 else ("sky", "sky_mid", "sky_dark"), .08, belly=.45)
