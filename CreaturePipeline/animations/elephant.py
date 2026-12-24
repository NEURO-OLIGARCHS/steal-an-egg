"""Clips for the elephant family. All four feet are planted with two-bone IK, so the stance speed matches design_speed.
MOTION: stride_walk, stride_run (authored studs per stance), scale (game height / authored height)."""
import math
from animations.library import Pose, hermite, keyed_pose, pulse, smoothstep, hips_world_pitch, vec_to_euler_pitch

TAU = math.tau
sin, cos = math.sin, math.cos
FRONT, HIND = ("Shoulder", "Elbow", "Palm"), ("Thigh", "Shin", "Foot")
LEGS = [(HIND, "L", 0.0), (FRONT, "L", .25), (HIND, "R", .5), (FRONT, "R", .75)]
WALK_DUTY, WALK_TIME = .66, 1.2
RUN_DUTY, RUN_TIME = .4, .6


def plant(rest, pose, stems, side, forward=0.0, lift=0.0, tilt=0.0):
    """Put the foot at rest + (forward, lift). tilt pitches the sole (positive raises the toes)."""
    top, mid, foot = (rest.h[s + "_" + side] for s in stems)
    names = [s + "_" + side for s in stems]
    A = rest.skel.world(pose.matrices())
    parent = A[rest.skel.parent[names[0]]]
    hip = parent @ top
    hf, hz = -hip.y, hip.z
    df, dz = -foot.y + forward - hf, foot.z + lift - hz
    L1 = math.hypot(mid.y - top.y, mid.z - top.z)
    L2 = math.hypot(foot.y - mid.y, foot.z - mid.z)
    d = max(abs(L1 - L2) + .05, min(L1 + L2 - .01, math.hypot(df, dz)))
    psi = vec_to_euler_pitch(df, dz)
    alpha = math.degrees(math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))))
    a, s = math.radians(psi + alpha), math.radians(psi)
    knee = (hf + L1 * sin(a), hz - L1 * cos(a))
    ankle = (hf + d * sin(s), hz - d * cos(s))
    shin = vec_to_euler_pitch(ankle[0] - knee[0], ankle[1] - knee[1])
    t = psi + alpha - vec_to_euler_pitch(-(mid.y - top.y), mid.z - top.z)
    k = shin - vec_to_euler_pitch(-(foot.y - mid.y), foot.z - mid.z)
    roll = math.degrees(math.atan2(-(parent.to_3x3().col[0]).z, parent.to_3x3().col[0].x))
    pose.add(names[0], pitch=t - hips_world_pitch(parent), roll=-roll)
    pose.add(names[1], pitch=k - t)
    pose.add(names[2], pitch=tilt - k)


def blink(pose, t, *times):
    shut = max(pulse(t, x, .055) for x in times)
    for s in "LR":
        pose.add("Lid_" + s, pitch=-58 * shut)


def ears(pose, spread, fold=0.0, lift=0.0):
    """spread > 0 opens the ears towards the viewer; fold lags on the outer half."""
    for s, x in (("L", 1), ("R", -1)):
        pose.add("Ear1_" + s, yaw=x * spread, roll=-x * lift)
        pose.add("Ear2_" + s, yaw=x * fold, roll=-x * lift * .6)


def trunk(pose, phase, sway=3.0, curl=2.5, lift=0.0, twist=0.0):
    for i in range(5):
        pose.add("Trunk%d" % (i + 1), pitch=curl * sin(phase - .75 * i) + lift * (.7 + .15 * i),
                 yaw=sway * sin(phase * 1.0 - .6 * i + .5) + twist)


def tail(pose, phase, amp):
    for i in range(3):
        pose.add("Tail%d" % (i + 1), yaw=amp * (.6 + .3 * i) * sin(phase - .8 * i), pitch=2 * cos(2 * phase - i))


def idle(rest):
    T = 4.8

    def fn(t):
        p = Pose()
        a = TAU * t / T
        breath = sin(2 * a)
        p.add("Hips", loc=(.09 * sin(a), 0, .055 * breath - .05), roll=.8 * sin(a))
        p.add("Chest", pitch=.7 * breath, loc=(0, 0, .02 * breath))
        look = pulse(t, 1.5, .55)
        call = pulse(t, 3.4, .5)
        p.add("Head", yaw=7 * sin(a - .4), pitch=1.8 * sin(2 * a - .7) + 6 * call, roll=2.5 * sin(a + .8) + 4 * look)
        p.add("Jaw", pitch=-1.5 - breath - 9 * call)
        flap = pulse(t, 1.0, .16) + .8 * pulse(t, 1.5, .16) + pulse(t, 3.4, .3)
        ears(p, 4 * sin(2 * a) + 17 * flap, 5 * sin(2 * a - .8) + 12 * (pulse(t, 1.12, .16) + .8 * pulse(t, 1.62, .16)))
        trunk(p, a, 5, 3.5 * 1, lift=9 * call)
        tail(p, 2 * a, 11)
        p.add("Hoard", roll=.5 * sin(a - .4), loc=(0, 0, .02 * sin(2 * a - .8)))
        for s, x in (("L", 1), ("R", -1)):
            p.add("Drape_" + s, roll=x * (-1.2 - 1.1 * sin(a * 1 - .5)))
        blink(p, t, 1.2, 1.8, 3.9)
        for stems, side, _ in LEGS:
            tap = pulse(t, 2.5, .16) if stems is FRONT and side == "R" else 0
            plant(rest, p, stems, side, .25 * tap, .5 * tap, 9 * tap)
        return p
    return dict(name="Idle", duration=T, key_step=.1, loop=True, fn=fn, events=[])


def step(u, duty, stride, height):
    """Foot offset for cycle position u: linear stance, eased swing."""
    if u < duty:
        q = u / duty
        return stride * (.5 - q), 0, -13 * smoothstep((q - .78) / .22) + 9 * (1 - smoothstep(q / .14))
    q = (u - duty) / (1 - duty)
    f = stride * (-.5 + smoothstep(q) + .1 * sin(TAU * q) * (1 - q))
    return f, height * sin(math.pi * q ** .85), -13 * (1 - q) ** 2 - 24 * sin(math.pi * q) * (1 - q) + 9 * smoothstep((q - .6) / .4)


def heel(rest, stems, side, tilt):
    """Lift of the ankle that keeps the sole's edge on the ground while it is tilted."""
    return (1.75 if tilt < 0 else 1.2) * abs(sin(math.radians(tilt)))


def walk(rest):
    m = rest.motion
    T = WALK_TIME

    def fn(t):
        u = t / T
        a = TAU * u
        p = Pose()
        p.add("Hips", loc=(-.2 * sin(a + .5), 0, -.42 + .09 * cos(2 * a - .9)), roll=1.9 * sin(a + .4), yaw=2 * cos(a),
              pitch=.9 * sin(2 * a))
        p.add("Chest", yaw=-3.2 * cos(a), roll=-1.2 * sin(a - .6), pitch=-.6 * sin(2 * a))
        p.add("Head", yaw=2.4 * cos(a - .4), roll=2.6 * sin(a - .9), pitch=3.2 * sin(2 * a - .5) + 1.5, loc=(0, 0, .06 * sin(2 * a - 1)))
        p.add("Jaw", pitch=-2.5 - 1.5 * sin(2 * a - 1))
        ears(p, 5 + 8 * sin(2 * a - 1.2), 8 * sin(2 * a - 2.3), 1.5 * sin(2 * a))
        trunk(p, a - .5, 5.5, 4)
        tail(p, a, 12)
        p.add("Hoard", roll=-1.4 * sin(a - .3), pitch=.9 * sin(2 * a - .8), loc=(0, 0, .045 * (1 + sin(2 * a - 1.6))))
        for s, x in (("L", 1), ("R", -1)):
            p.add("Drape_" + s, roll=x * (-4.5 - 3.5 * sin(2 * a - .9 * x)), pitch=3.5 * sin(a - .7))
        blink(p, t, .55)
        for stems, side, ph in LEGS:
            f, z, tilt = step((u - ph) % 1, WALK_DUTY, m["stride_walk"], .85)
            plant(rest, p, stems, side, f, z + heel(rest, stems, side, tilt), tilt)
        return p
    return dict(name="Walk", duration=T, key_step=1 / 30, loop=True, fn=fn,
                events=[dict(t=0, name="StepL"), dict(t=T / 2, name="StepR")],
                design_speed=m["stride_walk"] * m["scale"] / (WALK_DUTY * T))


def run(rest):
    m = rest.motion
    T = RUN_TIME
    phases = {("Thigh", "L"): 0, ("Thigh", "R"): .12, ("Shoulder", "L"): .5, ("Shoulder", "R"): .62}

    def fn(t):
        u = t / T
        a = TAU * u
        p = Pose()
        p.add("Hips", loc=(0, .22 * sin(a), -.38 + .3 * sin(a * 2 - .5)), pitch=6.5 * cos(a - .55), roll=1.3 * sin(a))
        p.add("Chest", pitch=3.4 * cos(a - 1.1), yaw=1.2 * sin(a))
        p.add("Head", pitch=-5.5 * cos(a - 1.0) - 5, roll=2 * sin(a - .5), loc=(0, .1 * sin(a), .14 * sin(a - .8)))
        p.add("Jaw", pitch=-11 - 5 * sin(a - .5))
        ears(p, -13 + 11 * sin(a - 1.1), 14 * sin(a - 2.0), 5 + 5 * sin(a - .7))
        trunk(p, a - .4, 4, 7, lift=5)
        tail(p, a, 8)
        for i in range(3):
            p.add("Tail%d" % (i + 1), pitch=-16)
        p.add("Hoard", pitch=2.5 * sin(a - .8), loc=(0, 0, .16 * max(0, sin(a - 1.3))))
        for s, x in (("L", 1), ("R", -1)):
            p.add("Drape_" + s, roll=x * (-14 - 9 * sin(a - .8)), pitch=-7 + 5 * sin(a))
        for s in "LR":
            p.add("Lid_" + s, pitch=-14)
        for stems, side, _ in LEGS:
            f, z, tilt = step((u - phases[stems[0], side]) % 1, RUN_DUTY, m["stride_run"], 1.45)
            plant(rest, p, stems, side, f, z + heel(rest, stems, side, tilt), tilt)
        return p
    return dict(name="Run", duration=T, key_step=1 / 30, loop=True, fn=fn,
                events=[dict(t=0, name="StepL"), dict(t=T / 2, name="StepR")],
                design_speed=m["stride_run"] * m["scale"] / (RUN_DUTY * T))


def rear(rest, p, up, tuck, forward=0.0):
    """Hind feet stay planted; front feet leave the ground by the raised amount."""
    for stems, side, _ in LEGS:
        if stems is HIND:
            plant(rest, p, stems, side, 0, 0, 0)
        else:
            late = .8 if side == "R" else 1
            plant(rest, p, stems, side, forward + tuck * .55 * late, up * late, -26 * tuck * late)


def alert(rest):
    """Rears up, throws the ears wide and trumpets."""
    T = .63

    def fn(t):
        p = Pose()
        keyed_pose(p, [
            (0, {}),
            (.1, {"Hips": dict(pitch=-3, loc=(0, .1, -.55)), "Chest": dict(pitch=-3), "Head": dict(pitch=-9),
                  "Hoard": dict(loc=(0, 0, -.02)), "Jaw": dict(pitch=-2)}),
            (.3, {"Hips": dict(pitch=15, loc=(0, -.35, .25)), "Chest": dict(pitch=5), "Head": dict(pitch=11),
                  "Jaw": dict(pitch=-27), "Hoard": dict(pitch=-3, loc=(0, 0, .2))}),
            (T, {"Hips": dict(pitch=11, loc=(0, -.3, .12)), "Chest": dict(pitch=4), "Head": dict(pitch=9),
                 "Jaw": dict(pitch=-24)}),
        ], t)
        go = smoothstep((t - .08) / .2)
        crouch = pulse(t, .1, .06)
        shake = go * sin(TAU * 11 * t)
        p.add("Head", yaw=1.8 * shake)
        ears(p, 30 * go - 16 * crouch, 12 * go + 7 * shake, 5 * go)
        curl = [22, 20, 14, 8, -6]
        for i in range(5):
            p.add("Trunk%d" % (i + 1), pitch=curl[i] * go - 7 * crouch, yaw=1.5 * shake)
        tail(p, TAU * t * 1.7, 8)
        for i in range(3):
            p.add("Tail%d" % (i + 1), pitch=-14 * go)
        for s, x in (("L", 1), ("R", -1)):
            p.add("Drape_" + s, roll=-x * (3 + 11 * go), pitch=-9 * go)
            p.add("Lid_" + s, pitch=16 * go - 30 * crouch)
        rear(rest, p, 1.75 * go, go)
        return p
    return dict(name="Alert", duration=T, key_step=1 / 30, loop=False, fn=fn, events=[dict(t=.24, name="Roar")])


def attack(rest):
    """Rear, then a two-footed stomp while the trunk whips down."""
    T = .54

    def fn(t):
        p = Pose()
        keyed_pose(p, [
            (0, {}),
            (.13, {"Hips": dict(pitch=19, loc=(0, -.5, .2)), "Chest": dict(pitch=6), "Head": dict(pitch=9), "Jaw": dict(pitch=-20),
                   "Hoard": dict(pitch=-3, loc=(0, 0, .05))}),
            (.25, {"Hips": dict(pitch=-6, loc=(0, 1.0, -.85)), "Chest": dict(pitch=-5), "Head": dict(pitch=-13), "Jaw": dict(pitch=-24),
                   "Hoard": dict(loc=(0, 0, .3), pitch=4)}),
            (.35, {"Hips": dict(pitch=-4, loc=(0, .85, -.7)), "Chest": dict(pitch=-3), "Head": dict(pitch=-9), "Jaw": dict(pitch=-10),
                   "Hoard": dict(loc=(0, 0, .02))}),
            (T, {"Hips": dict(loc=(0, .1, -.1)), "Head": dict(pitch=-1), "Jaw": dict(pitch=-3)}),
        ], t)
        up = hermite([(0, 0), (.13, 1), (.25, 0), (T, 0)], t)
        whip = hermite([(0, 0), (.13, 21), (.25, 15), (.36, 9), (T, 0)], t)
        for i in range(5):
            p.add("Trunk%d" % (i + 1), pitch=whip * (1 - .13 * i))
        hit = pulse(t, .27, .08)
        ears(p, 22 * up - 20 * hit, -16 * hit + 10 * up, 6 * up)
        tail(p, TAU * t * 1.4, 7)
        for s, x in (("L", 1), ("R", -1)):
            p.add("Drape_" + s, roll=-x * (4 + 12 * up + 16 * pulse(t, .3, .08)))
            p.add("Lid_" + s, pitch=-20 * hit)
        lunge = .9 * smoothstep((t - .1) / .14) * (1 - smoothstep((t - .38) / .16))
        rear(rest, p, 2.1 * max(0, up), max(0, up), lunge)
        return p
    return dict(name="Attack", duration=T, key_step=1 / 30, loop=False, fn=fn, events=[dict(t=.26, name="Impact")])


CLIPS = [idle, walk, run, alert, attack]
