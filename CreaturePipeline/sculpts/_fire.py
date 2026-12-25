"""Helpers shared by the fire dragon, fire horse and phoenix."""
import numpy as np
from generators.sculpt import cells, mix, noise, ramp, rgb, seeds_on, spline, step

_seeds = {}


def warp(p, k, scale=1.1):
    return p + k * np.stack([noise(p, scale, i) for i in range(3)], -1)


def field(p, spacing, tag, wobble=.08):
    """Cell field cached per tag: border distance, tone -1..1 and centre distance. Seeds come from the first texels seen."""
    if tag not in _seeds:
        _seeds[tag] = seeds_on(p[::max(1, len(p) // 15000)], spacing, 4)
    e, i, near = cells(warp(p, wobble), _seeds[tag])
    return e, np.random.default_rng(3).uniform(-1, 1, 1000)[i % 1000], near


class Curve:
    """Arc length lookup along a smooth guide line."""

    def __init__(self, points, per=14):
        self.q = np.array(spline(points, per))
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.q, axis=0), axis=1))])

    def at(self, t):
        return np.array([np.interp(t * self.s[-1], self.s, self.q[:, i]) for i in range(3)])

    def near(self, p):
        """Arc length and offset from the closest place on the line."""
        a, b = self.q[:-1], self.q[1:]
        d = b - a
        best, arc, off = np.full(len(p), 1e9), np.zeros(len(p)), np.zeros((len(p), 3))
        for i in range(len(a)):
            u = np.clip(((p - a[i]) @ d[i]) / (d[i] @ d[i]), 0, 1)
            o = p - a[i] - u[:, None] * d[i]
            r = (o * o).sum(1)
            k = r < best
            best[k], arc[k], off[k] = r[k], (self.s[i] + u * np.linalg.norm(d[i]))[k], o[k]
        return arc, off


def eye(p, c, r, look, iris, pupil=15, slit=None, glint=(.25, .8, .55)):
    """Painted eyeball, mirrored in x. iris = ramp stops in degrees from the gaze."""
    q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], -1)
    d = (q - np.array(c)) / r
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    look = np.array(look, float)
    look /= np.linalg.norm(look)
    a = np.degrees(np.arccos(np.clip(d @ look, -1, 1)))
    col = ramp(iris, a)
    if slit:
        side = np.cross(look, (0, 0, 1))
        side /= np.linalg.norm(side)
        up = np.cross(side, look)
        x, y = np.degrees(d @ side), np.degrees(d @ up)
        e = np.sqrt((x / slit[0]) ** 2 + (y / slit[1]) ** 2)
        col = mix(col, rgb("1c0806"), step(1.15, .85, e) * (a < 70))
    g = np.array(glint, float)
    g /= np.linalg.norm(g)
    s = np.degrees(np.arccos(np.clip(d @ g, -1, 1)))
    return mix(col, rgb("ffffff"), step(11, 8, s))


def enlarge(s, start, centre, k):
    """Scale every piece added since start around centre."""
    from mathutils import Vector
    c = Vector(centre)
    for i in range(start, len(s.pieces)):
        a, vs, fs, t, skin = s.pieces[i]
        s.pieces[i] = (a, [c + (v - c) * k for v in vs], fs, t, skin)
