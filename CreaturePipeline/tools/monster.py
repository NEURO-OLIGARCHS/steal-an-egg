"""One reviewed candidate. Existing build, validators, exporter and Rig do the work."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def digest(paths):
    h = hashlib.sha256()
    for path in sorted(paths):
        h.update(str(path.relative_to(ROOT)).encode() + b"\0")
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def studio(out, name):
    base = out / "luau"
    path = base / name
    # Embed only this rig. No HTTP, edits to existing actors or separate place.
    files = [base / (name + ".luau"), path / "Clips.luau"]
    count = int(re.search(r"modules=(\d+)", files[0].read_text()).group(1))
    files += [path / f"Mesh{i}.luau" for i in range(1, count+1)]
    lines = []
    for file in files:
        text = file.read_text(encoding="utf8")
        if len(text.encode()) > 150000 or "]====]" in text:
            raise ValueError(f"Invalid module {file.name}")
        lines.append('    module("%s", [====[%s]====])' % (file.stem, text))
    check = (ROOT / "tools/monster_check.luau").read_text(encoding="utf8")
    (out / "CheckStudio.luau").write_text(
        check.replace("@NAME@", name).replace("    -- @MODULES@", "\n".join(lines)), encoding="utf8")


def run(key, blender):
    if not re.fullmatch("[a-z][a-z0-9_]*", key):
        raise SystemExit("Pass one lower-case creature ID")
    spec = ROOT / "creatures" / (key + ".py")
    out = ROOT / "exports" / key
    blend = spec.with_suffix(".blend")
    receipt = out / ".monster.json"
    if not spec.is_file():
        raise SystemExit(f"Missing spec {spec}")
    if not receipt.exists() and (blend.exists() or out.exists()):
        raise SystemExit("Existing asset. Use a fresh candidate ID.")
    out.mkdir(parents=True, exist_ok=True)
    prev = json.loads(receipt.read_text()) if receipt.exists() else {}
    inputs = [spec, ROOT / "presets/roblox.json", ROOT / "run.py"]
    for folder in ("tools", "animations", "rigs", "materials", "generators"):
        inputs.extend((ROOT / folder).glob("*.py"))
    inputs.extend((ROOT / "creatures").glob("_*.py"))
    fingerprint = digest(inputs)

    if prev.get("blend") and blend.exists() and digest([blend]) != prev["blend"]:
        raise SystemExit("Hand-edited blend. Preserve this version before rebuilding.")
    def artifacts():
        return [blend, out / "validation.json", *out.glob("*.fbx"), *out.glob("*.png"),
                *(out / "luau").rglob("*.luau")]
    cached = (prev.get("inputs") == fingerprint and blend.exists()
              and prev.get("outputs") == digest(artifacts()))
    if not cached:
        if not receipt.exists():
            receipt.write_text("{}")
        env = dict(os.environ, CP_MONSTER="1", CP_CLIPS="", CP_VIEWS="front,back",
                   CP_PREVIEW_DIR=str(out))
        with tempfile.TemporaryFile(mode="w+", encoding="utf8", errors="replace") as log:
            result = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1",
                                     "--python", str(ROOT / "tools/entry.py"), "--", key, "all"],
                                    stdout=log, stderr=subprocess.STDOUT, env=env)
            if result.returncode:
                log.seek(0)
                lines = log.read().splitlines()
                raise SystemExit("\n".join([s for s in lines if s.startswith("ERROR")][:4]+lines[-10:]))
    report = json.loads((out / "validation.json").read_text())
    info = report["info"]
    if report["errors"] or info["creature"].lower() != key:
        raise SystemExit(str(report["errors"][:3]) or "Spec ID mismatch")
    for path in (blend, out/"front.png", out/"back.png", out/(info["creature"]+".fbx")):
        if not path.is_file() or not path.stat().st_size:
            raise SystemExit(f"Missing {path.name}")
    studio(out, info["creature"])
    receipt.write_text(json.dumps(dict(inputs=fingerprint, outputs=digest(artifacts()), blend=digest([blend]))))
    print("%s %s | %d tris, %d bones, %d clips, %d warnings | Studio pending: %s" %
          ("Cached" if cached else "Built", info["creature"], info["triangles"], info["bones"],
           len(info["clips"]),len(report["warnings"]), out/"CheckStudio.luau"))
