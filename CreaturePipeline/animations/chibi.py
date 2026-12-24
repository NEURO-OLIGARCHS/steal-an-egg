"""Clips for the chibi family. MOTION["gait"] picks the personality: "hop" (plush, both feet together),
"tick" (clockwork, ratcheted sway) or "heavy" (yeti, long arms and a rolling stomp)."""
from animations.kit import *

LEG = ("Thigh_%s", "Shin_%s", "Foot_%s")


def leg(s):
    return [n % s for n in LEG]


def tock(x, hard=5):
    return math.tanh(hard * sin(x)) / math.tanh(hard)


def spins(p, t, T, n=1):  # p.spin is off for creatures without wheels
    """Whole turns per clip keep loops seamless."""
    p.add("SpinA", roll=360 * n * t / T)
    p.add("SpinB", roll=360 * n * t / T)


def arms(p, swing=0.0, spread=0.0, bend=0.0, phase=0.0, curl=0.0):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Arm_" + s, pitch=swing * x * sin(phase), roll=out(s, spread))
        p.add("Forearm_" + s, pitch=bend + swing * .5 * x * sin(phase - .6))
        p.add("Hand_" + s, pitch=curl + swing * .35 * x * sin(phase - 1.1))


def ears(p, pitch=0.0, spread=0.0, lag=0.0, twist=0.0):
    for s, x in (("L", 1), ("R", -1)):
        p.add("Ear1_" + s, pitch=pitch + twist * x, roll=out(s, -spread))
        p.add("Ear2_" + s, pitch=lag - twist * x, roll=out(s, -spread * .6))


def idle(rest):
    m = rest.motion
    g = m["gait"]
    T = 4.8

    def fn(t):
        p = Pose()
        a = TAU * t / T
        b = sin(2 * a)
        sway = tock(2 * a, 4) if g == "tick" else sin(a)
        p.add("Hips", loc=(.12 * sway, 0, -.1 + .07 * b), roll=1.6 * sway)
        p.add("Chest", pitch=1.6 * b, roll=-1.2 * sway, loc=(0, 0, .04 * b))
        look = pulse(t, 1.4, .5) - pulse(t, 3.5, .5)
        p.add("Neck1", roll=2.2 * sway if g == "tick" else 0)
        p.add("Neck2", roll=2.2 * sway if g == "tick" else 0)
        p.add("Head", yaw=13 * look, roll=(4.5 if g == "tick" else 2.6) * sin(a - .6) + 4 * look, pitch=1.6 * sin(2 * a - .8))
        p.add("Jaw", pitch=-1.5 - 1.5 * b - 8 * pulse(t, 2.5, .3))
        p.add("Crest", roll=3 * sin(2 * a - 1.2), pitch=2 * sin(2 * a - 1))
        flick = pulse(t, 1, .09) + pulse(t, 1.25, .09)
        ears(p, 2 * b, 2 * sin(2 * a - .7), 5 * sin(2 * a - 1.2))
        p.add("Ear1_L", pitch=-13 * flick)
        p.add("Ear2_L", pitch=-16 * pulse(t, 1.1, .1))
        arms(p, 0, 2 + 2 * b, 5 + 3 * b)
        wave_ = pulse(t, 2.6, .5)
        if g == "hop":
            p.add("Arm_R", roll=out("R", 62 * wave_), pitch=25 * wave_)
            p.add("Forearm_R", roll=out("R", (28 + 22 * sin(TAU * 2.4 * t)) * wave_))
        elif g == "heavy":
            p.add("Arm_L", pitch=74 * wave_, roll=14 * wave_)
            p.add("Forearm_L", pitch=(52 + 9 * sin(TAU * 3.5 * t)) * wave_)
        p.add("Back", pitch=1.5 * sin(2 * a - .9), roll=1.2 * sin(a - .6))
        p.add("Charm", pitch=2 * sin(2 * a - .5), roll=3 * sin(a - .9))
        p.add("Tail1", yaw=14 * sin(4 * a) * (.3 + pulse(t, 3.3, .6)))
        spins(p, t, T, 2)
        blink(p, t, 1.2, 2.2, 3.9)
        for s in "LR":
            tap = pulse(t, 3.0, .12) + pulse(t, 3.35, .12) if s == "R" else 0
            reach(rest, p, leg(s), (0, 0, m["toe"] * .2 * tap), 11 * tap)
        return p
    return clip("Idle", T, fn, True, key=.1)


def hop(rest, name, T, stride, duty, height, lean, power):
    """Rabbit hops: both feet stay planted for the stance, then the whole toy is airborne."""
    m = rest.motion

    def fn(t):
        u = (t / T) % 1
        a = TAU * u
        air = sin(math.pi * (u - duty) / (1 - duty)) if u > duty else 0
        land = math.exp(-(min(u, 1 - u) / .1) ** 2)
        push = pulse(u, duty - .06, .1)
        z = height * air - .45 * power * land - .3 * power * push
        p = Pose()
        p.add("Hips", loc=(0, .1 * sin(a), z), pitch=-lean + 5 * power * air - 4 * power * land)
        p.add("Chest", pitch=-3 * power * land + 2.5 * air, loc=(0, 0, -.1 * land))
        p.add("Head", pitch=lean * .8 - 5 * power * land + 5 * air, roll=2.5 * sin(a), loc=(0, 0, .16 * air - .14 * land))
        p.add("Jaw", pitch=-3 - 9 * air * power)
        late = sin(a - 1.4)
        ears(p, -12 * power * late, 9 * power * (land - air), -15 * power * sin(a - 2.1))
        p.add("Crest", pitch=-7 * power * late)
        for s in "LR":
            p.add("Arm_" + s, roll=out(s, 14 + 34 * air * power - 8 * land), pitch=10 * push - 12 * air)
            p.add("Forearm_" + s, pitch=16 + 10 * land, roll=out(s, 14 * air))
            p.add("Hand_" + s, roll=out(s, 14 * late))
        p.add("Back", pitch=9 * power * late, loc=(0, 0, .1 * air))
        p.add("Charm", pitch=14 * power * air - 5 * land)
        p.add("Tail1", pitch=-12 * late)
        spins(p, t, T)
        blink(p, t, base=9 if name == "Run" else 0)
        for s in "LR":
            tread(rest, p, leg(s), u + (.03 if s == "R" else 0), duty, stride, height * 1.05, m["toe"], m["heel"], .8)
        return p
    return clip(name, T, fn, True, ((0, "StepL"), (T * .02, "StepR")), pace(m, stride, duty, T))


def stride(rest, name, T, S, duty, height, lean, power):
    m = rest.motion
    g = m["gait"]
    tick = g == "tick"

    def fn(t):
        u = t / T
        a = TAU * u
        p = Pose()
        sway = tock(a + .5, 2.2) if tick else sin(a + .5)
        bob = cos(2 * a - 1.0)
        p.add("Hips", loc=(-.24 * sway, 0, -.24 * power + .12 * power * bob), roll=(4.5 if tick else 3.4) * sway, yaw=4 * cos(a), pitch=-lean * .5)
        p.add("Chest", roll=-(5 if tick else 3) * sway, yaw=-8 * cos(a), pitch=-lean * .4 + 1.5 * bob)
        if tick:
            for n in ("Neck1", "Neck2"):
                p.add(n, roll=-3.5 * sway, pitch=2.5 * sin(2 * a - .9), loc=(0, 0, .08 * bob))
        p.add("Head", roll=-(3 if tick else 1.5) * sway, yaw=3 * cos(a), pitch=lean * .7 + 2.5 * sin(2 * a - .8), loc=(0, 0, .05 * sin(2 * a - 1.4)))
        p.add("Jaw", pitch=-(3 if name == "Walk" else 13) - 2 * sin(2 * a))
        p.add("Crest", roll=5 * sin(a - .7), pitch=4 * sin(2 * a - 1.6))
        ears(p, -7 * power * sin(2 * a - 1.5), 2.5 * sin(2 * a - .8), -10 * power * sin(2 * a - 2.3), 4 * sin(a - .9))
        reachy = 24 if g == "heavy" else 30
        arms(p, -reachy * power, 6 + 3 * power, 12 + 10 * (power - 1), a + math.pi / 2)
        p.add("Back", pitch=-3 - 6 * (power - 1) + 4 * sin(2 * a - 1.2), roll=3 * sin(a - .8))
        p.add("Charm", roll=6 * sin(a - .9), pitch=5 * sin(2 * a - .9))
        p.add("Tail1", yaw=16 * sin(2 * a))
        spins(p, t, T)
        blink(p, t, *([T * .5] if name == "Walk" else []), base=0 if name == "Walk" else 14)
        for s, ph in (("L", 0), ("R", .5)):
            tread(rest, p, leg(s), u - ph, duty, S, height, m["toe"], m["heel"])
        return p
    return clip(name, T, fn, True, ((0, "StepL"), (T / 2, "StepR")), pace(m, S, duty, T))


def walk(rest):
    m = rest.motion
    if m["gait"] == "hop":
        return hop(rest, "Walk", m["time_walk"], m["stride_walk"], .5, m["lift"], 1, 1)
    return stride(rest, "Walk", m["time_walk"], m["stride_walk"], .6, m["lift"], 2, 1)


def run(rest):
    m = rest.motion
    if m["gait"] == "hop":
        return hop(rest, "Run", m["time_run"], m["stride_run"], .36, m["lift"] * 1.6, 11, 1.35)
    return stride(rest, "Run", m["time_run"], m["stride_run"], .4, m["lift"] * 1.45, 13, 1.35)


def alert(rest):
    """Startled spring: crouch, pop up, arms and ears thrown wide."""
    m = rest.motion
    g = m["gait"]
    T = .63

    def fn(t):
        p = Pose()
        crouch = pulse(t, .1, .06)
        go = smoothstep((t - .1) / .16)
        hold = 1 - .18 * smoothstep((t - .34) / .29)
        k = go * hold
        jump = max(0, sin(math.pi * (t - .12) / .3)) if .12 < t < .42 and g != "heavy" else 0
        shake = go * sin(TAU * 11 * t)
        p.add("Hips", loc=(0, -.2 * k, -.55 * crouch + .9 * jump + .1 * k - .12), pitch=-5 * crouch + 5 * k)
        p.add("Chest", pitch=-7 * crouch + 9 * k, roll=1.2 * shake)
        stretch = m.get("neck", 0)
        for n in ("Neck1", "Neck2"):
            p.add(n, loc=(0, 0, stretch * (k + .25 * pulse(t, .27, .05)) - .2 * stretch * crouch), pitch=2 * k)
        p.add("Head", pitch=-8 * crouch + (11 if g == "heavy" else 7) * k, yaw=2.4 * shake, loc=(0, 0, .25 * k))
        p.add("Jaw", pitch=-m["roar"] * k)
        p.add("Crest", pitch=9 * crouch - 8 * k, roll=4 * shake)
        ears(p, -16 * crouch + 7 * k, 15 * k - 9 * crouch, 12 * k + 6 * shake)
        raise_ = m.get("raise_") or (118 if g == "hop" else 84 if g == "tick" else 104)
        for s in "LR":
            p.add("Arm_" + s, roll=out(s, raise_ * k - 8 * crouch), pitch=14 * k)
            p.add("Forearm_" + s, pitch=20 * k + 24 * crouch, roll=out(s, 22 * k))
            p.add("Hand_" + s, roll=out(s, 14 * k + 9 * shake))
            p.add("Lid_" + s, pitch=24 * k - 28 * crouch)
        p.add("Back", pitch=-15 * k)
        p.add("Charm", pitch=16 * jump, roll=5 * shake)
        spins(p, t, T, 1)
        for s in "LR":
            reach(rest, p, leg(s), (.12 * k if s == "L" else -.12 * k, 0, jump * .95), -14 * jump)
        return p
    return clip("Alert", T, fn, events=((.24, "Roar"),))


def attack(rest):
    """Leap and a two-handed overhead slam. Clockwork dolls add a spring-neck headbutt."""
    m = rest.motion
    g = m["gait"]
    T = .54

    def fn(t):
        p = Pose()
        up = hermite([(0, 0), (.13, 1), (.25, 0), (T, 0)], t)
        up = max(0, up)
        hit = smoothstep((t - .13) / .11) * (1 - smoothstep((t - .34) / .2))
        jolt = pulse(t, .27, .06)
        p.add("Hips", loc=(0, -.45 * up + .95 * hit, .75 * up - .75 * hit), pitch=9 * up - 11 * hit)
        p.add("Chest", pitch=12 * up - 17 * hit)
        neck = m.get("neck", 0)
        for n in ("Neck1", "Neck2"):
            p.add(n, loc=(0, neck * 1.1 * hit, neck * (.35 * up - .1 * hit)), pitch=6 * up - 9 * hit)
        p.add("Head", pitch=10 * up - 8 * hit)
        p.add("Jaw", pitch=-m["roar"] * (.7 * up + .85 * hit))
        p.add("Crest", pitch=-12 * up + 16 * jolt)
        ears(p, 14 * up - 22 * hit, 9 * up, 18 * up - 20 * jolt)
        high = m.get("slam", 158)
        arm = hermite([(0, 0), (.13, high), (.25, 62), (.34, 58), (T, 0)], t)
        for s in "LR":
            p.add("Arm_" + s, pitch=arm, roll=out(s, 10 * up - 5 * hit))
            p.add("Forearm_" + s, pitch=-16 * up + 12 * hit)
            p.add("Hand_" + s, pitch=-18 * hit)
            p.add("Lid_" + s, pitch=-20 * hit + 8 * up)
        p.add("Back", pitch=-10 * up + 22 * jolt)
        p.add("Charm", pitch=20 * up - 12 * jolt)
        spins(p, t, T, 1)
        f = hermite([(0, 0), (.25, .55), (.36, .55), (T, 0)], t)
        for s in "LR":
            reach(rest, p, leg(s), (0, f, .8 * up), -16 * up)
        return p
    return clip("Attack", T, fn, events=((.26, "Impact"),))


CLIPS = [idle, walk, run, alert, attack]
