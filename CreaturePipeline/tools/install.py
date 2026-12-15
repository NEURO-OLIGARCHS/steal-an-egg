"""Copy exported Luau data into the game's src mirror: python CreaturePipeline/run.py <creature> install
Removes stale Mesh*.luau files so a re-export with fewer modules leaves no leftovers."""
import os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.dirname(ROOT)


def install(creature):
    name = creature.capitalize() if creature.islower() else creature
    src = os.path.join(ROOT, "exports", creature.lower(), "luau")
    entries = [f for f in os.listdir(src) if f.endswith(".luau")]
    meta = entries[0][:-5]
    dst = os.path.join(GAME, "src", "Content", "Rigs")
    os.makedirs(os.path.join(dst, meta), exist_ok=True)
    for f in os.listdir(os.path.join(dst, meta)):
        if f.startswith("Mesh"):
            os.remove(os.path.join(dst, meta, f))
    shutil.copy(os.path.join(src, meta + ".luau"), os.path.join(dst, meta + ".luau"))
    for f in os.listdir(os.path.join(src, meta)):
        shutil.copy(os.path.join(src, meta, f), os.path.join(dst, meta, f))
    return sorted(os.listdir(os.path.join(dst, meta)))


if __name__ == "__main__":
    print(install(sys.argv[1]))
