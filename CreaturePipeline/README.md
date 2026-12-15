# Creature pipeline

Blender + Python pipeline that turns a creature spec (Python, no manual modelling) into a rigged, animated,
game-ready model for the Roblox game. Everything runs locally and headless; no AI is needed to run it.

```
CreaturePipeline/
  run.py                 CLI entry point
  presets/roblox.json    budgets (tris, bones, parts), export settings
  materials/library.py   palette slot -> Roblox material (slot "glow*" = Neon, everything else SmoothPlastic)
  generators/            blocks.py (beveled voxel shape builder), detail.py (vertex-colour baking + AO)
  rigs/                  one module per rig family (skeleton, roles, FX conventions) - theropod exists
  animations/            library.py (pose maths, IK, clip baking) + one module per family (idle/walk/run/alert/attack)
  creatures/             <name>.py art spec, <name>.blend (generated)
  exports/<name>/        Luau data, FBX, previews, validation.json (generated)
  tools/                 entry.py, assemble.py, validate.py, export_all.py, render.py, install.py
```

## Run a creature

```powershell
python CreaturePipeline/run.py crownfang build      # spec -> creatures/crownfang.blend (meshes, rig, baked colours, clips)
python CreaturePipeline/run.py crownfang validate   # budgets, skin, materials, loops, ground contact (exit 1 on error)
python CreaturePipeline/run.py crownfang export     # Luau modules + FBX into exports/crownfang
python CreaturePipeline/run.py crownfang render     # preview PNGs into exports/crownfang/preview
python CreaturePipeline/run.py crownfang install    # copy Luau data into src/Content/Rigs (then sync to Studio)
python CreaturePipeline/run.py crownfang all        # build, validate, export, render
```

Set `BLENDER` to the executable if it is not under `C:\Program Files\Blender Foundation\Blender *`.
`CP_CLIPS='{"Run":[1,4,7]}'` picks the clip frames rendered by `render`.

## Add a creature (existing rig family)

1. Copy `creatures/crownfang.py` to `creatures/<name>.py`. Set `NAME`, `FAMILY`, `PALETTE`, `PIVOTS` (joint positions),
   `MOTION` (design speeds, stride, bob, lean, roar jaw, tail swing), `FX` anchors and `build(b)`.
2. `build(b)` only places shapes on bones: `b.box`, `b.prism`, `b.spike`, `b.cyl`, `b.gem`, `b.line`, `b.trim`, `b.bricks`.
   Pass `mirror=True` to copy a left-side shape to the right bone. Coordinates are `(x, forward, up)`, feet at z = 0.
3. Run `build`, `render`, look at `exports/<name>/preview/*.png`, iterate on the spec. `validate` must pass.

## Add a rig family

Create `rigs/<family>.py` with `BONES` (name, parent), `ROLES`, `FAMILY`, then `animations/<family>.py` exporting `CLIPS`
(factories returning `name, duration, key_step, loop, fn, events`). Clip names `Idle`, `Walk`, `Run` are required by
`validate`; `Alert`, `Attack` are used by the game's guardian state machine. Further clips (Happy, Petting, Hatching,
Sleeping, Special) follow the same factory shape and are exported automatically.

## Materials and palette

Every palette entry is a slot. Slots named `glow*` become Neon parts; the rest are vertex-coloured SmoothPlastic.
Colours are baked per vertex in Blender (palette x per-shape jitter x ambient occlusion x height gradient) and quantized
to 5 bits per channel. No textures, so there is nothing to upload and no texture memory cost.

## What ships to the game

`install` writes `src/Content/Rigs/<Name>.luau` (parts, joints, FX anchors, clip list) plus `<Name>/Mesh*.luau`
(geometry, split under the 200k-character script limit) and `<Name>/Clips.luau` (sampled Motor6D transforms).
`src/Content/Rig.luau` bakes the geometry with `EditableMesh` at runtime, builds the Motor6D chain, runs the clips and
creates the particle effects, attached to the FX anchors (CrownEmbers, TailEmbers, BackEmbers, Dust, Roar, Impact,
GemLight). Blender holds geometry and animation only; runtime FX, sounds and mutations stay in Luau.
`Content.Models` routes any model with a matching `Content.Rigs.<Key>` module to `Rig`. The FBX is a Studio-import
fallback and is not used at runtime.

## Syncing to Studio without Rojo

Serve the repo locally and let Studio pull the sources (Edit mode, `HttpService` enabled for the command bar):

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory .
```

Then in Studio's command bar or an MCP `execute_luau` call, for each module: `inst.Source = HttpService:GetAsync("http://127.0.0.1:8765/src/...")`.
Stop the server afterwards.

## Limits

* Rigid segmented rig (one MeshPart per bone and material class); no skinned deformation, matching the blocky art style.
* Only the `theropod` family exists. Other families need their own `rigs/` and `animations/` modules.
* FBX export works, but Roblox's importer was not run against it; the runtime path does not need it.
