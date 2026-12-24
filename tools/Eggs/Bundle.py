"""Pack exports and source mirrors into one JSON file for StudioService:PromptImportFileAsync.

python tools/Eggs/Bundle.py OUT.json Velvet Dune ... [--src src/Motion.luau=ReplicatedStorage.Motion ...]
tools/Eggs/Unbundle.luau reads the file in Edit.
"""
import json
import sys
import tempfile
from pathlib import Path


def checksum(text):
    h = 7
    for c in text.encode("utf-8"):
        h = (h * 31 + c) % 1000000007
    return h


def main(args):
    target = Path(args.pop(0))
    eggs, sources, table = {}, [], None
    for a in args:
        if a == "--src":
            table = sources
        elif table is None:
            raw = (Path(tempfile.gettempdir()) / (a + "Study.json")).read_text(encoding="utf-8")
            eggs[a] = {"raw": raw, "hash": checksum(raw)}
        else:
            path, name = a.split("=")
            text = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
            sources.append({"path": name, "source": text, "hash": checksum(text)})
    target.write_text(json.dumps({"eggs": eggs, "sources": sources}, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(target, target.stat().st_size, len(eggs), len(sources))


if __name__ == "__main__":
    main(sys.argv[1:])
