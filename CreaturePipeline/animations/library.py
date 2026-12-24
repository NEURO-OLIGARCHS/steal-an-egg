"""Animation toolkit: poses, keyframe curves, planar leg IK and baking into Blender actions.

Pose rotations are applied about the joint in the parent's rotated frame (exactly a Roblox Motor6D Transform).
Rotation convention (degrees): pitch > 0 swings the forward end up (a limb hanging down swings forward, a tail
that extends backward drops), yaw > 0 turns the forward end toward +X, roll rotates about the forward axis.
Location offsets are authoring (x, f, z) studs.
"""
import math, json
from mathutils import Matrix, Vector
from generators.blocks import P, rot_matrix
from rigs import Skeleton, vec_to_euler_pitch

CH = ("pitch", "roll", "yaw", "x", "f", "z")


class Pose:
    def __init__(self):
        self.c = {}

    def add(self, bone, pitch=0.0, roll=0.0, yaw=0.0, loc=(0.0, 0.0, 0.0)):
        v = self.c.setdefault(bone, [0.0] * 6)
        v[0] += pitch; v[1] += roll; v[2] += yaw
        v[3] += loc[0]; v[4] += loc[1]; v[5] += loc[2]
        return self

    def matrices(self):
        out = {}
        for bone, v in self.c.items():
            out[bone] = Matrix.Translation(P(v[3], v[4], v[5])) @ rot_matrix(v[0], v[1], v[2])
        return out


def smoothstep(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def pulse(t, center, width):
    return math.exp(-((t - center) / width) ** 2)


def hermite(keys, t):
    """Smooth curve through (time, value) keys with finite-difference tangents (flat at the ends)."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        if keys[i][0] <= t <= keys[i + 1][0]:
            break
    t0, v0 = keys[i]
    t1, v1 = keys[i + 1]

    def tangent(j):
        if j <= 0 or j >= len(keys) - 1:
            return 0.0
        return (keys[j + 1][1] - keys[j - 1][1]) / (keys[j + 1][0] - keys[j - 1][0])
    h = t1 - t0
    u = (t - t0) / h
    m0, m1 = tangent(i) * h, tangent(i + 1) * h
    u2, u3 = u * u, u * u * u
    return (2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * m1


def keyed_pose(pose, keyposes, t, scale=1.0):
    """keyposes: [(time, {bone: {pitch, roll, yaw, loc:(x,f,z)}})]. Unlisted channels are neutral (0)."""
    names = {}
    for _, bones in keyposes:
        for bone, vals in bones.items():
            names.setdefault(bone, set()).update(vals.keys())
    for bone, chans in names.items():
        kw = {}
        for n in ("pitch", "roll", "yaw"):
            if n in chans:
                kw[n] = hermite([(kt, b.get(bone, {}).get(n, 0.0)) for kt, b in keyposes], t) * scale
        loc = (0.0, 0.0, 0.0)
        if "loc" in chans:
            loc = tuple(hermite([(kt, b.get(bone, {}).get("loc", (0, 0, 0))[i]) for kt, b in keyposes], t) * scale
                        for i in range(3))
        pose.add(bone, loc=loc, **kw)


class Rest:
    """Cached rest measurements the generators need (leg lengths, ankle positions...)."""

    def __init__(self, meta):
        self.h = {n: Vector(p) for n, p in meta["pivots"].items()}
        self.skel = Skeleton([tuple(b) for b in meta["bones"]], meta["pivots"])
        self.motion = meta["motion"]
        self.leg = {}
        for s in ("L", "R"):
            if "Thigh_" + s not in self.h:
                continue
            hip, knee, ankle = self.h["Thigh_" + s], self.h["Shin_" + s], self.h["Foot_" + s]
            self.leg[s] = {
                "hip": hip, "knee": knee, "ankle": ankle,
                "L1": math.hypot(knee.y - hip.y, knee.z - hip.z), "L2": math.hypot(ankle.y - knee.y, ankle.z - knee.z),
                "phi1": vec_to_euler_pitch(-(knee.y - hip.y), knee.z - hip.z),
                "phi2": vec_to_euler_pitch(-(ankle.y - knee.y), ankle.z - knee.z),
            }


def hips_world_pitch(A_hips):
    v = A_hips.to_3x3() @ Vector((0, -1, 0))
    return math.degrees(math.atan2(v.z, -v.y))


def leg_ik(rest, pose, side, target_f, target_z, foot_pitch=0.0, toes_pitch=0.0, knee_bias=1.0):
    """Plane (forward, up) two-bone IK with the knee in front. Writes Thigh/Shin/Foot/Toes pitch into pose.
    target_f / target_z are the desired world ankle position; pose must already hold root/hips motion."""
    leg = rest.leg[side]
    A = rest.skel.world(pose.matrices())
    hipw = A["Thigh_" + side] @ leg["hip"]
    hf, hz = -hipw.y, hipw.z
    df, dz = target_f - hf, target_z - hz
    d = math.hypot(df, dz)
    L1, L2 = leg["L1"], leg["L2"]
    d = max(abs(L1 - L2) + 0.05, min(L1 + L2 - 0.02, d))
    psi = vec_to_euler_pitch(df, dz)
    cosa = max(-1.0, min(1.0, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))
    alpha = math.degrees(math.acos(cosa)) * knee_bias
    phi_t = psi + alpha
    kf = hf + L1 * math.sin(math.radians(phi_t))
    kz = hz - L1 * math.cos(math.radians(phi_t))
    # shin must reach the (clamped) ankle target
    af = hf + (df / math.hypot(df, dz)) * d
    az = hz + (dz / math.hypot(df, dz)) * d
    phi_s = vec_to_euler_pitch(af - kf, az - kz)
    p_h = hips_world_pitch(A["Hips"])
    pt = phi_t - leg["phi1"]
    ps = phi_s - leg["phi2"]
    pose.add("Thigh_" + side, pitch=pt - p_h)
    pose.add("Shin_" + side, pitch=ps - pt)
    pose.add("Foot_" + side, pitch=foot_pitch - ps)
    pose.add("Toes_" + side, pitch=toes_pitch)
    return (af, az)


# ------------------------------------------------------------------ baking
def bake_clip(arm_obj, rest, name, duration, key_step_s, pose_fn, loop, events=None, fps=30):
    """Sample pose_fn(t) every key_step_s seconds and keyframe the armature. Returns clip metadata."""
    import bpy
    scene = bpy.context.scene
    step = max(1, round(key_step_s * fps))
    frames = int(round(duration * fps))
    if loop:
        key_frames = list(range(0, frames, step))
    else:
        key_frames = list(range(0, frames + 1, step))
        if key_frames[-1] != frames:
            key_frames.append(frames)
    anim = arm_obj.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    anim.action = act
    bones = arm_obj.pose.bones
    rest_m = {n: bones[n].bone.matrix_local.copy() for n in rest.skel.names}
    for pb in bones:
        pb.rotation_mode = "QUATERNION"
    prev = {}
    for k in key_frames:
        t = k / fps
        pose = pose_fn(t)
        A = rest.skel.world(pose.matrices())
        for n in rest.skel.names:
            p = rest.skel.parent[n]
            local = rest_m[n].inverted() @ (A[p].inverted() if p else Matrix.Identity(4)) @ A[n] @ rest_m[n]
            loc, quat, _ = local.decompose()
            if n in prev and quat.dot(prev[n]) < 0:
                quat.negate()
            prev[n] = quat.copy()
            pb = bones[n]
            pb.location = loc
            pb.rotation_quaternion = quat
            pb.keyframe_insert("location", frame=k + 1)
            pb.keyframe_insert("rotation_quaternion", frame=k + 1)
    act.frame_range = (1, frames + 1)
    meta = {"name": name, "frames": frames, "fps": fps, "step": step, "loop": loop,
            "events": events or [], "duration": duration}
    act["cp_clip"] = json.dumps(meta)
    return meta
