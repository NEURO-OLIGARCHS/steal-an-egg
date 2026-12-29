"""Bundle source mirrors for Studio Edit. Python 3 standard library only.

python tools/Sync.py OUT.json src/Balance.luau src/Content/PetMeshes ...   files or folders
python tools/Sync.py OUT.json --all                                         every runtime mirror
Add --egg Name to include TEMP/NameStudy.json exports (target module from --into, default BiomeEggs).
tools/Sync.luau reads the file in Edit, checks hashes and syntax, then writes only what changed.
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = {"RiftService", "Ranch", "Guardians", "Events", "EventDirector", "Rankings", "Roaming", "HatchRoll", "Profiles", "Showcase"}
EDIT_ONLY = {"BuildWorld", "BalanceCheck"}


def checksum(text):
    h = 7
    for c in text.encode("utf-8"):
        h = (h * 31 + c) % 1000000007
    return h


def target(path):
    parts = list(path.relative_to(ROOT / "src").parts)
    name = parts[-1][:-5]
    kind = "ModuleScript"
    for suffix, cls in ((".server", "Script"), (".client", "LocalScript")):
        if name.endswith(suffix):
            name, kind = name[:-len(suffix)], cls
    parts[-1] = name
    if name in EDIT_ONLY or path.parts[-2:] == ("Festive", "Build.luau"):
        return "ServerStorage.Dev." + name, kind
    if parts[0] == "Archive":
        return "ServerStorage." + ".".join(parts), kind
    if kind == "LocalScript":
        return "StarterPlayer.StarterPlayerScripts." + name, kind
    if len(parts) == 1 and name in SERVER:
        return "ServerScriptService." + name, kind
    return "ReplicatedStorage." + ".".join(parts), kind


def main(args):
    out = Path(args.pop(0))
    into, eggs, files, named = "BiomeEggs", {}, [], set()
    while args:
        a = args.pop(0)
        if a == "--into":
            into = args.pop(0)
        elif a == "--egg":
            name = args.pop(0)
            raw = (Path(tempfile.gettempdir()) / (name + "Study.json")).read_text(encoding="utf-8")
            eggs[name] = {"raw": raw, "hash": checksum(raw), "into": into}
        elif a == "--all":
            files += sorted((ROOT / "src").rglob("*.luau"))
        else:
            p = ROOT / a
            files += sorted(p.rglob("*.luau")) if p.is_dir() else [p]
            named.add(p)
    sources = []
    for f in dict.fromkeys(files):
        # Edit tools go to ServerStorage.Dev, and only when asked for by name. Remove that folder before saving.
        tool = f.stem in EDIT_ONLY or f.parts[-2:] == ("Festive", "Build.luau") or "Archive" in f.parts
        if tool and f not in named:
            continue
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        path, kind = target(f)
        sources.append({"path": path, "class": kind, "source": text, "hash": checksum(text)})
    # Parents first, so folders of modules find their owner.
    sources.sort(key=lambda s: s["path"].count("."))
    out.write_text(json.dumps({"sources": sources, "eggs": eggs}, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(out, out.stat().st_size, len(sources), "sources", len(eggs), "eggs")


if __name__ == "__main__":
    main(sys.argv[1:])
