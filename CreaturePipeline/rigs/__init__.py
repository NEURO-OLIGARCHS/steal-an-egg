"""Rig families. A family fixes the bone topology and the role names the animation library relies on.
Proportions are NOT fixed: every creature supplies its own pivot positions, so one family fits many body shapes.
"""
import importlib, math
from mathutils import Matrix, Vector


def family(name):
    return importlib.import_module("rigs." + name).FAMILY


class Skeleton:
    """Pure-math forward kinematics shared by animation generation and export validation.

    Pivots h are Blender-space joint positions. A pose is {bone: T} where T is the Motor6D-style transform
    (rotation about the joint, then translation) expressed in the parent's rotated frame.
        A_b = A_parent * T(h_b) * T_b * T(-h_b)      (world delta from rest)
    """

    def __init__(self, bones, pivots):
        self.names = [b[0] for b in bones]
        self.parent = {b[0]: b[1] for b in bones}
        self.h = {n: Vector(pivots[n]) for n in self.names}

    def world(self, pose):
        A = {}
        for n in self.names:
            T = pose.get(n)
            local = Matrix.Translation(self.h[n]) @ (T if T is not None else Matrix.Identity(4)) @ Matrix.Translation(-self.h[n])
            p = self.parent[n]
            A[n] = (A[p] @ local) if p else local
        return A

    def point(self, A, bone, rest_point):
        return A[bone] @ Vector(rest_point)


def vec_to_euler_pitch(df, dz):
    """Angle of a (forward, up) direction measured from straight down toward forward (degrees)."""
    return math.degrees(math.atan2(df, -dz))
