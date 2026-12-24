"""Draw the mutation particle sprites as PNG files in tools/Mutations/art.

    python tools/Mutations/Bake.py [--sheet preview.png]

Needs numpy, scipy and Pillow. Every shape is original maths, drawn with the distance
helpers of the roblox-vfx skill. ParticleEmitter accepts an EditableImage but does not
draw it, so the files are uploaded once as Image assets and their IDs live in the
`art` table of src/Content/MutationFX.luau. Upload again only after changing a shape.
"""
import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".claude/skills/roblox-vfx/sim/tex/lib"))
from texcore import fbm, grid, path_sd, polar, rot, smin  # noqa: E402

TAU = math.tau
SS = 3


def cover(sd, m, soft=1.0):
    """Antialiased coverage of a signed distance at supersampled resolution."""
    return np.clip(0.5 - sd * m / 2 / soft, 0, 1)


def halo(sd, width, strength):
    return strength * np.exp(-np.maximum(sd, 0) / width) * np.clip(1.6 - np.maximum(sd, 0) / width / 3, 0, 1)


def finish(shade, alpha, n):
    m = shade.shape[0]
    x, y = grid(m)
    # Fade the frame border: no sprite may show a cut edge.
    alpha = np.clip(alpha, 0, 1) * np.clip((1 - np.maximum(np.abs(x), np.abs(y))) / 0.05, 0, 1)
    k = m // n
    a = alpha.reshape(n, k, n, k).mean((1, 3))
    s = (shade * alpha).reshape(n, k, n, k).mean((1, 3)) / np.maximum(a, 1e-4)
    # Bleed the shade outward so filtering never picks up black.
    near = ndimage.distance_transform_edt(a < 0.02, return_distances=False, return_indices=True)
    return np.clip(s[tuple(near)], 0, 1), a


def glint(x, y, m):
    r = np.hypot(x, y)
    star = np.minimum(np.abs(x) ** 0.52 + np.abs(y) ** 0.52, 9) - 0.93
    d = rot(x, y, math.pi / 4)
    small = (np.abs(d[0]) ** 0.5 + np.abs(d[1]) ** 0.5) - 0.62
    a = np.maximum(np.clip(-star * 9, 0, 1), np.clip(-small * 9, 0, 1))
    return np.ones_like(r), np.maximum(a, 0.5 * np.exp(-(r / 0.24) ** 2))


def snow(kind):
    def draw(x, y, m):
        sd = np.full(x.shape, 9.0)
        # Fold one twelfth of the plane so all arms are exact copies.
        r, th = polar(x, y)
        a = np.abs((th + math.pi / 6) % (TAU / 6) - math.pi / 6)
        u, v = r * np.cos(a), r * np.sin(a)
        if kind == 1:
            sd = path_sd(u, v, [(0, 0), (0.86, 0)], 0.105, 0.075)
            for at, length in ((0.34, 0.2), (0.58, 0.24)):
                sd = np.minimum(sd, path_sd(u, v, [(at, 0), (at + length * 0.62, length * 0.8)], 0.09, 0.06))
            hexagon = np.maximum(u, u * 0.5 + v * 0.866) - 0.2
            sd = np.minimum(sd, np.abs(hexagon) - 0.035)
        else:
            sd = path_sd(u, v, [(0, 0), (0.7, 0)], 0.13, 0.09)
            sd = np.minimum(sd, np.abs(u - 0.76) + np.abs(v) * 1.2 - 0.12)
            sd = np.minimum(sd, path_sd(u, v, [(0.4, 0), (0.56, 0.24)], 0.11, 0.07))
            sd = np.minimum(sd, np.maximum(u, u * 0.5 + v * 0.866) - 0.22)
        return np.ones_like(x), np.maximum(cover(sd, m, SS), halo(sd, 0.05, 0.34))
    return draw


def petal(x, y, m):
    px, py = rot(x, y, 0.35)
    u = (py + 0.82) / 1.6
    width = 0.52 * np.clip(np.sin(math.pi * np.clip(u, 0, 1) ** 0.8), 0, 1) ** 0.62
    sd = np.where((u > 0) & (u < 1), np.abs(px + 0.07 * np.sin(u * 3)) - width, 0.3) * 0.75
    sd = np.maximum(sd, 0.2 - np.hypot(px * 1.25, py - 0.88))
    shade = 0.74 + 0.26 * np.clip(u * 1.25, 0, 1)
    shade = np.where(px > 0.03 + 0.1 * u, shade * 0.88, shade)
    shade = np.where(np.abs(px) < 0.022 * (1 - u), 0.66, shade)
    return shade, cover(sd, m, SS)


def blossom(x, y, m):
    r, th = polar(x, y)
    a = np.abs((th - math.pi / 2 + math.pi / 5) % (TAU / 5) - math.pi / 5)
    u, v = r * np.cos(a), r * np.sin(a)
    body = np.hypot((u - 0.5) * 0.92, v * 1.22) - 0.35
    sd = np.maximum(body, 0.105 - np.hypot(u - 0.86, v * 1.15))
    sd = np.minimum(sd, r - 0.2)
    shade = np.clip(0.62 + 0.42 * r / 0.7, 0, 1)
    shade = np.where(v > 0.3 * u + 0.05, shade * 0.9, shade)
    stamen = np.minimum(path_sd(u, v, [(0, 0), (0.33, 0)], 0.035), np.hypot(u - 0.34, v) - 0.045)
    shade = np.where((stamen < 0) | (r < 0.1), 0.42, shade)
    return shade, cover(sd, m, SS)


def poly(x, y, pts):
    """Convex polygon, counter-clockwise."""
    sd = np.full(x.shape, -9.0)
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        l = math.hypot(bx - ax, by - ay)
        sd = np.maximum(sd, ((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / l)
    return sd


def gem(x, y, m):
    top, bottom, w, hi, lo = 0.88, -0.88, 0.42, 0.36, -0.42
    sd = poly(x, y, [(0, bottom), (w * 0.86, lo), (w, hi), (0, top), (-w, hi), (-w * 0.86, lo)])
    left = x < -0.12 - 0.05 * y
    right = x > 0.2 - 0.05 * y
    shade = np.where(left, 0.78, np.where(right, 0.5, 0.96))
    shade = np.where(y > hi + (0.52 * (1 - np.abs(x) / w)) * 0.35, np.where(left, 1, np.where(right, 0.72, 0.86)), shade)
    shade = np.where(y < lo - 0.16 * np.abs(x), shade * 0.8, shade)
    shade = np.where(sd > -0.045, 1.0, shade)
    shade = np.where(np.abs(x + 0.24 - 0.12 * y) + np.abs(y - 0.1) * 0.12 < 0.035, 1, shade)
    return shade, np.maximum(cover(sd, m, SS) * 0.96, halo(sd, 0.05, 0.3))


def star_sd(x, y, outer, inner, n=5):
    r, th = polar(x, y)
    a = np.abs((th - math.pi / 2 + math.pi / n) % (TAU / n) - math.pi / n)
    u, v = r * np.cos(a), r * np.sin(a)
    bx, by = inner * math.cos(math.pi / n), inner * math.sin(math.pi / n)
    l = math.hypot(outer - bx, by)
    return ((u - bx) * by + (v - by) * (outer - bx)) / l


def star(x, y, m):
    sd = star_sd(x, y, 0.74, 0.4) - 0.085
    shade = np.where(sd > -0.09, 0.72, np.where(x * 0.6 + y > 0.1, 1.0, 0.88))
    return shade, np.maximum(cover(sd, m, SS), halo(sd, 0.055, 0.4))


def coin(x, y, m):
    r = np.hypot(x, y)
    sd = r - 0.84
    shade = np.where(r > 0.66, np.where(x - y < 0, 1.0, 0.8), 0.7)
    shade = np.where(np.abs(r - 0.655) < 0.03, 0.48, shade)
    mark = star_sd(x, y, 0.44, 0.22) - 0.05
    shade = np.where(mark < 0, 1.0, np.where(mark < 0.05, 0.5, shade))
    shade = np.where((np.abs(x + y * 0.55 + 0.42) < 0.07) & (r < 0.64) & (mark > 0.05), 0.94, shade)
    shade = np.where(r > 0.8, 0.42, shade)
    return shade, cover(sd, m, SS)


def moon(x, y, m):
    px, py = rot(x, y, -0.4)
    sd = np.maximum(np.hypot(px + 0.05, py) - 0.76, 0.62 - np.hypot(px - 0.32, py - 0.06))
    shade = np.where(sd > -0.075, 0.74, 0.98)
    return shade, np.maximum(cover(sd, m, SS), halo(sd, 0.055, 0.4))


def puff(x, y, m):
    sd = np.full(x.shape, 9.0)
    for cx, cy, r in ((-0.3, -0.16, 0.36), (0.3, -0.2, 0.34), (0.02, 0.2, 0.42), (0.38, 0.14, 0.25), (-0.38, 0.2, 0.24), (0, -0.3, 0.32)):
        sd = smin(sd, np.hypot(x - cx, y - cy) - r, 0.07)
    lit = np.clip((y + 0.55 * -x + 0.55) * 0.9, 0, 1)
    shade = np.where(lit > 0.66, 1.0, np.where(lit > 0.32, 0.82, 0.64))
    return ndimage.gaussian_filter(shade, m * 0.012), np.clip(-sd / 0.2 + 0.1, 0, 1) ** 0.8


def ring(x, y, m):
    r = np.hypot(x, y)
    sd = np.abs(r - 0.74) - 0.05
    return np.ones_like(x), np.maximum(cover(sd, m, SS), halo(sd, 0.075, 0.62))


def sigil(x, y, m):
    """Flat ground seal: rings, eight-point star, ticks and orbit dots."""
    r, th = polar(x, y)
    line = lambda d, w: np.abs(d) - w
    sd = np.minimum(line(r - 0.88, 0.014), line(r - 0.79, 0.007))
    a24 = np.abs((th + TAU / 48) % (TAU / 24) - TAU / 48) * r
    sd = np.minimum(sd, np.maximum(a24 - 0.011, np.abs(r - 0.835) - 0.03))
    for turn in (0, math.pi / 8):
        a = np.abs((th + turn + math.pi / 8) % (TAU / 8) - math.pi / 8)
        u, v = r * np.cos(a), r * np.sin(a)
        outer, inner = (0.75, 0.33) if turn == 0 else (0.52, 0.3)
        bx, by = inner * math.cos(math.pi / 8), inner * math.sin(math.pi / 8)
        edge = ((u - bx) * by + (v - by) * (outer - bx)) / math.hypot(outer - bx, by)
        sd = np.minimum(sd, line(edge, 0.011))
        if turn:
            sd = np.minimum(sd, np.abs(u - 0.63) + v - 0.042)
    sd = np.minimum(sd, line(r - 0.25, 0.012))
    fill = 0.13 * np.clip(1 - r / 0.88, 0, 1) ** 0.4 * (r < 0.88)
    return np.ones_like(x), np.maximum.reduce([cover(sd, m, SS), halo(sd, 0.03, 0.42), fill])


def flame(t, x, y, m):
    """One tongue over its life: swells from a bead, licks up, tears off and shrinks."""
    grow = 1 - (1 - min(1, t / 0.3)) ** 2
    fade = np.clip((t - 0.4) / 0.6, 0, 1)
    height = np.clip((y + 0.85) / 1.7, 0, 1)
    warp = (fbm(x * 1.1 + 3, y * 1.3 - t * 2.6 + 7, 1.0, 2, seed=11) - 0.5) * 2
    xx = x + 0.5 * warp * height ** 1.3 + 0.1 * math.sin(t * 6 + 1) * height
    foot = -0.46 + 0.62 * fade ** 1.2
    radius = 0.42 * grow * (1 - 0.8 * fade)
    tip = foot + 1.28 * grow * (1 - 0.5 * fade)

    def body(k):
        r, top = radius * k, foot + (tip - foot) * (0.25 + 0.75 * k)
        s = path_sd(xx, y, [(0, foot + (top - foot) * i / 11) for i in range(12)], r * 2, 0.004)
        for lean, reach in ((1, 0.62), (-1, 0.46)):
            end = foot + (top - foot) * reach
            pts = [(lean * r * (0.5 + 0.62 * i / 7), foot + (end - foot) * i / 7) for i in range(8)]
            s = smin(s, path_sd(xx, y, pts, r * 1.05, 0.004), 0.05)
        return s

    # A detached lick leaves the tip while the body shrinks.
    lick = np.hypot((xx - 0.12) * 1.9, y - (0.28 + 0.62 * fade)) - 0.13 * math.sin(math.pi * float(fade)) ** 0.7
    outer, mid, core = body(1.0), body(0.7), body(0.42)
    if fade > 0.05:
        outer, mid = smin(outer, lick, 0.04), np.minimum(mid, lick + 0.05)
    shade = np.where(core < 0, 1.0, np.where(mid < 0, 0.68, 0.34))
    return shade, np.maximum(cover(outer, m, SS), halo(outer, 0.045, 0.3 * (1 - fade)))


# Shade .34 is the outline, .68 the body and 1 the highlight. None stays grey for tinting.
PALETTES = {
    "Gold": ("a85500", "ffb400", "fff6b0"), "Ice": ("1b6cff", "aee6ff", "ffffff"),
    "Aqua": ("1596d6", "6ff0ff", "ffffff"), "Pink": ("d63f82", "ff9cc8", "fff0f6"),
    "Fire": ("d92a04", "ff9a12", "fff3a0"), "Void": ("3c0a96", "b046ff", "fff5ff"),
    "Sun": ("ff9d1c", "ffe05a", "ffffff"), "Dusk": ("6f7cff", "c9d2ff", "ffffff"),
}
SPRITES = {
    "Glint": (glint, None), "SnowIce": (snow(1), "Ice"), "FlakeIce": (snow(2), "Ice"),
    "PetalPink": (petal, "Pink"), "BlossomPink": (blossom, "Pink"), "GemAqua": (gem, "Aqua"),
    "Star": (star, None), "StarSun": (star, "Sun"), "CoinGold": (coin, "Gold"),
    "MoonDusk": (moon, "Dusk"), "Puff": (puff, None), "Ring": (ring, None), "Sigil": (sigil, None),
    "FlameFire": (flame, "Fire"), "FlameVoid": (flame, "Void"),
}


def colorize(shade, alpha, palette):
    stops = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in PALETTES[palette]], float) if palette else None
    rgb = [np.interp(shade, (0.34, 0.67, 1), stops[:, i]) if palette else shade * 255 for i in range(3)]
    return Image.fromarray(np.dstack([*rgb, alpha * 255]).round().astype(np.uint8), "RGBA")


def render():
    out = {}
    cells = None
    for name, (draw, palette) in SPRITES.items():
        if draw is not flame:
            n = 512 if name == "Sigil" else 256
            x, y = grid(n * SS)
            out[name] = colorize(*finish(*draw(x, y, n * SS), n), palette)
            continue
        n = 256
        if cells is None:
            x, y = grid(n * SS)
            cells = [finish(*flame((i + 0.5) / 16, x, y, n * SS), n) for i in range(16)]
        out[name] = Image.new("RGBA", (n * 4, n * 4))
        for i, cell in enumerate(cells):
            out[name].paste(colorize(*cell, palette), (i % 4 * n, i // 4 * n))
    return out


def preview(art, path):
    """Each sprite on dark and on lawn green: a cel sprite has to read on both."""
    cell = 180
    sheet = Image.new("RGB", (cell * 8, cell * 4), (24, 24, 34))
    sheet.paste((92, 190, 60), (0, cell * 2, cell * 8, cell * 4))
    for i, im in enumerate(art.values()):
        im = im.resize((cell, cell), Image.LANCZOS)
        for half in (0, 2):
            sheet.paste(im, (i % 8 * cell, (i // 8 + half) * cell), im)
    sheet.save(path)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--sheet")
    args = args.parse_args()
    art = render()
    if args.sheet:
        preview(art, args.sheet)
    folder = Path(__file__).parent / "art"
    folder.mkdir(exist_ok=True)
    for name, im in art.items():
        im.save(folder / f"{name}.png", optimize=True)
        print(name, im.size)
