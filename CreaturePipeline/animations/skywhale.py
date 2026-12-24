"""Clips for the skywhale family. Nothing touches the ground: the body hovers and the wings, tail and halo trail it."""
from animations.kit import *


def wings(p, flap, lag, sweep=0.0, phase=0.0, bias=0.0):
    """flap > 0 raises the wings. The outer sections follow the inner one."""
    for s, x in (("L", 1), ("R", -1)):
        for i, k in enumerate((1, .85, .8)):
            p.add("Wing%d_%s" % (i + 1, s), roll=out(s, flap * k * sin(phase - lag * i) + bias * (1 if i == 0 else .4)), yaw=-x * sweep * (.6 + .3 * i))
        p.add("Fin_" + s, roll=out(s, .6 * flap * sin(phase - .8)), yaw=-x * sweep * .5)


def trail(p, phase, pitch, yaw=0.0, lift=0.0):
    for i in range(4):
        k = 1 + .25 * i
        p.add("Tail%d" % (i + 1), pitch=pitch * k * sin(phase - .75 * i) + lift, yaw=yaw * k * sin(phase * .5 - .6 * i))
    for s in "LR":
        p.add("Fluke_" + s, pitch=pitch * 1.6 * sin(phase - 3.3), roll=out(s, -pitch * .8 * sin(phase - 3.0)))


def drift(p, phase, amp=8.0, back=0.0):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Whisker1_" + s, pitch=amp * sin(phase + .5 * x) - back * .4, yaw=-x * back)
        p.add("Whisker2_" + s, pitch=amp * 1.4 * sin(phase - .9 + .5 * x), yaw=-x * back * .7)
        p.add("Horn_" + s, pitch=amp * .14 * sin(phase - .6))


def hover(rest, name, T, beats, high, flap, tail_, lean, back, speed, key=1 / 30):
    """beats whole wing cycles per loop, so every loop closes."""
    def fn(t):
        u = t / T
        a = TAU * u
        w = beats * a
        p = Pose()
        calm = name == "Idle"
        p.add("Hips", loc=(.18 * sin(a), 0, high + .4 * sin(w - .9) + .25 * sin(a)), pitch=-lean + 2.2 * cos(w - .9), roll=2.6 * sin(a), yaw=1.6 * sin(a - .7))
        look = pulse(t, 1.6, .6) - pulse(t, 4.2, .6) if calm else 0
        p.add("Head", yaw=9 * look + 1.5 * sin(a), roll=5 * look, pitch=lean * .8 - 2.4 * cos(w - 1.5))
        p.add("Jaw", pitch=-2 - 2 * sin(w) - (12 * pulse(t, 3.0, .35) if calm else 3 if name == "Walk" else 13))
        p.add("Halo", yaw=360 * u, loc=(0, -.02 * lean, .25 * sin(w - 1.8)), pitch=2 * sin(w - 1.4))
        wings(p, flap, .75, back, w, 4 if calm else 2)
        trail(p, w, tail_, 5, -.3 * lean)
        drift(p, w - .6, 8, back * 1.1)
        blink(p, t, *((1.3, 2.4, 4.6) if calm else [T * .6] if name == "Walk" else []), base=12 if name == "Run" else 0)
        return p
    return clip(name, T, fn, True, speed=speed, key=key)


def idle(rest):
    return hover(rest, "Idle", 5.4, 2, 1.5, 15, 5, 0, 0, 0, .1)


def walk(rest):
    return hover(rest, "Walk", 2.6, 2, 1.7, 22, 8, 3, 5, 6.2)


def run(rest):
    return hover(rest, "Run", 1.1, 2, 1.5, 33, 13, 11, 16, 34)


def alert(rest):
    """Wings snap wide, tail coils under and the halo flares."""
    m = rest.motion
    T = .63

    def fn(t):
        p = Pose()
        crouch = pulse(t, .1, .06)
        go = smoothstep((t - .1) / .17) * (1 - .12 * smoothstep((t - .36) / .27))
        shake = go * sin(TAU * 11 * t)
        p.add("Hips", loc=(0, -.5 * go, 1.6 - .7 * crouch + 1.0 * go), pitch=17 * go - 5 * crouch, roll=1.4 * shake)
        p.add("Head", pitch=5 * go - 6 * crouch, yaw=1.8 * shake)
        p.add("Jaw", pitch=-m["roar"] * go)
        p.add("Halo", loc=(0, 0, 1.0 * go - .3 * crouch), yaw=360 * t / T)
        for s in "LR":
            for i, k in enumerate((34, 20, 14)):
                p.add("Wing%d_%s" % (i + 1, s), roll=out(s, k * go - 16 * crouch + 3 * shake))
            p.add("Lid_" + s, pitch=20 * go - 26 * crouch)
            p.add("Fin_" + s, roll=out(s, 20 * go))
        trail(p, TAU * t * 1.5, 3, 0, 9 * go)
        drift(p, TAU * 2 * t, 8, -12 * go)
        return p
    return clip("Alert", T, fn, events=((.24, "Roar"),))


def attack(rest):
    """Rises, then belly-slams with a downbeat of both wings."""
    m = rest.motion
    T = .54

    def fn(t):
        p = Pose()
        up = max(0, hermite([(0, 0), (.13, 1), (.24, 0), (T, 0)], t))
        hit = smoothstep((t - .14) / .1) * (1 - smoothstep((t - .34) / .2))
        jolt = pulse(t, .27, .06)
        p.add("Hips", loc=(0, -.6 * up + 1.5 * hit, 1.6 + 1.5 * up - 1.35 * hit), pitch=14 * up - 10 * hit)
        p.add("Head", pitch=4 * up - 2 * hit)
        p.add("Jaw", pitch=-m["roar"] * (.6 * up + .9 * hit))
        p.add("Halo", loc=(0, 0, .7 * up - .5 * jolt), yaw=360 * t / T)
        for s in "LR":
            for i, k in enumerate((40, 24, 16)):
                p.add("Wing%d_%s" % (i + 1, s), roll=out(s, k * up - k * .7 * hit))
            p.add("Lid_" + s, pitch=-18 * hit + 8 * up)
        trail(p, TAU * t, 2, 0, 7 * up - 10 * hit)
        drift(p, TAU * 2 * t, 8, 14 * hit)
        return p
    return clip("Attack", T, fn, events=((.26, "Impact"),))


CLIPS = [idle, walk, run, alert, attack]
