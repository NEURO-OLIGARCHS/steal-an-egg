"""Voidmaw, a drifting orb that is mostly appetite. Void Eclipse.

Black shell plates around a tooth-ringed mouth, one great slit eye, tendrils underneath and a broken ring of orbiting shards.
"""
from math import sin, cos, pi, tau, radians

from creatures._festive_kit import Kit, P, Vector, curve

PALETTE = {
    "shell": "2a1b4a", "shell_light": "45307a", "shell_dark": "170f2e", "shell_rim": "7350b8", "hide": "3a2363", "gum": "8c2c86", "gum_light": "c64fb4", "mouth": "2a0a34", "throat": "5c1466",
    "tooth": "f6ecff", "tooth_shade": "c4addf", "ink": "0d081c", "white": "ffffff", "iris": "ff4fd8", "iris_low": "ffb0f0", "iris_small": "c93fd0",
    "tongue": "e0489f", "tongue_light": "ff86c4", "tip": "b48bff", "glow_magenta": "ff52e0", "glow_core": "ffc2f7", "glow_violet": "a45cff",
}
PIVOTS = {"Wing_L": P(2.75, .2, 4.6), "Wing_R": P(-2.75, .2, 4.6)}


def build(b):
    k = Kit(b)
    c = Vector((0, 0, 5.2))

    # One lathe makes the globe, the lip and the gullet with a burning core at the far end.
    k.loft("Body", c, [(-3.0, .5, .5, "shell_dark"), (-2.55, 1.6, 1.55, "shell_dark"), (-1.7, 2.45, 2.4, "shell"), (-.6, 2.95, 2.9, "shell"), (.5, 3.05, 3.0, "shell"), (1.45, 2.85, 2.75, "hide"),
                          (2.15, 2.5, 2.2, "hide", 0, -.2), (2.5, 2.42, 1.92, "gum_light", 0, -.42), (2.42, 2.1, 1.62, "gum_light", 0, -.42), (1.5, 1.95, 1.5, "gum", 0, -.4), (.4, 1.6, 1.25, "mouth", 0, -.3),
                          (-.5, 1.05, .85, "throat", 0, -.2), (-.75, .72, .6, "glow_violet", 0, -.2), (-.8, .4, .34, "glow_magenta", 0, -.2)], (0, 1, 0), (0, 0, 1), 18)

    # Teeth follow the lip, uneven on purpose.
    for i in range(20):
        a = tau * (i + .5) / 20
        x, z = 2.2 * cos(a), 4.78 + 1.72 * sin(a)
        size = (1.05, .62, .82, .55)[i % 4] * (1.18 if abs(sin(a)) > .6 else .7)
        inward = Vector((-cos(a) * .75, .12, -sin(a))).normalized()
        base = Vector((x, 2.42, z))
        k.tube("Body", [base, base + inward * size * .55 + Vector((0, .16, 0)), base + inward * size], [.2 + size * .1, .15 + size * .07, .02], ["tooth_shade", "tooth"], 5)
    # Lolling tongue with a glowing barb.
    tongue = curve([(0, .6, 4.1, .5), (.1, 1.9, 3.75, .62), (.35, 2.95, 3.3, .58), (.75, 3.45, 2.5, .46), (1.05, 3.85, 1.95, .3), (1.2, 4.35, 2.05, .1)], 2)
    k.tube("Body", [p[:3] for p in tongue], [p[3] for p in tongue], ["tongue", "tongue", "tongue_light"], 8, flat=.55)
    k.crystal("Body", (1.14, 4.15, 1.98), (1.3, 4.85, 2.35), .3, ["glow_magenta"], 5)

    # A single huge eye under a heavy lid and two lesser ones.
    k.chunk("Body", (0, 1.35, 7.18), (1.2, 1.0, .95), "hide", .85, n=14, k=7)
    k.eyes("Body", (0, 2.18, 7.42), (0, 1, .3), 1.7, 1.34, iris="iris", glow="iris_low", depth=.13, pw=.16, ph=.72, iw=.66, ih=.9, lid="shell_light", lid_drop=.2, sides=(1,))
    k.eyes("Body", (1.72, 1.82, 6.98), (.6, 1, .42), .64, .64, white=None, iris="iris_small", glow="iris_low", depth=.1, pw=.24, ph=.6, iw=.86, ih=.86, n=9)
    for side in (1, -1):
        k.tube("Body", curve([(side * .3, 2.3, 8.16), (side * 1.1, 2.12, 8.08), (side * 2.15, 1.72, 8.0), (side * 2.7, 1.2, 8.35)], 2), [.16, .24, .26, .24, .2, .14, .03], ["shell_light", "shell_rim"], 6)

    # Overlapping shell plates sweep back from the brow; magenta light leaks between them.
    for row, (e, count, w, l) in enumerate(((64, 5, .95, 1.0), (36, 7, .92, .98), (6, 8, .9, .95), (-24, 7, .85, .85))):
        for i in range(count):
            a = radians(200 + 140 * (i + .5) / count) if row else radians(180 + 180 * (i + .5) / count)
            q = radians(e)
            n = Vector((cos(a) * cos(q), sin(a) * cos(q), sin(q)))
            p = c + Vector((n.x * 3.02, n.y * 2.95, n.z * 2.95))
            side = Vector((0, 0, 1)).cross(n).normalized()
            down = side.cross(n).normalized()
            if down.z > 0:
                down = -down
            k.plate("Body", p + n * .04, side * w * .82, down * l, n * .3, ("shell_light", "shell", "shell_dark"), "shell_rim", False, .2)
    for i in range(5):
        a = radians(212 + 116 * i / 4)
        k.tube("Body", [c + Vector((cos(a) * 3.0 * cos(radians(e)), sin(a) * 2.93 * cos(radians(e)), 2.95 * sin(radians(e)))) for e in (52, 34, 14, -4, -20)], [.03, .09, .1, .09, .03], ["glow_magenta"], 4)
    for x, f, z, tx, tf, tz, w in ((0, -.3, 8.0, 0, -1.0, 9.6, .8), (.85, -.2, 7.95, 1.35, -.9, 9.1, .62), (-.85, -.2, 7.95, -1.35, -.9, 9.1, .62), (0, -1.5, 7.6, 0, -2.6, 8.7, .62), (0, -2.4, 6.7, 0, -3.8, 7.4, .5)):
        k.crystal("Body", (x, f, z), (tx, tf, tz), w, ["shell_dark", "shell_light", "glow_violet"], 5)

    # Tendrils under the body, each with a lit tip.
    for i, (x, f, tx, tf, tz) in enumerate(((1.3, .9, 1.75, 1.35, .6), (-1.3, .9, -1.6, 1.6, .95), (.45, 1.0, .1, 1.7, .25), (1.45, -.8, 2.05, -1.5, .75), (-1.45, -.8, -1.95, -1.3, .35), (0, -1.4, -.25, -2.35, .55), (-.4, -.1, -.35, .1, 0.12))):
        sway = .45 if i % 2 else -.45
        path = curve([(x, f, 2.9, .4), (x * 1.15 + sway, f * 1.1, 2.05, .32), (tx - sway, tf, 1.25, .22), (tx, tf * 1.05, tz, .1)], 2)
        k.tube("Body", [p[:3] for p in path], [p[3] for p in path], ["hide", "shell", "shell_rim"], 6)
        k.gem("Body", (tx, tf * 1.05, tz + .08), .19)

    # Two reaching side tendrils move like fins.
    arm = curve([(2.65, .2, 4.6, .55), (3.55, .55, 4.15, .46), (4.25, .95, 4.75, .34), (4.3, 1.15, 5.65, .24), (3.8, 1.35, 6.1, .08)], 2)
    k.tube("Wing_L", [p[:3] for p in arm], [p[3] for p in arm], ["hide", "shell_light", "shell"], 7, True)
    for i in (1, 3, 5):
        p = Vector(arm[i][:3])
        k.crystal("Wing_L", p + Vector((.2, 0, -.12)), p + Vector((.62, -.12, -.42)), .3, ["shell_rim", "glow_violet"], 4, True)
    k.ball("Wing_L", (3.78, 1.36, 6.12), (.2, .2, .2), "glow_magenta", True, 7, 5)

    # Broken orbit: thin light arcs with shards riding on them. The mouth side stays clear.
    def orbit(deg):
        t = radians(deg)
        return Vector((4.7 * cos(t), -.1 + 4.5 * sin(t), 5.35 + 1.15 * cos(t) - .5 * sin(t)))
    for a, e in ((134, 172), (196, 240), (264, 310), (334, 402)):
        k.tube("Body", [orbit(a + (e - a) * i / 6) for i in range(7)], [.02, .06, .07, .07, .07, .06, .02], ["glow_violet"], 3)
    for deg, w, h in ((184, .66, .95), (252, .56, .75), (322, .7, .95), (410, .54, .7), (126, .5, .62)):
        p = orbit(deg)
        k.crystal("Body", p - Vector((.12, 0, h * .85)), p + Vector((.16, 0, h)), w, ["shell_dark", "shell_light", "glow_magenta"], 5)
