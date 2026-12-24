"""Jade Colossus, guardian of the Gilded Vault. Keeps the original sculpt's identity: chubby jade elephant calf, big
round eyes, pink ears, gold crest with an emerald, ruby saddle and an upturned trunk. Coordinates: lateral, forward, up."""
from math import sin, cos, pi, radians
from mathutils import Vector
from generators.forms import Forms, on_ball

NAME = "Jadecolossus"
FAMILY = "elephant"
PALETTE = dict(jade="24a56c", light="4ccf90", dark="167a51", deep="0d4835", gold="ffbe2e", shine="ffe07a", bronze="b8731c",
               ruby="cf2450", wine="8a1a3f", pink="ff7ba3", rose="d94a7c", cream="fff1cf", ink="101f1c", white="ffffff",
               glow_emerald="2bff8e", glow_gold="ffd24a")

BODY = ((0, 1.2, 6.55), (4.2, 4.0, 3.75))
RUMP = ((0, -2.0, 6.65), (4.35, 4.1, 3.95))
SKULL = ((0, 5.0, 9.15), (3.25, 2.75, 3.05))
EYE = (1.72, 7.0, 9.35)
TRUNK = [(0, 7.15, 8.3), (0, 8.25, 6.75), (0, 8.75, 5.15), (0, 9.35, 3.75), (0, 10.55, 3.3), (0, 11.55, 4.25)]
TAIL = [(0, -5.75, 7.3), (0, -6.75, 6.4), (0, -7.2, 5.1), (0, -7.55, 3.9)]
EAR_U = Vector((cos(radians(24)), -sin(radians(24)), 0))
EAR_N = Vector((sin(radians(24)), cos(radians(24)), 0))
EAR_0 = Vector((2.55, 4.7, 9.55))

PIVOTS = dict(Root=(0, 0, 0), Hips=(0, -2.4, 6.3), Chest=(0, .8, 6.6), Head=(0, 3.4, 8.3), Jaw=(0, 5.6, 6.95), Hoard=(0, -1.9, 10.3),
              Ear1_L=tuple(EAR_0), Ear2_L=tuple(EAR_0 + EAR_U * 2.3), Lid_L=EYE, Drape_L=(3.75, -1.9, 8.9),
              Shoulder_L=(2.65, 2.75, 6.1), Elbow_L=(2.65, 3.3, 3.75), Palm_L=(2.65, 2.85, 1.35),
              Thigh_L=(2.6, -3.4, 6.1), Shin_L=(2.6, -2.8, 3.75), Foot_L=(2.6, -3.3, 1.35))
for stem, path in (("Trunk", TRUNK), ("Tail", TAIL)):
    for i, q in enumerate(path[:-1]):
        PIVOTS[stem + str(i + 1)] = q
MOTION = dict(design_speed_walk=5.2, design_speed_run=26, stride_walk=2.9, stride_run=4.4, scale=1.408)
FX = [dict(name=n, bone=b, pos=p, dir=d) for n, b, p, d in [
    ("Crown", "Head", (0, 6.5, 13.2), (0, 0, 1)), ("Mouth", "Trunk5", TRUNK[-1], (0, .6, .8)),
    ("FootL", "Palm_L", (2.65, 3, .1), (0, 0, 1)), ("FootR", "Palm_R", (-2.65, 3, .1), (0, 0, 1)),
    ("Back", "Hoard", (0, -1.9, 11.6), (0, 0, 1)), ("Gem", "Head", (0, 7.6, 12.6), (0, 1, 0)),
    ("TailTip", "Tail3", TAIL[-1], (0, 0, -1)), ("Impact", "Root", (0, 5.4, .2), (0, 0, 1))]]
CLEARANCE = [("Foot_L", "Foot_R"), ("Palm_L", "Palm_R")]
STYLE = dict(
    ambient=[
        dict(name="HoardGlint", anchor="Back", color="ffe07a", size=.75, speed=[1, 3.2], spread=70, accel=[0, -.6, 0], life=[.7, 1.5], rates=[4, 14, 16]),
        dict(name="CrestMotes", anchor="Gem", color="4dffa3", size=.6, speed=[.8, 2.4], spread=60, rates=[3, 16, 12]),
        dict(name="TailGlint", anchor="TailTip", color="5cffb0", size=.5, speed=[.5, 1.6], spread=50, rates=[1.5, 5, 10]),
    ],
    dust=dict(color="e6cf97"),
    roar=dict(anchor="Mouth", color="ffe07a", ring="2bff8e", size=1.7),
    impact=dict(anchor="Impact", color="ffd24a", ring="ffc93c", size=1.6),
    light=dict(anchor="Gem", color="38ff9a", range=16, levels=[.8, 3, 2.2]),
)


def build(b):
    f = Forms(b)
    ball, tube, plate, ring, jewel, vein = f.ball, f.tube, f.plate, f.ring, f.jewel, f.vein

    # ---- body: polished jade with a dark belly, carved cloud scales and gold-filled cracks
    ball("Hips", *RUMP, "jade", n=16, k=10, low=("dark", .34))
    ball("Chest", *BODY, "jade", n=16, k=10, low=("dark", .34))

    def scale(bone, body, az, el, w, h, lift=.05, edge="gold", slots=("jade", "light", "dark"), pair=True):
        p, n = on_ball(body, az, el, lift)
        side = Vector((0, 0, 1)).cross(n).normalized()
        down = -(n.cross(side))
        plate(bone, p, side * w, down * h + n * .1, n * .34, slots, edge, pair)

    for row, (el, count, w) in enumerate([(26, 3, .92), (6, 4, .92)]):
        for i in range(count):
            scale("Hips", RUMP, -118 + i * 24 + row * -9, el, w, 1.05, .04 + .05 * (1 - row))
    for i in range(2):
        scale("Hips", RUMP, -90, 38 - i * 23, 1.05, 1.15, .1 - .05 * i, pair=False)
    for row, el in enumerate((33, 12)):
        for i in range(3):
            scale("Chest", BODY, 12 + i * 25 + row * 11, el, .86, 1.0, .08 - .05 * row)
    # chest medallion on a coin necklace
    for i in range(6):
        a = 90 - (i + .5) * 15
        p, n = on_ball(BODY, a, -12 + 3.2 * i, .1)
        jewel("Chest", p, n, .36, "shine", "gold", True, n=8)
    p, n = on_ball(BODY, 90, -17, .12)
    jewel("Chest", p, n, .85, "glow_emerald", "gold", n=8)
    for pts in ([(4, -4, 5.6), (4.3, -3.2, 6.0), (4.3, -2.7, 5.4), (4.4, -1.8, 5.7), (4.4, -1.2, 5.2)],
                [(4.3, -2.7, 5.4), (4.1, -2.9, 4.7), (4, -2.5, 4.3)],
                [(1.0, -6, 5.2), (1.7, -5.8, 5.7), (2.2, -5.7, 5.2), (2.9, -5.2, 5.5)]):
        vein("Hips", RUMP, pts, .075, "shine", True)
    for pts in ([(4.0, .6, 5.6), (4.1, 1.3, 5.9), (4.1, 1.8, 5.3), (4, 2.4, 5.5)], [(4.1, 1.3, 5.9), (4.1, 1.1, 6.6), (4.1, 1.5, 7.0)]):
        vein("Chest", BODY, pts, .075, "shine", True)
    # spine studs lead from the saddle to the tail
    for i in range(3):
        p, n = on_ball(RUMP, -90, 57 - i * 15, 0)
        jewel("Hips", p, n, .3 - .03 * i, "glow_emerald", "gold", n=6)

    # ---- ruby saddle: fitted cloth, gold hem, hanging drapes with tassels
    def cloth(a0, a1, n, y0, y1, drop=False):
        rows = []
        for i in range(n + 1):
            a = radians(a0 + (a1 - a0) * i / n)
            row = []
            for y in (y0, y0 + .28, (y0 + y1) / 2 - .9, (y0 + y1) / 2 + .9, y1 - .28, y1):
                bulge = (1 - ((y + 1.6) / 9.2) ** 2) ** .5
                row.append((sin(a) * 4.52 * bulge, y, 6.65 + cos(a) * 4.12 * bulge))
            rows.append(row)
        return rows
    f.sheet("Hips", cloth(-58, 58, 10, -4.35, .75), .2, lambda i, j, front: "gold" if j in (-1, 0, 4) else "ruby" if j == 2 else "wine")
    flap = cloth(56, 58, 1, -4.0, .4)[1]
    rows = []
    for k, z in enumerate((0, -.55, -1.6, -2.55, -2.85)):
        rows.append([(x + .12 + .3 * k - .05 * k * k, y * (1 - .018 * k) - .02 * k, zz + z * (1 + (.12 if j in (2, 3) else 0)))
                     for j, (x, y, zz) in enumerate(flap)])
    f.sheet("Drape_L", rows, .16, lambda i, j, front: "gold" if j in (-1, 0, 4) or i == 3 else "ruby" if j == 2 else "wine", True)
    mid = Vector(rows[1][2]).lerp(Vector(rows[2][3]), .5)
    jewel("Drape_L", mid + Vector((.12, 0, -.35)), (1, 0, .1), .62, "glow_emerald", "gold", True, n=4, tall=1.4)
    for j in range(5):
        q = Vector(rows[4][0]).lerp(Vector(rows[4][5]), (j + .5) / 5) + Vector((0, 0, -.1 if j != 2 else -.42))
        ball("Drape_L", q, (.17, .17, .17), "shine", True, 5, 3)
        tube("Drape_L", [q, q - Vector((0, 0, .32)), q - Vector((0, 0, .85))], [.09, .2, .24], ["gold", "bronze"], 5, True)

    # ---- treasure dish on the saddle
    top = (0, -1.8, 10.62)
    ring("Hoard", (0, -1.8, 10.55), (0, 0, 1), 2.32, .3, "gold", n=16, m=4, squash=.92)
    ring("Hoard", (0, -1.8, 10.86), (0, 0, 1), 2.42, .13, "shine", n=16, m=4, squash=.92)
    ball("Hoard", (0, -1.8, 10.5), (2.25, 2.05, .75), "wine", n=12, k=4)
    for i in range(8):
        a = 2 * pi * (i + .5) / 8
        jewel("Hoard", Vector(top) + Vector((cos(a) * 2.55, sin(a) * 2.34, -.05)), (cos(a), sin(a), .1), .23, "ruby" if i % 2 else "glow_emerald", "shine", n=6)
    coins = []
    for layer, (count, r, z) in enumerate([(8, 1.45, 11.05), (5, .85, 11.35), (3, .4, 11.7)]):
        for i in range(count):
            a = 2 * pi * (i + layer * .37) / count
            coins.append((cos(a) * r, -1.8 + sin(a) * r * .9, z, a, .3 + .14 * ((i * 7 + layer * 3) % 4)))
    for i, (x, y, z, a, lean) in enumerate(coins):
        n = Vector((cos(a) * lean, sin(a) * lean, 1)).normalized()
        c = Vector((x, y, z))
        tube("Hoard", [c - n * .1, c + n * .1], [.58, .58], ["gold" if i % 3 else "shine"], 8)
        if i > 7:
            tube("Hoard", [c + n * .09, c + n * .15], [.36, .33], ["shine" if i % 3 else "bronze"], 6)
    from generators.blocks import P
    for i, (x, y, z, h, slot) in enumerate([(.25, -1.6, 12.1, 1.15, "glow_emerald"), (-1.15, -1.0, 11.6, .8, "ruby"),
                                            (1.2, -2.5, 11.55, .8, "glow_emerald"), (-.6, -2.9, 11.5, .7, "ruby")]):
        b.gem("Hoard", P(x, y, z), (h * .95, h * .95, h * 1.25), rot=(12 * (i - 1), 17 * (1.5 - i), 40 * i), slot=slot)

    # ---- legs: stout columns, carved greaves, jewelled anklets
    for stems, body, kf in ((("Shoulder_L", "Elbow_L", "Palm_L"), "Chest", .55), (("Thigh_L", "Shin_L", "Foot_L"), "Hips", .5)):
        top_b, shin, foot = stems
        (x, y, z), knee, ankle = (Vector(PIVOTS[s]) for s in stems)
        ball(top_b, (x + .12, y + .1, 5.35), (1.72, 1.85, 2.45), "jade", True, 12, 8)
        ball(shin, knee, (1.42, 1.44, 1.35), "jade", True, 10, 6)
        tube(shin, [knee + Vector((0, 0, -.1)), knee.lerp(ankle, .5), ankle + Vector((0, 0, -.1))], [1.42, 1.34, 1.38], ["jade", "dark"], 12, True)
        tube(foot, [(x, ankle.y + .12, 0), (x, ankle.y + .12, .3), (x, ankle.y + .05, .95), (x, ankle.y, 1.45)], [1.5, 1.66, 1.5, 1.36], ["deep", "jade", "jade"], 14, True)
        ring(foot, (x, ankle.y + .03, 1.2), (0, 0, 1), 1.5, .2, "gold", 12, 4, True)
        ring(shin, (x, knee.y - .2, 2.62), (0, .1, 1), 1.42, .13, "gold", 12, 3, True)
        for i in (-1, 0, 1):
            ball(foot, (x + i * .8, ankle.y + 1.66 - .36 * abs(i), .42), (.44, .42, .44), "cream", True, 6, 4)
        jewel(foot, (x, ankle.y + 1.6, 1.22), (0, 1, .1), .34, "glow_emerald", "gold", True, n=6)
        plate(shin, knee + Vector((0, 1.32, -.25)), (.95, 0, 0), (0, -.08, -1.0), (0, .38, 0), pair=True)
        plate(shin, knee + Vector((1.33, 0, -.35)), (0, -.86, 0), (0, 0, -.92), (.34, 0, 0), pair=True)
        plate(shin, knee + Vector((0, -1.35, -.35)), (-.8, 0, 0), (0, .06, -.9), (0, -.3, 0), ("dark", "jade", "deep"), pair=True)
        for j in range(0 if body == "Chest" else 1, 3):
            plate(top_b, (x + (1.62 if body == "Chest" else 1.5) - .1 * abs(j - 1), y + .05, (6.75 if body == "Chest" else 6.35) - j * .92), (0, -1.12 + .1 * j, 0), (.1 - .1 * j, 0, -.98), (.42, 0, .1), pair=True)
        plate(top_b, (x + .15, y + 1.85, 4.95), (1.08, 0, 0), (0, -.25, -1.05), (0, .4, .05), pair=True)

    # ---- head: domed calf skull, heavy cheeks, jaw
    ball("Head", *SKULL, "light", n=16, k=10)
    ball("Head", (0, 5.0, 11.0), (2.3, 2.0, 1.55), "light", n=14, k=7)
    ball("Head", (1.75, 6.05, 7.75), (1.45, 1.35, 1.25), "light", True, 10, 7)
    ball("Jaw", (0, 6.3, 6.75), (1.5, 1.65, .85), "jade", n=12, k=6)
    ball("Jaw", (0, 6.7, 7.05), (1.1, 1.3, .62), "wine", n=10, k=5)
    ball("Jaw", (0, 6.95, 7.28), (.62, .95, .5), "pink", n=8, k=5)
    ball("Head", (2.72, 6.85, 7.95), (.42, .3, .26), "pink", True, 8, 5)
    # eyes: ink orb, gold iris, pupil, two catchlights and a jade lid
    look = Vector((.3, 1, .04))
    f.cap("Head", EYE, 1.2, look, 74, "deep", True, 12, 2)
    ball("Head", Vector(EYE) + look.normalized() * .22, (1.02, 1.02, 1.02), "ink", True, 10, 8)
    e = Vector(EYE) + look.normalized() * .22
    f.cap("Head", e, 1.09, look + Vector((-.03, 0, -.2)), 41, "glow_gold", True, 14, 2)
    f.cap("Head", e, 1.115, look + Vector((-.05, 0, -.06)), 27, "ink", True, 12, 2)
    f.cap("Head", e, 1.14, look + Vector((-.24, 0, .3)), 13, "white", True, 8, 2)
    f.cap("Head", e, 1.14, look + Vector((.16, 0, -.3)), 6.5, "white", True, 6, 1)
    f.cap("Lid_L", e, 1.19, (-.3, .36, .95), 55, "jade", True, 12, 4, .06)
    # stern gold brow over each eye
    tube("Head", [(.5, 7.95, 10.15), (1.15, 8.0, 10.42), (2.0, 7.72, 10.72), (2.75, 6.95, 10.75), (3.05, 6.3, 10.5)], [.1, .23, .25, .2, .05], ["gold", "shine", "gold"], 6, True)

    # ---- headdress: crown band, layered forehead plates, emerald crest, temple pendants
    ring("Head", (0, 4.85, 11.0), (0, -.16, 1), 2.42, .2, "gold", 20, 4, squash=.88)
    ring("Head", (0, 4.9, 11.28), (0, -.16, 1), 2.32, .11, "shine", 20, 3, squash=.88)
    for i in range(5):
        a = radians(90 - (i + 1) * 27)
        c = Vector((cos(a) * 2.42, 4.85 + sin(a) * 2.13, 11.22 - .05 * i))
        n = Vector((cos(a), sin(a), 0))
        b.spike("Head", P(*c), P(*(c + n * .12 + Vector((0, 0, 1.05 - .12 * i)))), .52, sides=4, slot="gold", mirror=True)
        ball("Head", c + n * .12 + Vector((0, 0, 1.12 - .12 * i)), (.15, .15, .15), "shine", True, 5, 3)
        jewel("Head", c + n * .16 - Vector((0, 0, .2)), n, .21, "ruby" if i % 2 else "glow_emerald", "shine", True, n=6)
    for j in range(3):
        plate("Head", (0, 7.28 + .33 * j - .02 * j * j, 10.75 - .82 * j), (1.02 - .17 * j, 0, 0), (0, .24, -.92), (0, .42, .12), ("gold", "shine", "bronze"), "shine", False)
    crest = [(0, 7.0, 11.0), (0, 7.12, 11.6), (0, 7.1, 12.55), (0, 6.85, 14.2)]
    tube("Head", crest, [.5, .95, 1.12, .02], ["bronze", "gold", "shine"], 4, flat=.55)
    for x in (-1, 1):
        tube("Head", [(.62 * x, 6.95, 11.35), (1.25 * x, 6.85, 12.0), (1.55 * x, 6.7, 12.95)], [.3, .27, .02], ["gold", "shine"], 5)
    jewel("Head", (0, 7.66, 12.35), (0, 1, .12), .66, "glow_emerald", "shine", n=4, tall=1.45)
    for z in (0, 1, 2):
        ball("Head", (3.18 - .06 * z, 6.2, 9.9 - .42 * z), (.17, .17, .19), "shine" if z % 2 else "gold", True, 5, 3)
    tube("Head", [(3.05, 6.25, 8.75), (3.08, 6.25, 8.4), (3.08, 6.25, 7.95)], [.05, .3, .02], ["gold", "glow_emerald"], 4, True)
    # tusks with gold collars
    tube("Head", [(1.2, 7.05, 7.35), (1.42, 7.9, 6.55), (1.62, 8.8, 6.2), (1.68, 9.7, 6.45), (1.55, 10.35, 7.15)], [.52, .46, .36, .23, .02], ["cream"], 8, True)
    ring("Head", (1.36, 7.6, 6.82), (.2, .8, -.65), .5, .14, "gold", 10, 4, True)
    ring("Head", (1.53, 8.32, 6.36), (.2, .95, -.35), .42, .09, "shine", 10, 3, True)

    # ---- ears: cupped two-section fans, rose skin, jade back, gold rim and rings
    prof = [(0, 1.15), (.75, 2.1), (1.55, 2.75), (2.35, 3.05), (3.15, 2.95), (3.95, 2.45), (4.6, 1.6), (5.0, .55)]

    def ear(u, h, v):
        z = v * h + (.35 if v > 0 else -.3 * abs(v)) * (u / 5) - .22 * u * .5
        cup = -.42 * (1 - v * v) * (1 - 2.7183 ** (-u * .9)) + .5 * (abs(v) ** 3) * (u / 5) + .06 * u
        return EAR_0 + EAR_U * u + Vector((0, 0, z)) + EAR_N * cup
    vs = (-1, -.8, -.42, 0, .42, .8, 1)
    for bone, a0, a1 in (("Ear1_L", 0, 4), ("Ear2_L", 3, 8)):
        part = prof[a0:a1]
        grid = [[ear(u, h, v) for v in vs] for u, h in part]
        last = len(part) - 2
        f.sheet(bone, grid, lambda i, j: .3 if 0 < j < 6 else .16, lambda i, j, front, bone=bone, last=last:
                ("light" if i < 0 else ("jade" if front else ("light" if j in (0, 5) or (bone == "Ear2_L" and i == last)
                                                                      else "pink" if j in (1, 4) else "rose"))), True)
    rim = [ear(u, h, 1) for u, h in prof[3:]] + [ear(5.12, .4, 0)] + [ear(u, h, -1) for u, h in reversed(prof[3:])]
    tube("Ear2_L", rim, [.13] * len(rim), ["gold", "gold", "shine"], 5, True)
    for v in (-.55, 0, .55):
        for bone, us in (("Ear1_L", (.6, 1.3, 2.2)), ("Ear2_L", (2.4, 3.3, 4.2))):
            pts = [ear(u, 2.4 + .25 * u if u < 2.4 else 3.05 - .3 * (u - 2.35), v * (.65 + .1 * u)) + EAR_N * .2 for u in us]
            tube(bone, pts, [.1, .085, .05] if bone == "Ear2_L" else [.05, .1, .1], ["pink" if v == 0 else "pink"], 4, True)
    tube("Ear2_L", [ear(2.4, 3.05, v) + EAR_N * .17 for v in (-.86, -.55, -.2, .2, .55, .86)], [.03, .1, .13, .13, .1, .03], ["gold", "shine", "gold"], 4, True)
    hook = ear(3.95, 2.45, -1)
    ring("Ear2_L", hook + Vector((0, 0, -.42)), EAR_N, .5, .11, "gold", 12, 4, True)
    ball("Ear2_L", hook + Vector((0, 0, -1.15)), (.27, .27, .4), "glow_emerald", True, 6, 4)

    # ---- trunk: ringed segments that taper into the raised tip
    for i in range(5):
        bone = "Trunk%d" % (i + 1)
        p, q = map(Vector, TRUNK[i:i + 2])
        r, s = 1.3 - .17 * i, 1.3 - .17 * (i + 1)
        ts = (-.14, .02, .3, .42, .7, .96, 1.1)
        rr = [(r + (s - r) * t) * k for t, k in zip(ts, (.86, 1, 1.0, 1.06, 1.0, 1.05, .8))]
        tube(bone, [p.lerp(q, t) for t in ts], rr, ["light", "jade", "light"], 10)
        d = (q - p).normalized()
        if i in (0, 2, 3):
            ring(bone, p.lerp(q, .55), d, (r + s) / 2 + .03, .15, "gold", 12, 4)
            front = d.cross(Vector((1, 0, 0)))
            front = front if front.y - .3 * front.z > 0 else -front
            jewel(bone, p.lerp(q, .55) + front * ((r + s) / 2 + .13), front, .34 - .05 * i, "ruby" if i == 2 else "glow_emerald", "shine", n=6)
    tip = Vector(TRUNK[-1])
    ball("Trunk5", tip + Vector((0, -.3, .12)), (.3, .34, .32), "pink", n=8, k=6)
    ball("Trunk5", tip + Vector((.0, .22, -.05)), (.36, .24, .26), "light", n=8, k=6)

    # ---- tail with a jade leaf tuft
    for i in range(3):
        p, q = map(Vector, TAIL[i:i + 2])
        r = .5 - .1 * i
        tube("Tail%d" % (i + 1), [p.lerp(q, -.12), p.lerp(q, .5), p.lerp(q, 1.05)], [r, r * .92, r * .8], ["jade", "light"], 8)
    ring("Tail3", Vector(TAIL[2]).lerp(Vector(TAIL[3]), .7), (0, -.3, -1), .36, .13, "gold", 8, 4)
    end = Vector(TAIL[3])
    for i in range(4):
        a = 2 * pi * i / 4
        o = Vector((sin(a), cos(a), 0))
        plate("Tail3", end + o * .2 + Vector((0, 0, -.45)), Vector((cos(a), -sin(a), 0)) * .33, Vector((0, 0, -.85)) + o * .14, o * .2, ("dark", "jade", "deep"), "shine", False)
    ball("Tail3", end + Vector((0, 0, -.5)), (.27, .27, .62), "glow_emerald", n=6, k=5)
