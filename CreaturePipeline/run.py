"""Single entry point of the creature pipeline. No AI needed to run it.

  python CreaturePipeline/run.py monster <id>          one candidate, two stills, Studio check
  python CreaturePipeline/run.py new  <Name> [family]   scaffold creatures/<name>.py from the template (family: theropod)
  python CreaturePipeline/run.py ship <name>            build -> validate -> export -> render -> install -> sync script
  python CreaturePipeline/run.py <name> <step[,step]>   single steps: build validate export render install sync all debug
  python CreaturePipeline/run.py serve                  serve the repo on 127.0.0.1:8765 for the Studio sync script
  python CreaturePipeline/run.py list                   creatures and rig families

`ship` stops at the first failing step (validation errors block the export). Set BLENDER if Blender is not in the
default install folder. Everything lands in CreaturePipeline/exports/<name>/ and src/Content/Rigs/<Name>/.
Preview rule: the project keeps ONE image per creature, exports/<name>/preview.png (front and back side by side).
Per-animation frames and contact sheets (`debug` step) go to the system temp folder, never into the project."""
import os, subprocess, sys, glob, time, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
BLENDER_STEPS = {"build", "validate", "export", "render"}


def find_blender():
    if os.environ.get("BLENDER"):
        return os.environ["BLENDER"]
    hits = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    return hits[-1] if hits else "blender"


def blender(name, steps, env=None):
    cmd = [find_blender(), "-b", "--factory-startup", "--python", os.path.join(HERE, "tools", "entry.py"), "--", name, steps]
    return subprocess.call(cmd, env=dict(os.environ, **(env or {})))


def scratch(name):
    import tempfile
    d = os.path.join(tempfile.gettempdir(), "cp_" + name)
    os.makedirs(d, exist_ok=True)
    return d


def compose_preview(name):
    """exports/<name>/preview.png = front and back views side by side; removes the scratch frames and any old preview folder."""
    from PIL import Image
    tmp = scratch(name)
    ims = [Image.open(os.path.join(tmp, v + ".png")).convert("RGB") for v in ("front34", "back34")]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 2, h))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * w, 0))
    out = os.path.join(HERE, "exports", name, "preview.png")
    sheet.save(out, optimize=True)
    old = os.path.join(HERE, "exports", name, "preview")
    if os.path.isdir(old):
        shutil.rmtree(old)
    for f in os.listdir(tmp):
        if f in ("front34.png", "back34.png"):
            os.remove(os.path.join(tmp, f))
    return out


def sheets(name):
    """Debug only: one contact sheet per clip, written to the temp folder (never into the project)."""
    from PIL import Image, ImageChops
    prev = scratch(name)
    clips = sorted({f.rsplit("_", 1)[0] for f in os.listdir(prev) if f[0].isupper() and f.endswith(".png") and "_" in f
                    and not f.startswith("sheet_")})
    made = []
    for clip in clips:
        frames = sorted(f for f in os.listdir(prev) if f.startswith(clip + "_") and f.endswith(".png"))
        ims = [Image.open(os.path.join(prev, f)).convert("RGB") for f in frames]
        bg = ims[0].getpixel((2, 2))
        boxes = []
        for im in ims:  # crop every frame of a clip to the union of the creature's pixels so scale stays comparable
            diff = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 if v > 14 else 0)
            boxes.append(diff.getbbox())
        boxes = [x for x in boxes if x]
        x0, y0 = min(x[0] for x in boxes), min(y[1] for y in boxes)
        x1, y1 = max(x[2] for x in boxes), max(y[3] for y in boxes)
        side = max(x1 - x0, y1 - y0) * 1.08
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        crop = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
        w, h = 360, 360
        sheet = Image.new("RGB", (w * len(ims), h))
        for i, im in enumerate(ims):
            sheet.paste(im.crop(crop).resize((w, h)), (i * w, 0))
        out = os.path.join(prev, "sheet_%s.png" % clip)
        sheet.save(out)
        made.append(out)
    return made


def install(name):
    import install as inst
    return inst.install(name)


def sync_script(name):
    """Writes exports/<name>/StudioSync.luau: run it in Studio (Edit, HttpService enabled) while `run.py serve` is up."""
    dst = os.path.join(GAME, "src", "Content", "Rigs")
    meta = [f[:-5] for f in os.listdir(dst) if f.lower() == name.lower() + ".luau"][0]
    files = [("Content/Rigs/%s.luau" % meta, meta)]
    for f in sorted(os.listdir(os.path.join(dst, meta))):
        files.append(("Content/Rigs/%s/%s" % (meta, f), "%s/%s" % (meta, f[:-5])))
    rows = ",\n".join('    {"%s", "%s"}' % (p, n) for p, n in files)
    code = '''-- Generated by CreaturePipeline/run.py. Run in Studio Edit with `python CreaturePipeline/run.py serve` active.
local H = game:GetService("HttpService")
local rigs = game.ReplicatedStorage.Content:FindFirstChild("Rigs")
if not rigs then rigs = Instance.new("Folder") rigs.Name = "Rigs" rigs.Parent = game.ReplicatedStorage.Content end
local files = {
%s
}
local out = {}
for _, f in files do
    local node = rigs
    local parts = string.split(f[2], "/")
    for i, part in parts do
        local nxt = node:FindFirstChild(part)
        if not nxt then
            nxt = Instance.new("ModuleScript")
            nxt.Name = part
            nxt.Parent = node
        end
        node = nxt
    end
    node.Source = H:GetAsync("http://127.0.0.1:8765/src/" .. f[1])
    table.insert(out, f[2] .. " " .. #node.Source)
end
return table.concat(out, "\\n")
''' % rows
    out = os.path.join(HERE, "exports", name.lower(), "StudioSync.luau")
    open(out, "w", encoding="utf-8").write(code)
    return out


def new(name, family="theropod"):
    if not os.path.isdir(os.path.join(HERE, "rigs")) or not os.path.exists(os.path.join(HERE, "rigs", family + ".py")):
        sys.exit("unknown rig family %r (see: run.py list)" % family)
    lower = name.lower()
    path = os.path.join(HERE, "creatures", lower + ".py")
    if os.path.exists(path):
        sys.exit("%s already exists" % path)
    text = open(os.path.join(HERE, "creatures", "_template.py"), encoding="utf-8").read()
    open(path, "w", encoding="utf-8").write(text.replace("@NAME@", name[:1].upper() + name[1:]).replace("@LOWER@", lower).replace("@FAMILY@", family))
    return path


def serve():
    import http.server, functools
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=GAME)
    print("serving %s on http://127.0.0.1:8765 (Ctrl+C to stop)" % GAME)
    http.server.ThreadingHTTPServer(("127.0.0.1", 8765), handler).serve_forever()


def do_steps(name, steps):
    name = name.lower()
    for step in steps:
        t = time.time()
        if step in BLENDER_STEPS:
            env = {"CP_PREVIEW_DIR": scratch(name)} if step == "render" else None
            if blender(name, step, env):
                sys.exit("STEP FAILED: %s (see the log above)" % step)
            if step == "render" and not os.environ.get("CP_CLIPS"):
                print("preview:", compose_preview(name))
        elif step == "install":
            print("installed:", install(name))
        elif step == "debug":  # animation frames + contact sheets, in the temp folder only
            if blender(name, "render", {"CP_PREVIEW_DIR": scratch(name), "CP_CLIPS": "auto"}):
                sys.exit("STEP FAILED: render")
            print("contact sheets (temp, not in project):", *sheets(name))
        elif step == "sync":
            print("sync script:", sync_script(name))
        else:
            sys.exit("unknown step %r" % step)
        print("[%s] %.1fs" % (step, time.time() - t))


def summary(name):
    v = os.path.join(HERE, "exports", name, "validation.json")
    if os.path.exists(v):
        j = json.load(open(v))
        i = j["info"]
        print("\nSHIPPED %s: %s tris, %s bones, %s runtime parts, height %s, clips %s, %d errors, %d warnings" % (
            i["creature"], i["triangles"], i["bones"], i["runtime_parts_estimate"], i["height"],
            ", ".join(i["clips"]), len(j["errors"]), len(j["warnings"])))
    print("data:     src/Content/Rigs/%s/" % name.capitalize())
    print("preview:  CreaturePipeline/exports/%s/preview.png (front | back)" % name)
    print("FBX:      CreaturePipeline/exports/%s/%s.fbx" % (name, name.capitalize()))
    print("Studio:   run.py serve, then execute exports/%s/StudioSync.luau in Studio (Edit). Game wiring: README 'Wire into the game'." % name)


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    if a[0] == "monster":
        if len(a) != 2:
            raise SystemExit("Pass exactly one candidate ID")
        import monster
        monster.run(a[1], find_blender())
        return 0
    if a[0] == "new":
        print("created", new(a[1], a[2] if len(a) > 2 else "theropod"))
        return 0
    if a[0] == "serve":
        serve()
        return 0
    if a[0] == "list":
        print("families:", [f[:-3] for f in os.listdir(os.path.join(HERE, "rigs")) if f.endswith(".py") and f != "__init__.py"])
        print("creatures:", [f[:-3] for f in os.listdir(os.path.join(HERE, "creatures")) if f.endswith(".py") and not f.startswith("_")])
        return 0
    if a[0] == "ship":
        a = [a[1], "ship"]
    name, spec = a[0], (a[1] if len(a) > 1 else "all")
    ordered = {"ship": ["build", "validate", "export", "render", "install", "sync"],
               "all": ["build", "validate", "export", "render"]}
    steps = ordered.get(spec, spec.split(","))
    do_steps(name, steps)
    if spec == "ship":
        summary(name.lower())
    return 0


if __name__ == "__main__":
    sys.exit(main())
