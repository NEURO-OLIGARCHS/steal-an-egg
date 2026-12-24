"""Shared pieces for guardian clips: spatial leg IK, gait timing, blinks and one-shot envelopes.
Side conventions: s is "L" (+x) or "R"; out(s, a) returns the roll that swings a hanging limb outward."""
import math
from mathutils import Matrix, Vector
from animations.library import Pose, hermite, keyed_pose, pulse, smoothstep

TAU = math.tau
sin, cos = math.sin, math.cos


def out(s, a):
    return -a if s == "L" else a


def angles(m):
    e = m.to_euler("XYZ")
    return dict(pitch=-math.degrees(e.x), roll=math.degrees(e.y), yaw=math.degrees(e.z))


def basis(a, pole):
    a = a.normalized()
    p = (pole - a * pole.dot(a)).normalized()
    return Matrix((a, p, a.cross(p))).transposed()


def reach(rest, pose, names, delta=(0, 0, 0), tilt=0.0):
    """Two-bone IK in space. names = (top, mid, foot); the foot goes to rest + delta (x, forward, up) and keeps its
    world orientation apart from tilt (positive raises the toes). The knee keeps its rest bending direction."""
    top, mid, foot = (rest.h[n] for n in names)
    A = rest.skel.world(pose.matrices())
    parent = A[rest.skel.parent[names[0]]]
    goal = parent.inverted() @ (foot + Vector((delta[0], -delta[1], delta[2])))
    a0, b0 = mid - top, foot - mid
    L1, L2 = a0.length, b0.length
    d = goal - top
    n = max(abs(L1 - L2) + .03, min(L1 + L2 - .01, d.length))
    d.normalize()
    pole0 = a0 - (foot - top).normalized() * a0.dot((foot - top).normalized())
    if pole0.length < 1e-3:
        pole0 = Vector((0, -1, 0))
    pole = pole0 - d * pole0.dot(d)
    c = max(-1, min(1, (L1 * L1 + n * n - L2 * L2) / (2 * L1 * n)))
    a1 = (d * c + pole.normalized() * math.sqrt(1 - c * c)) * L1
    b1 = d * n - a1
    R1 = basis(a1, pole) @ basis(a0, pole0).transposed()
    R2 = R1.transposed() @ (basis(b1, pole) @ basis(b0, pole0).transposed())
    world = parent.to_3x3() @ R1 @ R2
    R3 = world.inverted() @ Matrix.Rotation(math.radians(-tilt), 3, "X")
    for name, m in zip(names, (R1, R2, R3)):
        pose.add(name, **angles(m))


def step(u, duty, stride, height, roll=1.0):
    """Offset (forward, up, tilt) at cycle position u: linear stance, eased swing."""
    if u < duty:
        q = u / duty
        return stride * (.5 - q), 0, roll * (-12 * smoothstep((q - .78) / .22) + 8 * (1 - smoothstep(q / .14)))
    q = (u - duty) / (1 - duty)
    f = stride * (-.5 + smoothstep(q) + .1 * sin(TAU * q) * (1 - q))
    return f, height * sin(math.pi * q ** .85), roll * (-12 * (1 - q) ** 2 - 22 * sin(math.pi * q) * (1 - q) + 8 * smoothstep((q - .6) / .4))


def tread(rest, pose, names, u, duty, stride, height, toe=1.5, heel=1.0, roll=1.0, side=0):
    f, z, tilt = step(u % 1, duty, stride, height, roll)
    reach(rest, pose, names, (side, f, z + (toe if tilt < 0 else heel) * abs(sin(math.radians(tilt)))), tilt)


def blink(pose, t, *times, base=0.0, depth=60):
    shut = max([pulse(t, x, .055) for x in times] or [0])
    for s in "LR":
        pose.add("Lid_" + s, pitch=-base - (depth - base) * shut)


def wave(pose, stem, count, phase, yaw=0.0, pitch=0.0, lag=.7, lift=0.0, grow=.2):
    for i in range(count):
        k = 1 + grow * i
        pose.add(stem + str(i + 1), yaw=yaw * k * sin(phase - lag * i), pitch=pitch * k * cos(phase - lag * i) + lift)


def spin(pose, bone, turns, axis="roll"):
    pose.add(bone, **{axis: 360 * turns})


def clip(name, duration, fn, loop=False, events=(), speed=0, key=1 / 30):
    return dict(name=name, duration=duration, key_step=key, loop=loop, fn=fn, events=[dict(t=t, name=n) for t, n in events], design_speed=speed)


def pace(m, stride, duty, duration):
    """In-game studs per second at which planted feet do not slide."""
    return stride * m["scale"] / (duty * duration)
