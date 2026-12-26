"""Bake original shop sprites. Run from the project root with resvg-py, Pillow and zstandard."""
import base64
import io
import re
import tempfile
from pathlib import Path

import resvg_py
import zstandard
from PIL import Image

W, H = 192, 144
INK = '#100d2b'


def gradient(name, colors):
    stops = ''.join(f'<stop offset="{i/(len(colors)-1)}" stop-color="#{c}"/>' for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" x2="95%" y2="45%">{stops}</linearGradient>'


def path(d, fill, stroke='none', width=0):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def star(x, y, k, tint='white'):
    return (f'<g transform="translate({x} {y}) scale({k})">' +
            path("M0 -12 Q2 -2 10 0 Q2 2 0 12 Q-2 2 -10 0 Q-2 -2 0 -12", tint, INK, 1.6) + '</g>')


def badge(rank, core, end):
    warm = rank in (5, 12, 19, 20)
    glow = 'fff163' if warm else 'ffffff'
    paint = ['ffffff', core, core, end]
    if rank == 7:
        paint = 'ff395d ff9a21 ffe92d 46fc50 1aefff 625bff ee42ff'.split()
    if rank == 18:
        paint = '2affbd 48fa73 1ce4ff 743aff eb36ff'.split()
    if rank in (8, 9, 10, 12, 13, 14):
        paint = [core, end, '150e2a', end, core]
    if rank == 17:
        paint = 'fff9dc 83faff f5eaff 7692ff ff8efa'.split()
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 240 180" stroke-linejoin="round" stroke-linecap="round">',
           gradient("gem", paint), gradient("rim", [glow, core, end, '160d36'])]
    gem, rim = 'url(#gem)', 'url(#rim)'
    cape = "M10 58 C54 90 83 21 164 61 L185 116 Q140 107 123 119 Q70 158 24 135 Q48 132 58 112 Q16 123 10 58 Z"
    if rank >= 17:
        cape = "M138 22 C34 -1 -48 88 71 135 Q118 155 201 131 L178 67 C129 108 2 70 138 22Z"
    svg.append(path(cape, gem, INK, 8))
    svg.append(path(cape, 'none', '#'+glow, 2))
    if rank < 17:
        svg.append(path('M17 69 C57 92 85 17 161 64 C99 44 43 118 17 69 M39 107 Q69 105 137 70 Q76 115 39 107 M44 135 Q90 126 116 96 Q96 135 44 135', '#'+glow))
        svg.append(path('M28 93 Q45 105 96 81 Q58 109 40 105Z M60 128 Q96 107 108 93 Q84 128 60 128', '#'+end))
        # Rear arm, stride, torso, forward arm and helmet in painter order.
        for x,y,w,h,ang in [(183,71,29,53,-50),(129,118,32,55,50),(178,119,35,55,-32),
                            (157,77,57,60,21),(120,72,36,65,48),(179,30,51,43,17)]:
            svg.append(f'<g transform="translate({x} {y}) rotate({ang}) translate({-w/2} {-h/2})">')
            rect = f'<rect width="{w}" height="{h}" rx="7"'
            svg.append(rect+f' fill="{gem}" stroke="{INK}" stroke-width="8"/>')
            svg.append(rect+f' fill="none" stroke="#{glow}" stroke-width="2.4"/>')
            svg.append(path(f'M5 {h-6} L5 7 Q5 4 9 4 H{w-5} L11 9Z','white'))
            svg.append(path(f'M{w-4} 8 V{h-6} H6 L{w-11} {h-13}Z','#'+end))
            if rank in (8,12):
                svg.append(path(f'M2 13 L{w-6} 23 L12 25 L{w-1} {h-5}', 'none','#'+glow,3))
            if rank in (9,10):
                svg.append(star(w*.45,h*.45,.68))
            svg.append('</g>')
    else:
        svg.append(path("M127 21 C-5 23 5 148 179 110 Q53 126 38 76 Q37 41 127 21", '#'+glow))
        svg.append(path("M65 76 C81 87 108 96 170 77 Q129 111 65 76", '#'+glow))
    def motif(x,y,k):
        group = [f'<g transform="translate({x} {y}) scale({k})">']
        if rank == 11:
            group.append(path('M-16 0 C-9 -21 19 -21 14 -1 Q10 12 -5 5 Q6 7 6 -4 Q0 -15 -16 0 M-11 0 Q-4 18 14 7 Q-11 29 -11 0', 'white', '#224cba',1.8))
        elif rank in (13,14):
            group.append(path('M0 -17 Q-23 13 0 14 Q21 12 0 -17',gem,INK,2.4))
            group.append(path('M-5 -2 Q-13 9 -3 9Z','white'))
        elif rank == 15:
            for a in range(0,360,60):
                group.append(f'<g transform="rotate({a})">'+path('M0 0 V-15 M-5 -12 L0 -7 L5 -12','none','white',2.6)+'</g>')
        elif rank == 16:
            for a in range(0,360,72):
                group.append(f'<ellipse transform="rotate({a})" cy="-8" rx="5.6" ry="8" fill="#fff3fe"/>')
            group.append('<circle r="4" fill="gold"/>')
        elif rank in (17,18,19):
            shape = 'M-13 4 L-8 -10 L6 -22 L14 5 L2 17Z' if rank!=18 else 'M-16 -8 L0 -16 L16 -8 L16 9 L0 18 L-16 9Z'
            group.append(path(shape, gem, INK,3.8))
            group.append(path(shape,'none','#'+glow,1))
            group.append(path("M-12 3 L4 -3 L12 4 L2 15Z",rim))
            group.append(path("M-11 2 L4 -3 L6 -17Z M4 -3 L12 5 L2 12Z", '#'+glow))
        elif rank == 20:
            group.append(path("M-51 -6 Q-25 -5 -18 -27 L-18 -14 Q-4 -15 5 -19 L17 -8 L20 5 L7 18 Q-27 21 -42 8 L-27 7Z",gem,INK,3))
            group.append(path("M-16 5 L-11 -8 L2 -15 L13 -9 L18 3 L7 15 L-7 14Z","#411732","#ffbe13",2))
            group.append(path("M-15 5 L-3 0 L1 -13 M-3 0 L6 6 L17 2 M6 6 L6 14","none","#ffab21",2.5))
        group.append('</g>')
        return ''.join(group)
    if 11 <= rank <= 16:
        for x,y,k in [(177,30,.96),(120,73,1.08),(62,86,.74),(188,132,.78)]:
            svg.append(motif(x,y,k))
    elif rank >= 17:
        for x,y,k in [(76,64,.55),(121,134,.8),(209,63,.68),(154,55,1.02),(173,102,2.25)]:
            svg.append(motif(x,y,k))
    for x,y,k in [(37,46,1.02),(83,27,.56),(67,124,.65),(218,106,.84),(98,151,.84)]:
        svg.append(star(x,y,k,'#'+glow))
    svg.append('</svg>')
    return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=''.join(svg)))).convert('RGBA')


def bake():
    rows = re.findall(r'\{"([^"]+ Trail)",\d+,\d+,\d+,"(\w+)","\d+","(\w+)"', Path("src/Balance.luau").read_text(encoding="utf-8"))
    assert len(rows)==20
    sheet = Image.new("RGB",(W*5,H*4),"#687899")
    out = ["-- Generated by tools/TrailIcons.py", f"return {{size={W},height={H},"]
    for i,(name,core,end) in enumerate(rows):
        sprite = badge(i+1,core,end)
        indexed = sprite.quantize(256)
        raw = bytes(indexed.getpalette('RGBA')).ljust(1024,b'\0') + indexed.tobytes()
        data = base64.b64encode(zstandard.ZstdCompressor(level=16).compress(raw)).decode()
        out.append(f'    ["{name}"]="{data}",')
        sheet.paste(sprite,(W*(i%5), H*(i//5)),sprite)
    Path("src/Content/TrailIcons.luau").write_text("\n".join(out+["}", ""]),encoding="utf-8")
    sheet.save(Path(tempfile.gettempdir()) / "EggTrails.png")


if __name__ == "__main__":
    bake()

