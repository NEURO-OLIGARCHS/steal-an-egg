"""Turn generated text geometry into compact packed modules, in place.

python tools/PackMeshes.py                 every pet and guardian mesh that is still text
python tools/PackMeshes.py Dewdrop Regent  only these keys
Run it after CreaturePipeline builds. Content/MeshPack.luau decodes the result. The specs stay the source.
Per part, little endian: positions int16/1000, normals int8/100, colours 3 bytes, then uint16 indices.
"""
import base64
import re
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src/Content"
LIMIT = 180000
PART = re.compile(r'\{id="([^"]*)",bone="([^"]*)",material="([^"]*)",center=\{([^}]*)\},\s*v=\{([^}]*)\},\s*n=\{([^}]*)\},'
                  r'\s*c=\{([^}]*)\},\s*(flat=true,)?\s*t=\{([^}]*)\}\s*\}')


def numbers(text):
    return [float(x) for x in text.split(",") if x.strip()]


def encode(text):
    data, rows = bytearray(), []
    for id_, bone, material, center, v, n, c, flat, t in PART.findall(text):
        v, n = numbers(v), numbers(n)
        c = re.findall(r'"([0-9a-fA-F]{6})"', c)
        t = [int(float(x)) for x in t.split(",") if x.strip()]
        assert max(map(abs, v)) < 32.7 and len(t) % (5 if flat else 9) == 0 and max(t) < 65536, id_
        data += struct.pack("<%dh" % len(v), *[round(x * 1000) for x in v])
        data += struct.pack("<%db" % len(n), *[max(-100, min(100, round(x * 100))) for x in n])
        for code in c:
            data += bytes.fromhex(code)
        data += struct.pack("<%dH" % len(t), *t)
        rows.append('{id="%s",bone="%s",material="%s",center={%s},%sv=%d,n=%d,c=%d,t=%d}'
                    % (id_, bone, material, center, "flat=true," if flat else "", len(v), len(n), len(c), len(t)))
    return base64.b64encode(bytes(data)).decode(), rows


def write(path, head, code, rows, folder):
    note = "-- Packed by tools/PackMeshes.py from the CreaturePipeline build.\n"
    parts = "parts={\n    " + ",\n    ".join(rows) + "}"
    chunks = [code[i:i + LIMIT] for i in range(0, len(code), LIMIT)]
    path.write_text(note + "return {" + head + parts + ',\npack="' + chunks[0] + '"'
                    + (",more=%d" % (len(chunks) - 1) if len(chunks) > 1 else "") + "}\n", encoding="utf-8", newline="\n")
    for i, chunk in enumerate(chunks[1:], 2):
        folder.mkdir(exist_ok=True)
        (folder / f"Pack{i}.luau").write_text(note + 'return "' + chunk + '"\n', encoding="utf-8", newline="\n")


def pet(path):
    text = path.read_text(encoding="utf-8")
    if "pack=" in text:
        return
    folder = path.with_suffix("")
    meshes = sorted(folder.glob("Mesh*.luau"), key=lambda p: int(p.stem[4:])) if folder.is_dir() else []
    used = len(re.findall(r"script\.Mesh\d+", text))
    body = "\n".join([text] + [m.read_text(encoding="utf-8") for m in meshes[:used]])
    expected = body.count('{id="')
    code, rows = encode(body)
    assert rows and len(rows) == expected, (path.stem, len(rows), expected)
    head = re.search(r"return \{(height=.*?),parts=", text).group(1) + ","
    before = path.stat().st_size + sum(m.stat().st_size for m in meshes)
    if folder.is_dir():
        shutil.rmtree(folder)
    write(path, head, code, rows, folder)
    return before, path.stat().st_size + sum(f.stat().st_size for f in folder.glob("*.luau")) if folder.is_dir() else (before, path.stat().st_size)


def rig(path):
    text = path.read_text(encoding="utf-8")
    if "pack=" in text:
        return
    code, rows = encode(text)
    if not rows:
        return  # Hand-made modules such as Locust keep their own layout.
    assert len(rows) == text.count('{id="'), path
    before = path.stat().st_size
    write(path, "", code, rows, path.with_suffix(""))
    return before, path.stat().st_size


if __name__ == "__main__":
    keys = set(sys.argv[1:])
    total = [0, 0]
    jobs = [(pet, p) for p in sorted((ROOT / "PetMeshes").glob("*.luau"))]
    jobs += [(rig, p) for p in sorted((ROOT / "Rigs").glob("*/Mesh*.luau"))]
    for job, path in jobs:
        if keys and path.stem not in keys and path.parent.name not in keys:
            continue
        done = job(path)
        if done:
            done = done if not isinstance(done[1], tuple) else done[1]
            total[0] += done[0]
            total[1] += done[1]
    print("%.1f MB -> %.1f MB" % (total[0] / 1e6, total[1] / 1e6))
