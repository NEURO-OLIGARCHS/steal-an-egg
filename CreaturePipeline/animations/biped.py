"""Clip library for the biped rig family (upright stocky walkers). Same clip names and conventions as the theropod
library: Idle, Walk, Run, Alert (event Roar), Attack (event Impact). MOTION hints: design_speed_*, stride_*, bob_*,
lean_run, roar_jaw, weight, toe_reach (ankle -> toe tip), foot_flex (0..1 scales foot rolling), crest_bounce."""
import math
from animations.library import Pose, leg_ik, keyed_pose, pulse, smoothstep
from animations.theropod import _planted_legs

TAU = math.tau


def _tail(pose, phase, amp, lift=0.0):
    for i, n in enumerate(("Tail1", "Tail2")):
        pose.add(n, yaw=amp * (0.5 + 0.5 * i) * math.sin(phase - 0.8 * i), pitch=-lift + 1.2 * math.sin(2 * phase - i))


def _legs(rest, pose, p, S, d, lift):
    m = rest.motion
    reach = m.get("toe_reach", 2.6)
    flex = m.get("foot_flex", 1.0)
    for s, ph in (("L", 0.0), ("R", 0.5)):
        q = (p - ph) % 1.0
        a = rest.leg[s]["ankle"]
        if q < d:
            u = q / d
            off = S / 2 - S * u
            z_lift = 0.0
            foot_pitch = flex * (-14 * (1 - smoothstep(u * 3)) + 10 * smoothstep((u - 0.7) * 3.3))
            toes = flex * -6 * smoothstep((u - 0.75) * 4)
        else:
            u = (q - d) / (1 - d)
            off = -S / 2 + S * (0.5 - 0.5 * math.cos(math.pi * u ** 1.15))
            z_lift = math.sin(math.pi * u ** 0.9) * lift
            foot_pitch = flex * (10 * (1 - smoothstep(u * 4)) - 34 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u)
                                 - 14 * smoothstep((u - 0.55) * 2.2))
            toes = flex * (-6 * (1 - smoothstep(u * 5)) + 22 * math.sin(math.pi * u))
        dip = reach * math.sin(math.radians(max(0.0, -foot_pitch)))
        if q >= d:
            dip *= smoothstep((u - 0.6) / 0.4)
        leg_ik(rest, pose, s, -a.y + off, a.z + z_lift + dip, foot_pitch=foot_pitch, toes_pitch=toes)


def idle(rest):
    T = 4.0
    m = rest.motion
    cb = m.get("crest_bounce", 1.0)

    def fn(t):
        pose = Pose()
        breath = math.sin(TAU * t / 2.0)
        sway = math.sin(TAU * t / T)
        pose.add("Hips", loc=(0.12 * sway, 0, 0.05 * breath), roll=1.4 * sway, yaw=1.2 * math.sin(TAU * t / T + 0.6))
        pose.add("Spine", pitch=0.8 * breath, roll=-0.9 * sway)
        pose.add("Chest", pitch=1.5 * breath, yaw=-1.8 * math.sin(TAU * t / T + 0.6))
        pose.add("Neck", pitch=-0.8 * breath)
        look = math.sin(TAU * t / T - 0.3)
        blink = pulse(t, 1.2, 0.05) + pulse(t, 3.1, 0.05)
        pose.add("Head", yaw=11 * look, pitch=2.0 * math.sin(TAU * t / 2.0 + 0.9) + 3 * pulse(t, 2.7, 0.2),
                 roll=2.5 * math.sin(TAU * t / T + 1.2))
        pose.add("Crest", pitch=cb * (2.2 * math.sin(TAU * t / 2.0 - 0.9) - 2 * blink), roll=cb * 2.6 * math.sin(TAU * t / T - 0.7))
        pose.add("Jaw", pitch=-(2.0 + 1.0 * breath) - 6 * pulse(t, 2.7, 0.18) - 4 * pulse(t, 0.9, 0.2))
        _tail(pose, TAU * t / T, 9.0 * m.get("weight", 1.0), lift=1.0)
        for s, ph in (("L", 0.0), ("R", 0.9)):
            pose.add("Arm_" + s, pitch=3.5 * math.sin(TAU * t / 2.0 + ph), roll=1.8 * math.sin(TAU * t / T + ph))
            pose.add("Forearm_" + s, pitch=6 * math.sin(TAU * t / 2.0 + ph + 0.8) + 5 * pulse(t, 1.7, 0.2))
            pose.add("Hand_" + s, pitch=5 * math.sin(TAU * t / 2.0 + ph + 1.4))
        tap = pulse(t, 1.0, 0.12) + pulse(t, 1.45, 0.12)
        _planted_legs(rest, pose)
        pose.add("Toes_R", pitch=-14 * tap * m.get("foot_flex", 1.0))
        pose.add("Foot_R", pitch=5 * tap * m.get("foot_flex", 1.0))
        return pose
    return dict(name="Idle", duration=T, key_step=2 / 30, loop=True, fn=fn, events=[])


def _loco(rest, name, T, S, d, lift, bob, bob_sign, lean, arm, roll, yaw, jaw, design_speed):
    m = rest.motion
    cb = m.get("crest_bounce", 1.0)

    def fn(t):
        p = (t / T) % 1.0
        pose = Pose()
        step = 2 * TAU * (p - d / 2)
        pose.add("Hips", loc=(0, 0, bob_sign * bob * math.cos(step)), pitch=-lean * 0.5,
                 roll=roll * math.sin(TAU * p + 0.4), yaw=yaw * math.sin(TAU * p))
        pose.add("Spine", pitch=-lean * 0.2, yaw=-yaw * 0.9 * math.sin(TAU * p), roll=-roll * 0.6 * math.sin(TAU * p + 0.4))
        pose.add("Chest", pitch=-lean * 0.15, yaw=-yaw * 0.7 * math.sin(TAU * p))
        counter = lean * 0.8
        pose.add("Neck", pitch=counter * 0.5)
        pose.add("Head", pitch=counter * 0.5 + 1.8 * math.cos(step), yaw=yaw * 0.5 * math.sin(TAU * p))
        pose.add("Jaw", pitch=-(jaw + 1.5 * math.cos(step + 0.4)))
        # the cap lags the body bob, then flops over the beat
        pose.add("Crest", pitch=cb * (-lean * 0.3 + 5.5 * (1 + 0.4 * bob_sign) * math.sin(step - 1.1)),
                 roll=cb * 4.0 * math.sin(TAU * p - 0.9))
        _tail(pose, TAU * p, 7.0, lift=lean * 0.25)
        for s, ph in (("L", 0.0), ("R", 0.5)):
            sw = math.sin(TAU * (p - ph) + math.pi)
            pose.add("Arm_" + s, pitch=arm * sw, roll=2.5 * sw)
            pose.add("Forearm_" + s, pitch=arm * 0.8 * math.sin(TAU * (p - ph) + math.pi + 0.9) + 10)
            pose.add("Hand_" + s, pitch=arm * 0.4 * math.sin(TAU * (p - ph) + math.pi + 1.5))
        _legs(rest, pose, p, S, d, lift)
        return pose
    events = [{"t": 0.0, "name": "StepL"}, {"t": T * 0.5, "name": "StepR"}]
    return dict(name=name, duration=T, key_step=1 / 30, loop=True, fn=fn, events=events, design_speed=design_speed)


def walk(rest):
    m = rest.motion
    return _loco(rest, "Walk", 1.3, m["stride_walk"], 0.62, 0.55, m["bob_walk"], +1, 1.5, 10, 4.0, 3.5, 2.5,
                 m["design_speed_walk"])


def run(rest):
    m = rest.motion
    return _loco(rest, "Run", 0.64, m["stride_run"], 0.42, 1.3, m["bob_run"], -1, m["lean_run"], 20, 5.5, 5.0, 9.0,
                 m["design_speed_run"])


def alert(rest):
    m = rest.motion
    jaw = m["roar_jaw"]

    def fn(t):
        pose = Pose()
        keys = [
            (0.00, {}),
            (0.11, {"Hips": dict(pitch=-4, loc=(0, 0.2, -0.6)), "Spine": dict(pitch=-4), "Chest": dict(pitch=-5),
                    "Neck": dict(pitch=-4), "Head": dict(pitch=-7), "Crest": dict(pitch=14), "Jaw": dict(pitch=-3),
                    "Arm_L": dict(pitch=-10, roll=-6), "Arm_R": dict(pitch=-10, roll=-6),
                    "Forearm_L": dict(pitch=24), "Forearm_R": dict(pitch=24)}),
            (0.30, {"Hips": dict(pitch=7, loc=(0, -0.5, 0.2)), "Spine": dict(pitch=6), "Chest": dict(pitch=10),
                    "Neck": dict(pitch=5), "Head": dict(pitch=10), "Crest": dict(pitch=-18), "Jaw": dict(pitch=-jaw),
                    "Arm_L": dict(pitch=18, roll=-58), "Arm_R": dict(pitch=18, roll=-58),
                    "Forearm_L": dict(pitch=-8, roll=-10), "Forearm_R": dict(pitch=-8, roll=-10),
                    "Hand_L": dict(pitch=14), "Hand_R": dict(pitch=14)}),
            (0.62, {"Hips": dict(pitch=6, loc=(0, -0.4, 0.1)), "Spine": dict(pitch=5), "Chest": dict(pitch=8),
                    "Neck": dict(pitch=4), "Head": dict(pitch=8), "Crest": dict(pitch=-10), "Jaw": dict(pitch=-jaw * 0.85),
                    "Arm_L": dict(pitch=16, roll=-52), "Arm_R": dict(pitch=16, roll=-52),
                    "Forearm_L": dict(pitch=-6, roll=-8), "Forearm_R": dict(pitch=-6, roll=-8),
                    "Hand_L": dict(pitch=12), "Hand_R": dict(pitch=12)}),
        ]
        keyed_pose(pose, keys, t)
        shake = smoothstep((t - 0.22) / 0.1)
        pose.add("Crest", roll=5 * shake * math.sin(TAU * 12 * t), pitch=3 * shake * math.sin(TAU * 9 * t + 1))
        pose.add("Head", yaw=1.6 * shake * math.sin(TAU * 17 * t))
        pose.add("Chest", roll=1.0 * shake * math.sin(TAU * 11 * t))
        _tail(pose, TAU * t * 1.6, 6.0)
        _planted_legs(rest, pose)
        return pose
    return dict(name="Alert", duration=0.62, key_step=1 / 30, loop=False, fn=fn, events=[{"t": 0.26, "name": "Roar"}])


def attack(rest):
    """Two-fisted ground slam: rear back, drop the weight forward, fists hit the floor on the Impact event."""
    m = rest.motion
    jaw = m["roar_jaw"]

    def fn(t):
        pose = Pose()
        keys = [
            (0.00, {"Hips": dict(pitch=-2), "Chest": dict(pitch=-1)}),
            (0.13, {"Hips": dict(pitch=6, loc=(0, -0.8, -0.3)), "Spine": dict(pitch=5), "Chest": dict(pitch=9),
                    "Neck": dict(pitch=4), "Head": dict(pitch=8), "Crest": dict(pitch=-14), "Jaw": dict(pitch=-jaw * 0.6),
                    "Arm_L": dict(pitch=150, roll=-12), "Arm_R": dict(pitch=150, roll=-12),
                    "Forearm_L": dict(pitch=-24), "Forearm_R": dict(pitch=-24)}),
            (0.25, {"Hips": dict(pitch=-10, loc=(0, 1.5, -0.7)), "Spine": dict(pitch=-6), "Chest": dict(pitch=-9),
                    "Neck": dict(pitch=-4), "Head": dict(pitch=-6), "Crest": dict(pitch=20), "Jaw": dict(pitch=-jaw * 1.0),
                    "Arm_L": dict(pitch=62, roll=-4), "Arm_R": dict(pitch=62, roll=-4),
                    "Forearm_L": dict(pitch=-12), "Forearm_R": dict(pitch=-12),
                    "Hand_L": dict(pitch=-24), "Hand_R": dict(pitch=-24)}),
            (0.32, {"Hips": dict(pitch=-9, loc=(0, 1.3, -0.65)), "Spine": dict(pitch=-5), "Chest": dict(pitch=-8),
                    "Neck": dict(pitch=-4), "Head": dict(pitch=-6), "Crest": dict(pitch=10), "Jaw": dict(pitch=-4),
                    "Arm_L": dict(pitch=58), "Arm_R": dict(pitch=58),
                    "Forearm_L": dict(pitch=-10), "Forearm_R": dict(pitch=-10)}),
            (0.54, {"Hips": dict(pitch=-3, loc=(0, 0.2, -0.1)), "Chest": dict(pitch=-2), "Head": dict(pitch=-2),
                    "Jaw": dict(pitch=-3)}),
        ]
        keyed_pose(pose, keys, t)
        hit = pulse(t, 0.3, 0.07)
        pose.add("Crest", roll=7 * hit * math.sin(TAU * 8 * (t - 0.26)))
        pose.add("Chest", roll=2 * hit * math.sin(TAU * 8 * (t - 0.26)))
        _tail(pose, TAU * t * 1.2, 5.0, lift=-2 * hit)
        step = smoothstep((t - 0.1) / 0.14) * (1 - smoothstep((t - 0.34) / 0.2))
        lift = math.sin(math.pi * smoothstep((t - 0.08) / 0.2)) * 0.5
        _planted_legs(rest, pose, {"L": (1.0 * step, lift, 0, 0), "R": (0.8 * step, lift * 0.6, 0, 0)})
        return pose
    return dict(name="Attack", duration=0.54, key_step=1 / 30, loop=False, fn=fn,
                events=[{"t": 0.26, "name": "Impact"}, {"t": 0.2, "name": "StepL"}])


CLIPS = [idle, walk, run, alert, attack]
