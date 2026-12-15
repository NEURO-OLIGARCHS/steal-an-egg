"""Local runner, no AI needed.   python CreaturePipeline/run.py <creature> [build|validate|export|render|all]
Set BLENDER to the blender executable if it is not in the default install location."""
import os, subprocess, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))


def find_blender():
    if os.environ.get("BLENDER"):
        return os.environ["BLENDER"]
    for pattern in (r"C:\Program Files\Blender Foundation\Blender *\blender.exe",):
        hits = sorted(glob.glob(pattern))
        if hits:
            return hits[-1]
    return "blender"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    name = sys.argv[1]
    steps = sys.argv[2] if len(sys.argv) > 2 else "all"
    if steps == "install":
        sys.path.insert(0, os.path.join(HERE, "tools"))
        import install
        print(install.install(name))
        return 0
    cmd = [find_blender(), "-b", "--factory-startup", "--python", os.path.join(HERE, "tools", "entry.py"), "--", name, steps]
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
