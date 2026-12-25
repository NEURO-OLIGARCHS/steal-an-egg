"""Dewdrop, the Primal Jungle dew snail: a translucent-looking spiral shell, a leaf cape and big eyes on stalks."""
from math import cos, exp, log, pi, sin

from mathutils import Vector

from creatures._middle_kit import Kit

PALETTE = {
    "skin": "ffbd3e", "skin_light": "ffd873", "skin_shade": "f5963a", "sole": "e8743a", "belly": "ffeeb8",
    "coral": "ff6a5e", "mouth": "8c3142", "tongue": "ff9c9c", "ink": "2b2236", "white": "ffffff", "iris": "2e9c6a", "iris_light": "a5e85c",
    "dew_deep": "1f9dc0", "dew": "3fc8dc", "dew_mid": "74e6e0", "dew_pale": "bdfbe6", "dew_rim": "ecfff8", "spark": "ffffff",
    "leaf": "7fc93c", "leaf_light": "b4e64f", "leaf_dark": "4a9a38", "vein": "dcf58a", "glow_dew": "a8fff0",
}
PIVOTS = {}


def build(b):
    k = Kit(b)
    B = "Body"

    # Foot with a rippled skirt, then one flowing body up to the head.
    k.stack(B, [(0, 1.5, 3.05, .9, 0, -.35), (.16, 1.72, 3.3, 1.0, 0, -.35), (.5, 1.6, 3.15, 1.0, 0, -.35), (.72, 1.2, 2.8, .8, 0, -.3)], "sole")
    for i in range(4):
        f = 1.75 - i * 1.34
        w = (1.52, 1.7, 1.68, 1.4)[i]
        k.block(B, (w, f, .33), (.8, 1.26, .58), "skin_shade" if i % 2 else "skin", .25, 1, (0, 0, (16, 3, -5, -18)[i]), pair=True)
    k.block(B, (0, 2.72, .35), (2.2, .8, .58), "skin", .25, 1)
    k.limb(B, [(0, -4.35, .75), (0, -3.3, .8), (0, -1.6, 1.0), (0, .6, 1.25), (0, 1.75, 2.0), (0, 2.05, 3.1), (0, 2.15, 4.0)],
           [(.16, .16), (.72, .5), (1.2, .75), (1.32, .95), (1.2, 1.0), (1.05, .92), (1.0, .9)], ["skin_shade", "skin", "skin"], seg=2)
    for i, (z, w) in enumerate(((1.5, 1.25), (2.1, 1.2), (2.7, 1.1), (3.25, 1.0))):
        k.block(B, (0, 2.74 + .09 * (i - 1.5), z), (w * 1.35, .5, .56), "belly" if i % 2 else "skin_light", .2, 1)

    for x, f, z, s in ((1.17, 1.35, 1.75, .5), (1.24, .35, 1.3, .62), (1.12, -.9, 1.2, .5), (.92, -2.0, 1.05, .4)):
        k.dot(B, (x, f, z), (1, 0, .25), (s, s * .8), "skin_shade", .06, pair=True)

    # Round face with a wide smile and coral cheeks.
    k.block(B, (0, 2.45, 4.45), (3.25, 2.45, 2.3), "skin", .75, 2, top=.92, bands=((.3, "skin_light"),))
    k.block(B, (0, 3.38, 4.1), (2.35, .95, 1.25), "skin_light", .42, 2)
    k.grin(B, (0, 3.86, 4.28), 1.15, .56, "mouth", "tongue")
    k.block(B, (1.12, 3.56, 4.36), (.6, .3, .42), "coral", .14, 1, (0, 0, 14), pair=True)
    for x in (-.2, .2):
        k.block(B, (x, 3.86, 4.62), (.11, .08, .14), "skin_shade", .03, 1)

    for x, f, z, s in ((1.5, 2.2, 5.0, .52), (1.6, 1.75, 4.45, .36), (.95, 1.36, 5.0, .5), (.35, 1.3, 4.5, .4)):
        k.dot(B, (x, f, z), (0, -1, 0) if x < 1 else (1, 0, 0), s, "skin_shade", .1, pair=True)

    # Eyes on thick stalks, one a little higher for a curious look.
    for s, h in ((1, 0), (-1, .28)):
        root, top = Vector((.72 * s, 2.45, 5.3)), Vector((1.12 * s, 2.6, 7.05 + h))
        k.limb(B, [root, root.lerp(top, .5) + Vector((.05 * s, -.12, 0)), top], [.46, .38, .42], ["skin", "skin_light"], seg=2)
        k.ring(B, root + Vector((.03 * s, 0, .22)), top - root, .47, .11, "skin_shade", 10, 4)
        k.block(B, top + Vector((.03 * s, 0, .5)), (1.72, 1.45, 1.72), "skin", .6, 2, (0, 6 * s, 8 * s))
        with k.at((0, 0, h)):
            k.eyes(B, (1.2, 3.3, 7.56), 1.12, 1.26, ("ink", "white", "iris", "iris_light", "ink", "spark"), yaw=9, roll=5,
                   lid="skin_shade", cover=.13, slope=-.12, look=(-.06, .02), sides=(s,), iris=.8, pupil=.46)

    # Dew shell: a planispiral whorl shaded from deep water to pale light by height.
    c, grow, wide = Vector((0, -1.55, 4.3)), log(2.15) / (2 * pi), 1.56
    n, steps, start, end = 12, 28, -2.9 * pi, .16 * pi
    vs, fs, cs, crest = [], [], [], []
    for j in range(steps + 1):
        a = start + (end - start) * j / steps
        r = 2.16 * exp(grow * a)
        out = Vector((0, cos(a), sin(a)))
        t = r * .52
        if j == steps:
            t *= .9
        crest.append((c + out * (r + t * 1.0), a, t))
        for i in range(n):
            q = 2 * pi * (i + .5) / n
            vs.append(c + out * (r + t * cos(q)) + Vector((wide * t * sin(q), 0, 0)))
            if j:
                u, v = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                fs.append((u, v, v + n, u + n))
    fs += [tuple(range(n)), tuple(range(len(vs) - n, len(vs)))]
    for f in fs:
        z = sum(vs[i].z for i in f) / len(f)
        x = abs(sum(vs[i].x for i in f) / len(f))
        cs.append("dew_deep" if z < 2.35 else "dew" if z < 3.75 else "dew_mid" if z < 5.45 or x > 1.35 else "dew_pale")
    k.mesh(B, vs, fs, cs, jitter=0)
    def shell(turn, q, side):
        a, w = turn * pi, q * pi / 2
        r = 2.16 * exp(grow * a)
        out = Vector((0, cos(a), sin(a)))
        t = r * .52
        return (c + out * (r + t * cos(w)) + Vector((side * wide * t * sin(w), 0, 0)),
                out * cos(w) * wide + Vector((side * sin(w), 0, 0)))

    # Pale spiral line, trapped bubbles and window highlights sell the wet, see-through look.
    for side in (1, -1):
        path, size = [], []
        for j in range(22):
            a = -2.8 * pi + (2.86 * pi) * j / 21
            r = 2.16 * exp(grow * a)
            t = r * .52
            path.append(c + Vector((0, cos(a), sin(a))) * (r - t * .62) + Vector((side * wide * t * .83, 0, 0)))
            size.append(.05 + .05 * r)
        k.limb(B, path, size, ["dew_rim"], 0, tip=0)
        k.block(B, c + Vector((side * .52, .02, 0)), (.5, .62, .62), "glow_dew", .22, 1)
        # Outer whorl positions: turn along the spiral, angle around the tube, size.
        for turn, q, s in ((-1.36, .8, .62), (-1.62, .95, .34)):
            point, normal = shell(turn, q, side)
            with k.on(point, normal):
                k.panel(B, oval_drop(s), .14, "spark", bevel=.03, f=.05, jitter=0)
        for turn, q, s in ((-1.05, 1.0, .4), (-.86, .75, .28), (-1.0, .5, .24), (-.62, .9, .34), (-.35, .8, .24)):
            point, normal = shell(turn, q, side)
            k.dot(B, point, normal, s, "dew_rim", s * .3)
    k.limb(B, [crest[i][0] + Vector((0, 0, .02)) for i in range(15, 29, 2)], [.1, .14, .16, .17, .17, .16, .1], ["dew_rim"], tip=.4)

    # Leaf cape fastened behind the head: broad ribbed leaves with a dew bead on each tip.
    leaves = (((.3, 1.15, 4.5), (.95, -.55, 7.0), .72, (.35, .3, 1), "leaf"),
              ((.8, 1.2, 4.0), (2.35, -.05, 5.55), .74, (.8, .1, .7), "leaf_light"),
              ((.95, 1.25, 3.25), (2.7, -.35, 3.75), .74, (.95, .2, .3), "leaf"),
              ((.95, 1.3, 2.5), (2.2, -.1, 1.95), .6, (.95, .2, .1), "leaf_light"))
    for i, (base, tip, w, normal, tone) in enumerate(leaves):
        base, tip = Vector(base), Vector(tip)
        k.leaf(B, base, tip, w, normal, (tone, "leaf_dark" if tone == "leaf" else "leaf", "leaf_dark"), .2, True, .5)
        nn = Vector(normal).normalized()
        k.limb(B, [base + nn * .2, base.lerp(tip, .5) + nn * .33, tip + nn * .06], [.07, .065, .03], ["vein"], 0, True, tip=0)
        d = (tip - base).normalized()
        if i % 2:
            k.tube(B, [tip + d * .3 - Vector((0, 0, .32)), tip - Vector((0, 0, .1)), tip + Vector((0, 0, .22))], [.13, .27, .04], ["glow_dew"], 7, True)
    k.limb(B, [(-1.35, 1.9, 3.35), (-.95, 2.75, 3.12), (0, 3.02, 3.02), (.95, 2.75, 3.12), (1.35, 1.9, 3.35)], [.2, .22, .24, .22, .2], ["leaf_dark", "leaf"])
    k.flower(B, (0, 3.22, 3.0), (0, 1, .1), .8, "coral", "skin", 5, shade="tongue")
    # Dew drop resting on the crown of the shell.
    top, _ = shell(-1.5, 0, 1)
    k.tube(B, [top + Vector((0, 0, z)) for z in (-.15, .15, .6, 1.2)], [.4, .52, .38, .03], ["dew_rim", "dew_pale", "dew_rim"], 8)
    k.report()


def oval_drop(s):
    return [(-.5 * s, -.32 * s), (.3 * s, -.36 * s), (.5 * s, .1 * s), (.34 * s, .36 * s), (-.3 * s, .34 * s)]
