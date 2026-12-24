"""Clips for the feline family. MOTION["gait"]: "regal" (lion, slow lateral walk) or "volt" (fox, springy trot)."""
from animations.kit import *

FORE, HIND = ("Shoulder_%s", "Elbow_%s", "Palm_%s"), ("Thigh_%s", "Shin_%s", "Foot_%s")


def leg(stems, s):
    return [n % s for n in stems]


def feet(rest, p, u, phases, duty, stride, height):
    m = rest.motion
    for (stems, s), ph in phases.items():
        tread(rest, p, leg(stems, s), u - ph, duty, stride, height, m["toe"], m["heel"])


def ears(p, pitch=0.0, twist=0.0, spread=0.0):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Ear_" + s, pitch=pitch, yaw=twist * x, roll=out(s, -spread))


def idle(rest):
    m = rest.motion
    volt = m["gait"] == "volt"
    T = 4.8

    def fn(t):
        p = Pose()
        a = TAU * t / T
        b = sin(2 * a)
        p.add("Hips", loc=(.07 * sin(a), 0, -.08 + .05 * b), roll=.8 * sin(a))
        p.add("Chest", pitch=.9 * b, loc=(0, 0, .03 * b))
        look = pulse(t, 1.5, .5) - .8 * pulse(t, 3.4, .5)
        p.add("Neck1", yaw=9 * look, pitch=1.5 * b)
        p.add("Head", yaw=11 * look, roll=3 * sin(a + .6) + (7 * pulse(t, 3.4, .4) if volt else 0), pitch=1.6 * sin(2 * a - .7))
        p.add("Jaw", pitch=-1 - b - 9 * pulse(t, 2.5, .25))
        p.add("Mane", roll=1.6 * sin(2 * a - 1), pitch=1.4 * sin(2 * a - .5))
        p.add("Halo", loc=(0, 0, .16 * sin(2 * a - .8)), yaw=360 * t / T)
        ears(p, 2 * b, 12 * pulse(t, 1.0, .1) + 9 * pulse(t, 3.0, .1))
        wave(p, "Tail", 5, (2 if volt else 1) * a, 9 if volt else 7, 3, .6)
        p.add("Cloak1", pitch=.8 * b)
        p.add("Cloak2", pitch=1.2 * sin(2 * a - .7), roll=.8 * sin(a - .5))
        p.add("Charm", pitch=2 * sin(2 * a - .4), roll=2 * sin(a - .7))
        blink(p, t, 1.1, 2.1, 3.9)
        for stems in (FORE, HIND):
            for s in "LR":
                tap = pulse(t, 2.9, .13) + .8 * pulse(t, 3.2, .1) if stems is FORE and s == "R" else 0
                reach(rest, p, leg(stems, s), (0, .3 * tap, .55 * tap), -10 * tap)
        return p
    return clip("Idle", T, fn, True, key=.1)


def walk(rest):
    m = rest.motion
    volt = m["gait"] == "volt"
    T, duty = m["time_walk"], .54 if volt else .62
    phases = {(HIND, "L"): 0, (FORE, "R"): .06, (HIND, "R"): .5, (FORE, "L"): .56} if volt else \
        {(HIND, "L"): 0, (FORE, "L"): .25, (HIND, "R"): .5, (FORE, "R"): .75}

    def fn(t):
        u = t / T
        a = TAU * u
        p = Pose()
        bob = cos(2 * a - .9)
        p.add("Hips", loc=(-.12 * sin(a + .5), 0, -.3 + (.16 if volt else .08) * bob), roll=2 * sin(a + .4), yaw=3 * cos(a), pitch=1.1 * sin(2 * a))
        p.add("Chest", yaw=-5 * cos(a), roll=-2 * sin(a - .4), pitch=-.8 * sin(2 * a))
        p.add("Neck1", yaw=2 * cos(a), pitch=2 * sin(2 * a - .5) + (3 if not volt else 0))
        p.add("Head", yaw=1.2 * cos(a - .3), pitch=-2.4 * sin(2 * a - .5), roll=1.6 * sin(a - .8))
        p.add("Jaw", pitch=-2 - 1.5 * sin(2 * a - .8))
        p.add("Mane", roll=3 * sin(a - .9), pitch=2.6 * sin(2 * a - 1.4))
        p.add("Halo", loc=(0, 0, .12 * sin(2 * a - 1.6)), yaw=360 * u, roll=2 * sin(a - 1))
        ears(p, 5 * sin(2 * a - 1.4))
        wave(p, "Tail", 5, a if not volt else 2 * a, 8, 4, .7, 1 if not volt else 0)
        p.add("Cloak1", roll=1.4 * sin(a - .6), pitch=1.2 * sin(2 * a - .8))
        p.add("Cloak2", roll=3.4 * sin(a - 1), pitch=-2 + 2.4 * sin(2 * a - 1.3))
        p.add("Charm", roll=6 * sin(a - .7), pitch=5 * sin(2 * a - .8))
        blink(p, t, T * .45)
        feet(rest, p, u, phases, duty, m["stride_walk"], m["lift"])
        return p
    return clip("Walk", T, fn, True, ((0, "StepL"), (T / 2, "StepR")), pace(m, m["stride_walk"], duty, T))


def run(rest):
    m = rest.motion
    T, duty = m["time_run"], .34
    phases = {(HIND, "L"): 0, (HIND, "R"): .1, (FORE, "L"): .46, (FORE, "R"): .56}

    def fn(t):
        u = t / T
        a = TAU * u
        p = Pose()
        p.add("Hips", loc=(0, .3 * sin(a), -.3 + .42 * sin(2 * a - .9)), pitch=9 * cos(a - .5), roll=1.6 * sin(a))
        p.add("Chest", pitch=-9 * cos(a - 1.0) + 2, yaw=1.5 * sin(a))
        p.add("Neck1", pitch=-5 - 4 * cos(a - 1.1))
        p.add("Head", pitch=4 + 4 * cos(a - 1.2), roll=1.6 * sin(a - .4))
        p.add("Jaw", pitch=-12 - 5 * sin(a))
        p.add("Mane", pitch=-9 + 7 * sin(a - 1.4))
        p.add("Halo", loc=(0, -.35, .18 * sin(a - 1.4)), yaw=360 * u, pitch=6 * sin(a - 1.2))
        ears(p, 20 + 7 * sin(a - 1.2))
        wave(p, "Tail", 5, a, 4, 6, .6, -5)
        p.add("Cloak1", pitch=-3 + 3 * sin(a - .9))
        p.add("Cloak2", pitch=-15 + 8 * sin(a - 1.4), roll=3 * sin(a - 1))
        p.add("Charm", pitch=16 + 10 * sin(a - .8))
        blink(p, t, base=14)
        feet(rest, p, u, phases, duty, m["stride_run"], m["lift"] * 1.7)
        return p
    return clip("Run", T, fn, True, ((0, "StepL"), (T / 2, "StepR")), pace(m, m["stride_run"], duty, T))


def paws(rest, p, up, fwd, tuck, drop=0.0):
    for s in "LR":
        k = 1 if s == "L" else .82
        reach(rest, p, leg(FORE, s), (0, fwd + .35 * tuck * k, up * k), -30 * tuck * k)
        reach(rest, p, leg(HIND, s), (0, 0, 0), 0)


def alert(rest):
    """The lion rears and roars at the sky; the fox arches, bristles and spits lightning."""
    m = rest.motion
    volt = m["gait"] == "volt"
    T = .63

    def fn(t):
        p = Pose()
        crouch = pulse(t, .1, .06)
        go = smoothstep((t - .1) / .17) * (1 - .15 * smoothstep((t - .36) / .27))
        shake = go * sin(TAU * 11.5 * t)
        rise = (7 if volt else 17) * go
        p.add("Hips", loc=(0, -.3 * go, -.5 * crouch + (.25 if volt else .1) * go), pitch=rise - 3 * crouch)
        p.add("Chest", pitch=(-9 if volt else 7) * go - 4 * crouch, roll=1.1 * shake)
        p.add("Neck1", pitch=(-3 if volt else 1) * go - 6 * crouch)
        p.add("Head", pitch=(6 if volt else -1) * go - 7 * crouch, yaw=2 * shake)
        p.add("Jaw", pitch=-m["roar"] * go)
        p.add("Mane", pitch=-7 * go + 8 * crouch, roll=4 * shake)
        p.add("Halo", loc=(0, 0, .5 * go - .2 * crouch), yaw=360 * t / T)
        ears(p, (22 if volt else 14) * go, 0, -7 * go)
        wave(p, "Tail", 5, TAU * t * 2.2, 5 + 4 * go, 2, .6, -(13 if volt else 6) * go)
        p.add("Cloak1", pitch=-2 * go)
        p.add("Cloak2", pitch=-12 * go)
        p.add("Charm", pitch=12 * go, roll=5 * shake)
        for s in "LR":
            p.add("Lid_" + s, pitch=20 * go - 28 * crouch)
        paws(rest, p, (.25 if volt else 1.9) * go, 0, (.1 if volt else 1) * go)
        return p
    return clip("Alert", T, fn, events=((.24, "Roar"),))


def attack(rest):
    """Pounce: load the haunches, leap and slam both forepaws."""
    m = rest.motion
    T = .54

    def fn(t):
        p = Pose()
        up = max(0, hermite([(0, 0), (.13, 1), (.25, 0), (T, 0)], t))
        hit = smoothstep((t - .12) / .12) * (1 - smoothstep((t - .34) / .2))
        jolt = pulse(t, .27, .06)
        p.add("Hips", loc=(0, -.5 * up + 1.1 * hit, .35 * up - .55 * hit), pitch=19 * up - 8 * hit)
        p.add("Chest", pitch=7 * up - 7 * hit)
        p.add("Neck1", pitch=5 * up - 5 * hit)
        p.add("Head", pitch=8 * up - 5 * hit)
        p.add("Jaw", pitch=-m["roar"] * (.65 * up + .9 * hit))
        p.add("Mane", pitch=-10 * up + 15 * jolt)
        p.add("Halo", loc=(0, 0, .35 * up - .2 * jolt), yaw=360 * t / T)
        ears(p, 22 * up + 12 * hit)
        wave(p, "Tail", 5, TAU * t * 2, 6, 3, .6, -8 * up + 6 * hit)
        p.add("Cloak2", pitch=-14 * up + 10 * jolt)
        p.add("Charm", pitch=18 * up - 10 * jolt)
        for s in "LR":
            p.add("Lid_" + s, pitch=-18 * hit + 10 * up)
        f = hermite([(0, 0), (.14, .7), (.25, 1.35), (.35, 1.2), (T, 0)], t)
        paws(rest, p, 2.3 * up, f, up)
        return p
    return clip("Attack", T, fn, events=((.26, "Impact"),))


CLIPS = [idle, walk, run, alert, attack]
