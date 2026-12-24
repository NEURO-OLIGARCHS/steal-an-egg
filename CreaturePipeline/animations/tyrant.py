"""Clips for the tyrant family: rolling heavy stride, level charging run, a roar at the sky and a lunging bite."""
from animations.kit import *


def leg(s):
    return ["Thigh_" + s, "Shin_" + s, "Foot_" + s]


def arms(p, a, amp=5, tuck=0.0, spread=0.0):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Arm_" + s, pitch=amp * x * sin(a) + tuck, roll=out(s, spread))
        p.add("Forearm_" + s, pitch=amp * sin(a - .7 + x) + tuck * .7)
        p.add("Hand_" + s, pitch=amp * 1.5 * sin(a - 1.3 + x))


def idle(rest):
    m = rest.motion
    T = 4.8

    def fn(t):
        p = Pose()
        a = TAU * t / T
        b = sin(2 * a)
        p.add("Hips", loc=(.16 * sin(a), 0, -.12 + .08 * b), roll=1.5 * sin(a))
        p.add("Chest", pitch=1.4 * b, roll=-1.2 * sin(a), loc=(0, 0, .04 * b))
        look = pulse(t, 1.4, .5) - .85 * pulse(t, 3.6, .5)
        sniff = pulse(t, 2.5, .3)
        p.add("Neck1", yaw=9 * look, pitch=1.6 * b - 5 * sniff)
        p.add("Head", yaw=12 * look, roll=4 * look + 1.5 * sin(a), pitch=1.8 * sin(2 * a - .7) - 6 * sniff)
        p.add("Jaw", pitch=-2 - 1.5 * b - 11 * pulse(t, 3.7, .3))
        p.add("Mane", pitch=1.6 * sin(2 * a - .8), roll=1.6 * sin(a - .7))
        p.add("Cape1", pitch=1.2 * sin(2 * a - .6))
        p.add("Cape2", pitch=1.8 * sin(2 * a - 1.1), roll=1.4 * sin(a - .8))
        p.add("Charm", pitch=2 * sin(2 * a - .4), roll=2.5 * sin(a - .8))
        arms(p, 2 * a, 4)
        for s in "LR":
            p.add("Hand_" + s, pitch=16 * (pulse(t, 1.9, .1) + pulse(t, 2.2, .1)))
        wave(p, "Tail", 5, a, 9, 2.5, .6)
        blink(p, t, 1.1, 2.3, 4.0)
        for s in "LR":
            tap = pulse(t, 3.0, .12) + pulse(t, 3.35, .12) if s == "R" else 0
            reach(rest, p, leg(s), (0, 0, m["toe"] * .2 * tap), 11 * tap)
        return p
    return clip("Idle", T, fn, True, key=.1)


def stride(rest, name, T, S, duty, height, lean, power):
    m = rest.motion
    fast = name == "Run"

    def fn(t):
        u = t / T
        a = TAU * u
        bob = cos(2 * a - 1.0)
        p = Pose()
        p.add("Hips", loc=(-.24 * sin(a + .5), .1 * sin(2 * a), -.34 * power + .15 * power * bob), roll=3 * sin(a + .4), yaw=5 * cos(a), pitch=-lean + 1.3 * sin(2 * a))
        p.add("Chest", roll=-2.6 * sin(a - .1), yaw=-7 * cos(a), pitch=-lean * .2)
        p.add("Neck1", yaw=2.5 * cos(a - .3), pitch=lean * .55 + 4 * power * sin(2 * a - .6), loc=(0, .1 * sin(2 * a), 0))
        p.add("Head", pitch=lean * .6 - 4.5 * power * sin(2 * a - .6), roll=2.2 * sin(a - .7), yaw=1.5 * cos(a))
        p.add("Jaw", pitch=-(15 if fast else 3) - 3 * sin(2 * a - .8))
        p.add("Mane", pitch=-6 * (power - 1) + 4 * power * sin(2 * a - 1.5), roll=3 * sin(a - .9))
        p.add("Cape1", pitch=-2 + 2.5 * sin(2 * a - 1), roll=2 * sin(a - .7))
        p.add("Cape2", pitch=-4 * power + 4 * sin(2 * a - 1.5), roll=3.5 * sin(a - 1))
        p.add("Charm", pitch=(12 if fast else 3) + 6 * sin(2 * a - .9), roll=5 * sin(a - .9))
        arms(p, 2 * a if fast else a, 9 * power, 14 if fast else 4)
        wave(p, "Tail", 5, a + .8, 10, 3.5, .65, lean * .28)
        blink(p, t, *([] if fast else [T * .5]), base=14 if fast else 0)
        for s, ph in (("L", 0), ("R", .5)):
            tread(rest, p, leg(s), u - ph, duty, S, height, m["toe"], m["heel"])
        return p
    return clip(name, T, fn, True, ((0, "StepL"), (T / 2, "StepR")), pace(m, S, duty, T))


def walk(rest):
    m = rest.motion
    return stride(rest, "Walk", m["time_walk"], m["stride_walk"], .6, m["lift"], 3, 1)


def run(rest):
    m = rest.motion
    return stride(rest, "Run", m["time_run"], m["stride_run"], .4, m["lift"] * 1.5, 13, 1.4)


def alert(rest):
    """Coil, then plant the feet and roar upwards with the whole body shaking."""
    m = rest.motion
    T = .63

    def fn(t):
        p = Pose()
        crouch = pulse(t, .1, .06)
        go = smoothstep((t - .1) / .17) * (1 - .13 * smoothstep((t - .36) / .27))
        shake = go * sin(TAU * 11.5 * t)
        p.add("Hips", loc=(0, -.35 * go, -.75 * crouch + .1 * go - .1), pitch=9 * go - 7 * crouch, roll=1 * shake)
        p.add("Chest", pitch=8 * go - 5 * crouch)
        p.add("Neck1", pitch=7 * go - 10 * crouch, roll=1.5 * shake)
        p.add("Head", pitch=2 * go - 8 * crouch, yaw=2.2 * shake)
        p.add("Jaw", pitch=-m["roar"] * go)
        p.add("Mane", pitch=-9 * go + 8 * crouch, roll=5 * shake)
        p.add("Cape1", pitch=-5 * go)
        p.add("Cape2", pitch=-13 * go)
        p.add("Charm", pitch=11 * go, roll=6 * shake)
        for s in "LR":
            p.add("Arm_" + s, pitch=22 * go - 16 * crouch, roll=out(s, 34 * go))
            p.add("Forearm_" + s, pitch=-14 * go + 20 * crouch)
            p.add("Hand_" + s, pitch=-20 * go + 8 * shake)
            p.add("Lid_" + s, pitch=18 * go - 28 * crouch)
        wave(p, "Tail", 5, TAU * t * 1.8, 8, 2, .7, 7 * go)
        for s in "LR":
            reach(rest, p, leg(s), (.2 * go if s == "L" else -.2 * go, 0, 0))
        return p
    return clip("Alert", T, fn, events=((.24, "Roar"),))


def attack(rest):
    """Head back, then the whole neck whips forward and the jaws snap shut on impact."""
    m = rest.motion
    T = .54

    def fn(t):
        p = Pose()
        load = max(0, hermite([(0, 0), (.13, 1), (.23, 0), (T, 0)], t))
        hit = smoothstep((t - .14) / .1) * (1 - smoothstep((t - .34) / .2))
        gape = hermite([(0, 3), (.12, m["roar"]), (.21, m["roar"] * 1.05), (.27, -1), (.34, 2), (T, 3)], t)
        thrash = hit * sin(TAU * 7 * (t - .26)) * (1 if t > .26 else 0)
        p.add("Hips", loc=(0, -.7 * load + 1.5 * hit, .15 * load - .75 * hit), pitch=9 * load - 13 * hit)
        p.add("Chest", pitch=7 * load - 8 * hit)
        p.add("Neck1", pitch=13 * load - 9 * hit, loc=(0, .35 * hit, 0), yaw=6 * thrash)
        p.add("Head", pitch=5 * load + 11 * hit, yaw=8 * thrash)
        p.add("Jaw", pitch=-gape)
        p.add("Mane", pitch=-10 * load + 12 * hit)
        p.add("Cape2", pitch=-10 * load + 12 * pulse(t, .29, .07))
        p.add("Charm", pitch=18 * load)
        for s in "LR":
            p.add("Arm_" + s, pitch=-14 * load + 34 * hit, roll=out(s, 14 * load))
            p.add("Hand_" + s, pitch=-22 * hit)
            p.add("Lid_" + s, pitch=-20 * hit)
        wave(p, "Tail", 5, TAU * t * 1.6, 5, 2, .6, 5 * load - 7 * hit)
        lead = hermite([(0, 0), (.12, 0), (.24, 1.5), (.36, 1.4), (T, 0)], t)
        lift = pulse(t, .18, .06)
        reach(rest, p, leg("L"), (0, lead, .9 * lift))
        reach(rest, p, leg("R"), (0, 0, 0))
        return p
    return clip("Attack", T, fn, events=((.26, "Impact"),))


CLIPS = [idle, walk, run, alert, attack]
