"""Cometjelly (asset key Cometpup), a hovering comet jellyfish: a sky bell with a trailing flame crest and star tentacles."""
from math import cos, pi, radians, sin

from mathutils import Vector

from creatures._middle_kit import Kit

PALETTE = {
    "bell_deep": "3a8fe8", "bell": "5fb8ff", "bell_light": "9adcff", "bell_pale": "d6f5ff", "ivory": "fffaf0", "ivory_shade": "dfe8f8",
    "violet": "7a86f0", "lilac": "b3b6ff", "gold": "f2b437", "gold_light": "ffe08a", "gold_dark": "c0802a",
    "ink": "1d2350", "white": "ffffff", "iris": "2f62d8", "iris_light": "7fe0ff", "spark": "ffffff", "cheek": "ffa3c4", "mouth": "43306e", "tongue": "ff9fb8",
    "glow_star": "ffe27a", "glow_tail": "a9f0ff", "glow_core": "fff6cf",
}
PIVOTS = {}


def build(b):
    k = Kit(b)
    B = "Body"

    # Bell: rounded dome with height bands and a scalloped, gold-piped hem.
    k.stack(B, [(4.35, 2.35, 2.2, 1.5), (4.5, 2.75, 2.6, 1.8, 0, 0, "bell_deep"), (5.2, 2.85, 2.7, 1.9, 0, 0, "bell_deep"), (6.2, 2.62, 2.5, 1.8, 0, 0, "bell"), (7.0, 2.1, 2.0, 1.5, 0, -.05, "bell"),
                (7.6, 1.4, 1.35, 1.0, 0, -.1, "bell_light"), (7.95, .65, .6, .45, 0, -.15, "bell_pale")], "bell", 3)
    for i in range(12):
        a = 2 * pi * (i + .5) / 12
        out = Vector((cos(a), sin(a), 0))
        with k.on((2.62 * out.x, 2.48 * out.y, 4.5), out):
            k.panel(B, [(-.68, .42), (-.72, -.12), (-.42, -.62), (0, -.78), (.42, -.62), (.72, -.12), (.68, .42)], .5, "bell_light" if i % 2 else "bell_pale", "ivory" if i % 2 else "bell_light", .1, f=.24)
        if i % 2:
            k.star(B, (2.92 * out.x, 2.78 * out.y, 4.42), out, .28, "glow_star", .12)
    k.stack(B, [(4.92, 2.8, 2.65, 1.85), (4.96, 2.96, 2.81, 1.95), (5.16, 2.96, 2.81, 1.95), (5.2, 2.8, 2.65, 1.85)], "gold", 3)
    k.stack(B, [(3.9, 1.6, 1.5, 1.0), (4.5, 2.1, 2.0, 1.4)], "violet", 2)

    # Face on the bell.
    k.eyes(B, (1.02, 2.56, 5.98), 1.22, 1.42, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=17, pitch=10, look=(-.06, .0), lid="bell", cover=.1,
           slope=-.1, iris=.82, pupil=.46, rim=.1)
    k.grin(B, (0, 2.72, 5.62), .72, .4, "mouth", "tongue", None, 5)
    k.dot(B, (1.7, 2.26, 5.36), (.62, 1, 0), (.56, .36), "cheek", .06, pair=True)
    k.limb(B, [(.62, 2.34, 6.98), (1.1, 2.2, 7.12), (1.55, 1.9, 7.0)], [.09, .13, .07], ["ivory"], 1, True, tip=0)

    # Star diadem at the front of the crown.
    k.star(B, (0, 2.02, 7.32), (0, 1, .55), .72, "gold_light", .24, rim="gold")
    k.dot(B, (0, 2.18, 7.4), (0, 1, .55), .3, "glow_core", .12)

    # Comet crest: layered flames stream up and back from the bell.
    flames = ((0, .35, 7.7, 0, -2.6, 10.6, .72, "ivory"), (.75, .1, 7.45, 1.15, -2.9, 9.7, .66, "bell_pale"), (-.75, .1, 7.45, -1.0, -3.1, 9.9, .66, "bell_pale"),
              (1.35, -.35, 6.9, 1.95, -3.4, 8.55, .62, "bell_light"), (-1.35, -.35, 6.9, -1.9, -3.5, 8.7, .62, "bell_light"),
              (0, -.6, 7.6, .15, -3.9, 9.3, .7, "glow_tail"), (.85, -1.2, 6.9, 1.0, -4.1, 7.75, .56, "ivory"), (-.85, -1.2, 6.9, -.95, -4.2, 7.9, .56, "ivory"), (0, -1.6, 6.5, 0, -4.3, 6.75, .5, "bell_light"))
    tone = {"ivory": ("ivory", "bell_pale", "ivory_shade"), "bell_pale": ("bell_pale", "bell_light", "bell"), "bell_light": ("bell_light", "bell", "bell_deep"), "glow_tail": ("glow_tail",) * 3}
    for x0, f0, z0, x1, f1, z1, w, t in flames:
        p, q = Vector((x0, f0, z0)), Vector((x1, f1, z1))
        mid = p.lerp(q, .5) + Vector((0, .15, .55))
        k.limb(B, [p, p.lerp(mid, .6), mid, mid.lerp(q, .55) + Vector((0, 0, .12)), q], [(w * .8, .3), (w, .36), (w * .85, .3), (w * .5, .2), (.03, .03)], list(tone[t][:2]), 1, tip=0)
    for x, f, z, r in ((0, -2.6, 10.55, .5), (1.95, -3.4, 8.55, .4), (-1.9, -3.5, 8.7, .4), (0, -4.3, 6.75, .4)):
        k.star(B, (x, f, z), (.35 if x >= 0 else -.35, 1, .25), r, "gold_light", .22, rim="gold")

    # Frilled mouth arms under the bell.
    for s, f, l, t in ((.55, .55, 1.0, 0), (-.55, .55, 1.12, 1), (.6, -.6, 1.2, 1), (-.6, -.6, .95, 0)):
        for i in range(4):
            z = 3.95 - i * .62 * l
            sway = .22 * sin(i * 1.7 + t)
            w = .62 - .1 * i
            k.block(B, (s * (1 + .12 * i) + sway, f * (1 + .1 * i), z), (w * 1.7, w * 1.2, .74), "cheek" if (i + t) % 2 else "lilac", .24, 1, (0, 14 * sin(i * 2 + t), 0), bot=.7)
    k.ball(B, (0, 0, 3.55), (.75, .75, .7), "glow_core", n=9, k=5)

    # Six ribbon tentacles curl out and end in gold stars.
    for i in range(6):
        a = radians(30 + 60 * i)
        out, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        low, turn = (.35, .85, .5, .9, .45, .75)[i], 1 if i % 2 else -1
        path = []
        for j in range(8):
            t = j / 7
            sway = .42 * turn * sin(t * 2.1 * pi) * (.35 + t)
            reach = 1.85 + .35 * sin(t * pi * 1.1) + 1.25 * t ** 3
            path.append(out * reach + side * sway + Vector((0, 0, 4.3 + (low + .1 - 4.3) * (t ** .92) + .55 * max(0, t - .72))))
        k.limb(B, path, [.29, .28, .26, .23, .2, .17, .13, .1], ["bell_deep", "bell", "bell", "bell_light", "bell_light", "bell_pale", "ivory"], 1, tip=0)
        for j, r in ((2, .36), (4, .3)):
            k.collar(B, path[j], path[j + 1] - path[j - 1], r, .13, "gold", 7)
        face = (out.x * .55, (max(.6, abs(out.y))) * (1 if out.y > 0 else -1), .25)
        tip = path[-1] + out * .16
        k.star(B, tip, face, .56, "gold_light", .24, rim="gold")
        k.dot(B, tip + Vector(face).normalized() * .16, face, .24, "glow_star", .1)
    k.report()
