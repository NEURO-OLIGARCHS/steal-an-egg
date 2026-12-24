"""Clips for the beetle family: tripod gait, wing cases that breathe, flare on alert and a horn toss attack."""
from animations.kit import *

ROWS = "ABC"
GROUND = {("A", "L"): 0, ("B", "R"): 0, ("C", "L"): 0, ("A", "R"): .5, ("B", "L"): .5, ("C", "R"): .5}


def leg(r, s):
    return ["%s%s_%s" % (n, r, s) for n in ("Femur", "Tibia", "Claw")]


def shell(p, open_, lift=0.0, wings=0.0, buzz=0.0):
    """open_ swings the cases outward from their front hinge; wings unfold the hind wings below them."""
    for s, x in (("L", 1), ("R", -1)):
        p.add("Shell_" + s, yaw=-x * open_, pitch=-lift, roll=out(s, -open_ * .45))
        p.add("Wing_" + s, yaw=-x * wings, pitch=-lift * .4 - .12 * wings, roll=out(s, -buzz))


def feelers(p, a, amp=6, lift=0.0, back=0.0):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Antenna1_" + s, pitch=amp * sin(a + .6 * x) + lift - back, yaw=x * amp * .6 * cos(a))
        p.add("Antenna2_" + s, pitch=amp * 1.4 * sin(a - .8 + .6 * x) + lift * .6 - back)


def chew(p, a):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Mandible_" + s, yaw=x * a)


def idle(rest):
    T = 4.8

    def fn(t):
        p = Pose()
        a = TAU * t / T
        b = sin(2 * a)
        p.add("Hips", loc=(.08 * sin(a), 0, -.1 + .1 * b), roll=.8 * sin(a), pitch=.6 * b)
        p.add("Chest", pitch=1.2 * b, yaw=2 * sin(a))
        look = pulse(t, 1.5, .5) - pulse(t, 3.6, .5)
        p.add("Head", yaw=12 * look, roll=4 * look, pitch=2 * sin(2 * a - .7))
        p.add("Horn", pitch=1.2 * sin(2 * a - 1))
        flare = pulse(t, 2.6, .35)
        shell(p, 1.2 + 1.2 * b + 13 * flare, .6 + 6 * flare, 16 * flare, 5 * flare * sin(TAU * 5 * t))
        feelers(p, 2 * a, 7)
        chew(p, 4 + 4 * b + 12 * (pulse(t, .7, .1) + pulse(t, 1.0, .1)))
        p.add("Core", loc=(0, 0, .06 * b))
        blink(p, t, 1.2, 2.3, 4.0)
        for r in ROWS:
            for s in "LR":
                tap = pulse(t, 3.2, .1) + pulse(t, 3.5, .1) if (r, s) == ("A", "R") else 0
                reach(rest, p, leg(r, s), (0, .2 * tap, .6 * tap))
        return p
    return clip("Idle", T, fn, True, key=.1)


def crawl(rest, name, T, stride, duty, height, power):
    m = rest.motion

    def fn(t):
        u = t / T
        a = TAU * u
        p = Pose()
        p.add("Hips", loc=(-.12 * sin(a), 0, -.12 + .14 * power * cos(2 * a - .8)), roll=2.2 * sin(a), yaw=2.6 * cos(a), pitch=-2 * (power - 1) + 1.2 * sin(2 * a))
        p.add("Chest", yaw=-3.4 * cos(a), pitch=1.6 * sin(2 * a - .6))
        p.add("Head", yaw=1.6 * cos(a - .4), pitch=2.4 * sin(2 * a - 1.1) - 7 * (power - 1), roll=-2 * sin(a))
        p.add("Horn", pitch=2 * sin(2 * a - 1.6))
        fast = name == "Run"
        shell(p, 2 + 1.6 * sin(2 * a - .6) + (25 if fast else 0), 1 + sin(2 * a - .6) + (11 if fast else 0), 34 if fast else 0, 15 * sin(4 * a) if fast else 0)
        feelers(p, 2 * a, 6, 0, 26 if fast else 0)
        chew(p, (13 if fast else 5) + 4 * sin(2 * a))
        blink(p, t, *([] if fast else [T * .5]), base=14 if fast else 0)
        for (r, s), ph in GROUND.items():
            tread(rest, p, leg(r, s), u - ph, duty, stride, height, 0, 0, .5)
        return p
    return clip(name, T, fn, True, ((0, "StepL"), (T / 2, "StepR")), pace(m, stride, duty, T))


def walk(rest):
    m = rest.motion
    return crawl(rest, "Walk", m["time_walk"], m["stride_walk"], .56, m["lift"], 1)


def run(rest):
    m = rest.motion
    return crawl(rest, "Run", m["time_run"], m["stride_run"], .44, m["lift"] * 1.5, 1.6)


def alert(rest):
    """Threat display: cases snap open, wings buzz, forelegs and horn go up."""
    T = .63

    def fn(t):
        p = Pose()
        crouch = pulse(t, .1, .06)
        go = smoothstep((t - .1) / .16) * (1 - .12 * smoothstep((t - .36) / .27))
        shake = go * sin(TAU * 12 * t)
        p.add("Hips", loc=(0, -.3 * go, -.6 * crouch + .5 * go), pitch=12 * go - 3 * crouch)
        p.add("Chest", pitch=8 * go - 3 * crouch, roll=1.2 * shake)
        p.add("Head", pitch=9 * go - 10 * crouch, yaw=2 * shake)
        p.add("Horn", pitch=3 * shake)
        shell(p, 46 * go + 2 * shake, 24 * go, 66 * go, 20 * go * sin(TAU * 13 * t))
        feelers(p, TAU * 2 * t, 6, 12 * go, 0)
        chew(p, 30 * go)
        p.add("Core", loc=(0, 0, .7 * go))
        for s in "LR":
            p.add("Lid_" + s, pitch=18 * go - 26 * crouch)
        for r in ROWS:
            for s in "LR":
                up = go if r == "A" else 0
                k = 1 if s == "L" else .85
                reach(rest, p, leg(r, s), ((.5 if s == "L" else -.5) * up, 1.0 * up * k, 3.4 * up * k), 0)
        return p
    return clip("Alert", T, fn, events=((.24, "Roar"),))


def attack(rest):
    """Drop the horn, charge, and toss the head up on impact."""
    T = .54

    def fn(t):
        p = Pose()
        load = max(0, hermite([(0, 0), (.13, 1), (.23, 0), (T, 0)], t))
        hit = smoothstep((t - .14) / .1) * (1 - smoothstep((t - .36) / .18))
        toss = smoothstep((t - .24) / .07) * (1 - smoothstep((t - .38) / .16))
        p.add("Hips", loc=(0, -.9 * load + 1.5 * hit, -.45 * load + .2 * toss), pitch=-6 * load + 5 * toss)
        p.add("Chest", pitch=-7 * load + 9 * toss)
        p.add("Head", pitch=-19 * load - 8 * hit * (1 - toss) + 20 * toss)
        p.add("Horn", pitch=-4 * load + 7 * toss)
        shell(p, 10 * load + 34 * hit, 4 * load + 16 * hit, 50 * hit, 18 * hit * sin(TAU * 13 * t))
        feelers(p, TAU * 2 * t, 5, 0, 24 * hit)
        chew(p, 22 * load - 6 * hit)
        for s in "LR":
            p.add("Lid_" + s, pitch=-20 * load - 10 * hit)
        for r in ROWS:
            for s in "LR":
                f = .9 * hit if r == "A" else 0
                reach(rest, p, leg(r, s), (0, f, .7 * load if r == "A" else 0))
        return p
    return clip("Attack", T, fn, events=((.26, "Impact"),))


CLIPS = [idle, walk, run, alert, attack]
