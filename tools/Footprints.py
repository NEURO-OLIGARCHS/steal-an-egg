"""Copy the footprint of every generated pet mesh into the species registry (Content/Creatures.luau).

python tools/Footprints.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src/Content"
path = ROOT / "Creatures.luau"
text = path.read_bytes().decode("utf-8")
count = 0
for module in sorted((ROOT / "PetMeshes").glob("*.luau")):
    found = re.search(r"footprint=([\d.]+)", module.read_text(encoding="utf-8"))
    row = re.compile(r'(\{"%s","[^"]*",\d+,\d+,"\w+")(?:,[\d.]+)?\}' % module.stem)
    if not found or not row.search(text):
        print("no row or footprint for", module.stem)
        continue
    new = row.sub(lambda m: "%s,%s}" % (m.group(1), found.group(1)), text)
    count += new != text
    text = new
path.write_bytes(text.encode("utf-8"))
print(count, "rows updated")
