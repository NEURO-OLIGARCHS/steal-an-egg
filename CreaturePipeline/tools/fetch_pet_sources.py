"""Fetch the pinned CC0 glTF sources used by build_pets.py into a local directory."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlretrieve


REVISION = "db3df04d1e4714298a09510b26fb6de6645138a2"
MIRROR = f"https://raw.githubusercontent.com/agentkaerf/FreeModels/{REVISION}/"
PACKS = {
    "cube": "Cube World - Aug 2023",
    "monsters": "Cute Animated Monsters - Aug 2020",
    "wild": "Ultimate Animated Animals - July 2021",
    "mech": "Animated Mech Pack - March 2021/Flat Colors",
}
CUBE_ANIMALS = {"Cat", "Chick", "Chicken", "Dog", "Horse", "Pig", "Raccoon", "Sheep", "Wolf"}


def sources():
    recipes = Path(__file__).with_name("pet_designs.py").read_text(encoding="utf-8")
    return sorted({node.args[0].value for node in ast.walk(ast.parse(recipes))
                   if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "design"})


def fetch(root, key):
    pack, model = key.split("/")
    folder = PACKS[pack]
    if pack == "cube":
        folder += "/Animals" if model in CUBE_ANIMALS else "/Enemies"
    destination = root / (key + ".gltf")
    if not destination.exists():
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".download")
        urlretrieve(MIRROR + quote(folder + "/glTF/" + model + ".gltf"), temporary)
        temporary.replace(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(lambda source: fetch(args.destination, source), sources()))
    print(f"{len(sources())} CC0 sources ready in {args.destination}")
