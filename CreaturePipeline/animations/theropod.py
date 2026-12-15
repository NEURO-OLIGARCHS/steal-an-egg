"""Clip library for the theropod rig family. Every clip is a function of time returning a Pose and reads the
creature's own proportions (leg lengths, ankle positions) and MOTION hints, so it adapts to any body shape.

Clips: Idle, Walk, Run, Alert (roar), Attack (lunge bite). Locomotion clips share one phase so they can be blended.
"""
import math
from animations.library import Pose, leg_ik, keyed_pose, pulse, smoothstep, ease_out, hermite

TAU = math.tau


def _tail(pose, rest, t_phase, amp, lift=0.0, bob=0.0, lag=0.8, bounce_phase=0.0):
    names = ["Tail1", "Tail2", "Tail3", "Tail4", "Tail5"]
    for i, n in enumerate(names):
        yaw = amp * (0.35 + 0.28 * i) * math.sin(t_phase - lag * i)
        pitch = -lift * (1 + 0.15 * i) + bob * math.sin(2 * t_phase - 0.7 * i + bounce_phase)
        pose.add(n, yaw=yaw, pitch=pitch)


TOE_REACH = 2.6  # ankle -> toe tip distance in the rest pose (authoring units)


def _planted_legs(rest, pose, offsets=None):
    """Both feet stay on their rest ground spots (idle / alert / attack)."""
    for s in ("L", "R"):
        a = rest.leg[s]["ankle"]
        of = offsets.get(s, (0.0, 0.0, 0.0, 0.0)) if offsets else (0.0, 0.0, 0.0, 0.0)
        leg_ik(rest, pose, s, -a.y + of[0], a.z + of[1], foot_pitch=of[2], toes_pitch=of[3])


# ---------------------------------------------------------------- Idle
def idle(rest):
    T = 4.0
    m = rest.motion

    def fn(t):
        pose = Pose()
        w = m.get("weight", 1.0)
        breath = math.sin(TAU * t / 2.0)
        sway = math.sin(TAU * t / T)
        pose.add("Hips", loc=(0.1 * sway, 0, 0.04 * breath), roll=1.1 * sway, yaw=1.5 * math.sin(TAU * t / T + 0.6))
        pose.add("Spine", pitch=0.9 * breath, roll=-0.6 * sway)
        pose.add("Chest", pitch=1.7 * breath, yaw=-2.0 * math.sin(TAU * t / T + 0.6))
        pose.add("Neck1", pitch=-0.8 * breath + 1.5 * math.sin(TAU * t / 2.0 + 1.0))
        look = math.sin(TAU * t / T - 0.3)
        pose.add("Neck2", yaw=7 * look, pitch=1.2 * math.sin(TAU * t / 2.0 + 0.4))
        snort = pulse(t, 2.7, 0.16)
        pose.add("Head", yaw=9 * look, pitch=2.0 * math.sin(TAU * t / 2.0 + 0.9) + 6 * snort,
                 roll=2.0 * math.sin(TAU * t / T + 1.2))
        pose.add("Jaw", pitch=-(2.2 + 1.2 * breath) - 9 * snort - 5 * pulse(t, 0.9, 0.2))
        _tail(pose, rest, TAU * t / T, amp=7.5 * w, lift=1.5, bob=0.8, lag=0.75)
        for s, ph in (("L", 0.0), ("R", 0.9)):
            pose.add("Arm_" + s, pitch=3 * math.sin(TAU * t / 2.0 + ph), roll=1.5 * math.sin(TAU * t / T + ph))
            pose.add("Forearm_" + s, pitch=6 * math.sin(TAU * t / 2.0 + ph + 0.8) + 4 * pulse(t, 1.7, 0.2))
            pose.add("Hand_" + s, pitch=5 * math.sin(TAU * t / 2.0 + ph + 1.4))
        tap = pulse(t, 1.0, 0.12) + pulse(t, 1.45, 0.12)
        _planted_legs(rest, pose, {"R": (0, 0, 0, 0), "L": (0, 0, 0, 0)})
        pose.add("Toes_R", pitch=-16 * tap)
        pose.add("Foot_R", pitch=5 * tap)
        return pose
    return dict(name="Idle", duration=T, key_step=2 / 30, loop=True, fn=fn, events=[])


# ---------------------------------------------------------------- Locomotion
def _loco(rest, name, T, S, d, lift, bob, bob_sign, lean, arm, tail_amp, tail_lift, roll, yaw, jaw, head_nod,
          design_speed):
    m = rest.motion

    def fn(t):
        p = (t / T) % 1.0
        pose = Pose()
        bobv = bob_sign * bob * math.cos(2 * TAU * (p - d / 2))
        lean_deg = lean
        pose.add("Hips", loc=(0, 0, bobv), pitch=-lean_deg * 0.45, roll=roll * math.sin(TAU * p + 0.4),
                 yaw=yaw * math.sin(TAU * p))
        pose.add("Spine", pitch=-lean_deg * 0.25, yaw=-yaw * 0.9 * math.sin(TAU * p))
        pose.add("Chest", pitch=-lean_deg * 0.2, yaw=-yaw * 1.0 * math.sin(TAU * p), roll=-roll * 0.6 * math.sin(TAU * p + 0.4))
        counter = lean_deg * 0.95
        nod = head_nod * math.cos(2 * TAU * (p - d / 2))
        pose.add("Neck1", pitch=counter * 0.35 + nod * 0.5)
        pose.add("Neck2", pitch=counter * 0.35 + nod * 0.5, yaw=yaw * 0.6 * math.sin(TAU * p))
        pose.add("Head", pitch=counter * 0.25 + nod, yaw=yaw * 0.5 * math.sin(TAU * p))
        pose.add("Jaw", pitch=-(jaw + 1.5 * math.cos(2 * TAU * (p - d / 2 + 0.1))))
        _tail(pose, rest, TAU * p, amp=tail_amp * m.get("tail_swing", 1.0), lift=tail_lift, bob=1.6, lag=0.85,
              bounce_phase=1.2)
        for s, ph in (("L", 0.0), ("R", 0.5)):
            sw = math.sin(TAU * (p - ph) + math.pi)
            pose.add("Arm_" + s, pitch=arm * sw, roll=2 * sw)
            pose.add("Forearm_" + s, pitch=arm * 0.9 * math.sin(TAU * (p - ph) + math.pi + 0.9) + 8)
            pose.add("Hand_" + s, pitch=arm * 0.5 * math.sin(TAU * (p - ph) + math.pi + 1.5))
        for s, ph in (("L", 0.0), ("R", 0.5)):
            q = (p - ph) % 1.0
            a = rest.leg[s]["ankle"]
            if q < d:
                off = S / 2 - S * (q / d)
                z_lift = 0.0
                u = q / d
                foot_pitch = 14 * (1 - smoothstep(u * 3)) * -1 + 10 * smoothstep((u - 0.7) * 3.3)
                toes = -6 * smoothstep((u - 0.75) * 4)
            else:
                u = (q - d) / (1 - d)
                off = -S / 2 + S * (0.5 - 0.5 * math.cos(math.pi * u ** 1.15))
                z_lift = math.sin(math.pi * u ** 0.9) * lift
                # swing starts from the toe-off pose (+10 / -6) and lands in the heel-strike pose (-14) so the
                # stance/swing boundaries are continuous
                foot_pitch = (10 * (1 - smoothstep(u * 4)) - 34 * math.sin(math.pi * min(1, u * 1.6)) * (1 - u)
                              - 14 * smoothstep((u - 0.55) * 2.2))
                toes = -6 * (1 - smoothstep(u * 5)) + 22 * math.sin(math.pi * u)
            # a toe-down foot rotates its toes below the sole plane; raise the ankle so the toe tips stay on the floor
            toe_dip = TOE_REACH * math.sin(math.radians(max(0.0, -foot_pitch)))
            if q >= d:  # airborne: only the landing approach needs the correction
                toe_dip *= smoothstep((u - 0.6) / 0.4)
            leg_ik(rest, pose, s, -a.y + off, a.z + z_lift + toe_dip, foot_pitch=foot_pitch, toes_pitch=toes)
        return pose
    events = [{"t": 0.0, "name": "StepL"}, {"t": T * 0.5, "name": "StepR"}]
    return dict(name=name, duration=T, key_step=1 / 30, loop=True, fn=fn, events=events, design_speed=design_speed)


def walk(rest):
    m = rest.motion
    T = 1.2
    return _loco(rest, "Walk", T, m["stride_walk"], 0.62, 0.45, m["bob_walk"], +1, 3.0, 8, 6.0, 2.0, 2.5, 4.0,
                 2.5, 1.2, m["design_speed_walk"])


def run(rest):
    m = rest.motion
    T = 0.6
    return _loco(rest, "Run", T, m["stride_run"], 0.42, 1.15, m["bob_run"], -1, m["lean_run"], 16, 9.0, 7.0, 3.5, 5.5,
                 9.0, 3.0, m["design_speed_run"])


# ---------------------------------------------------------------- Alert (roar)
def alert(rest):
    m = rest.motion
    jaw = m["roar_jaw"]

    def fn(t):
        pose = Pose()
        keys = [
            (0.00, {}),
            (0.11, {"Hips": dict(pitch=-4, loc=(0, 0.3, -0.5)), "Spine": dict(pitch=-3), "Chest": dict(pitch=-3),
                    "Neck1": dict(pitch=-5), "Neck2": dict(pitch=-5), "Head": dict(pitch=-8),
                    "Jaw": dict(pitch=-2),
                    "Arm_L": dict(pitch=-12), "Arm_R": dict(pitch=-12),
                    "Forearm_L": dict(pitch=16), "Forearm_R": dict(pitch=16),
                    "Tail1": dict(pitch=-8), "Tail2": dict(pitch=-5), "Tail3": dict(pitch=-4)}),
            (0.30, {"Hips": dict(pitch=8, loc=(0, -0.6, 0.1)), "Spine": dict(pitch=4), "Chest": dict(pitch=6),
                    "Neck1": dict(pitch=6), "Neck2": dict(pitch=6), "Head": dict(pitch=13),
                    "Jaw": dict(pitch=-jaw),
                    "Arm_L": dict(pitch=26, roll=-24), "Arm_R": dict(pitch=26, roll=-24),
                    "Forearm_L": dict(pitch=-10), "Forearm_R": dict(pitch=-10),
                    "Hand_L": dict(pitch=18), "Hand_R": dict(pitch=18),
                    "Tail1": dict(pitch=6), "Tail2": dict(pitch=7), "Tail3": dict(pitch=6), "Tail4": dict(pitch=5)}),
            (0.62, {"Hips": dict(pitch=7, loc=(0, -0.5, 0.0)), "Spine": dict(pitch=3), "Chest": dict(pitch=5),
                    "Neck1": dict(pitch=5), "Neck2": dict(pitch=5), "Head": dict(pitch=11),
                    "Jaw": dict(pitch=-jaw * 0.86),
                    "Arm_L": dict(pitch=24, roll=-22), "Arm_R": dict(pitch=24, roll=-22),
                    "Forearm_L": dict(pitch=-8), "Forearm_R": dict(pitch=-8),
                    "Hand_L": dict(pitch=16), "Hand_R": dict(pitch=16),
                    "Tail1": dict(pitch=5), "Tail2": dict(pitch=5), "Tail3": dict(pitch=5), "Tail4": dict(pitch=4)}),
        ]
        keyed_pose(pose, keys, t)
        shake = smoothstep((t - 0.22) / 0.1) * 1.0
        pose.add("Head", yaw=1.8 * shake * math.sin(TAU * 17 * t), roll=1.4 * shake * math.sin(TAU * 13 * t + 1))
        pose.add("Chest", roll=0.8 * shake * math.sin(TAU * 11 * t))
        _tail(pose, rest, TAU * t * 1.6, amp=5.0, lift=0.0, bob=0.0)
        _planted_legs(rest, pose)
        return pose
    return dict(name="Alert", duration=0.62, key_step=1 / 30, loop=False, fn=fn,
                events=[{"t": 0.26, "name": "Roar"}])


# ---------------------------------------------------------------- Attack (lunge bite)
def attack(rest):
    m = rest.motion
    jaw = m["roar_jaw"]

    def fn(t):
        pose = Pose()
        keys = [
            (0.00, {"Hips": dict(pitch=-3), "Chest": dict(pitch=-2), "Head": dict(pitch=-3),
                    "Tail1": dict(pitch=-4), "Tail2": dict(pitch=-3)}),
            (0.12, {"Hips": dict(pitch=4, loc=(0, -0.7, -0.25)), "Spine": dict(pitch=3), "Chest": dict(pitch=4),
                    "Neck1": dict(pitch=5), "Neck2": dict(pitch=5), "Head": dict(pitch=9),
                    "Jaw": dict(pitch=-jaw * 0.75),
                    "Arm_L": dict(pitch=-10), "Arm_R": dict(pitch=-10),
                    "Tail1": dict(pitch=5), "Tail2": dict(pitch=6), "Tail3": dict(pitch=6)}),
            (0.24, {"Hips": dict(pitch=-9, loc=(0, 1.6, -0.55)), "Spine": dict(pitch=-5), "Chest": dict(pitch=-7),
                    "Neck1": dict(pitch=-8, loc=(0, 0.3, 0)), "Neck2": dict(pitch=-9, loc=(0, 0.3, 0)),
                    "Head": dict(pitch=-12), "Jaw": dict(pitch=-jaw * 1.05),
                    "Arm_L": dict(pitch=30, roll=-10), "Arm_R": dict(pitch=30, roll=-10),
                    "Forearm_L": dict(pitch=-14), "Forearm_R": dict(pitch=-14),
                    "Tail1": dict(pitch=-10), "Tail2": dict(pitch=-8), "Tail3": dict(pitch=-6), "Tail4": dict(pitch=-4)}),
            (0.30, {"Hips": dict(pitch=-8, loc=(0, 1.4, -0.5)), "Spine": dict(pitch=-4), "Chest": dict(pitch=-6),
                    "Neck1": dict(pitch=-7, loc=(0, 0.3, 0)), "Neck2": dict(pitch=-8, loc=(0, 0.3, 0)),
                    "Head": dict(pitch=-11), "Jaw": dict(pitch=0),
                    "Arm_L": dict(pitch=28, roll=-8), "Arm_R": dict(pitch=28, roll=-8),
                    "Tail1": dict(pitch=-8), "Tail2": dict(pitch=-6), "Tail3": dict(pitch=-5)}),
            (0.54, {"Hips": dict(pitch=-3, loc=(0, 0.2, -0.1)), "Chest": dict(pitch=-2), "Head": dict(pitch=-2),
                    "Jaw": dict(pitch=-4), "Tail1": dict(pitch=-3), "Tail2": dict(pitch=-2)}),
        ]
        keyed_pose(pose, keys, t)
        shake = pulse(t, 0.34, 0.07)
        pose.add("Head", yaw=11 * shake * math.sin(TAU * 7 * (t - 0.28)), roll=5 * shake)
        pose.add("Neck2", yaw=5 * shake * math.sin(TAU * 7 * (t - 0.28)))
        step = smoothstep((t - 0.1) / 0.14) * (1 - smoothstep((t - 0.34) / 0.2))
        lift = math.sin(math.pi * smoothstep((t - 0.08) / 0.2)) * 0.6
        _planted_legs(rest, pose, {"L": (1.3 * step, lift, 0, 0), "R": (0.25 * step, 0, 0, 0)})
        return pose
    return dict(name="Attack", duration=0.54, key_step=1 / 30, loop=False, fn=fn,
                events=[{"t": 0.26, "name": "Impact"}, {"t": 0.2, "name": "StepL"}])


CLIPS = [idle, walk, run, alert, attack]
