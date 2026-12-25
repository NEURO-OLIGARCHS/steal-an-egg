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

## One command

```powershell
python CreaturePipeline/run.py new Dragonling          # scaffold creatures/dragonling.py (family theropod)
# author PALETTE / PIVOTS / MOTION / FX / build() in that file (see creatures/crownfang.py)
python CreaturePipeline/run.py ship dragonling         # ~40 s: build, validate, export, render (one front+back preview.png), install, sync script
```

`ship` runs build -> validate -> export -> render -> install -> sync in order and stops at the first failure
(a validation error blocks the export). It prints the triangle/bone/part counts, the clip list and every output path.
Outputs: `exports/<name>/` (Luau data, FBX, validation.json, `preview.png`, `StudioSync.luau`) and `src/Content/Rigs/<Name>/`. `preview.png` is the single review image per creature: front and back views side by side. The project never stores
per-animation screenshots; for a one-off animation check run `run.py <name> debug`, which writes frames and contact
sheets to the system temp folder and prints the path. Fix the spec, run `ship` again.

Other commands: `run.py <name> build|validate|export|render|install|sync|debug` (comma-separated allowed),
`run.py list`, `run.py serve`. Set `BLENDER` if Blender is not under `C:\Program Files\Blender Foundation\Blender *`.
`CP_VIEWS=front34,side,back34,head` adds debug stills (temp folder only).
The export's `luau/` folder is generated locally. Run `export,install` to refresh it and the tracked runtime mirror.

## Wire into the game

1. `run.py serve` in a terminal, then run `exports/<name>/StudioSync.luau` in Studio (Edit, HttpService enabled), e.g. via
   the Studio MCP `execute_luau`. It creates/updates `ReplicatedStorage.Content.Rigs.<Name>` and its modules.
2. Guardian: set `guardian = "<Name>"` and `height = <authored height>` in the biome module in `Content/Biomes`, and replace
   `Workspace.Expedition.Guardians["<zone>"]` with `Specimens.creature("<Name>", cf, height)` plus its label, or set `Sculpture="<Name>"` and `Rigged=true` on the existing post
   (`Content.Models` picks up the rig automatically and `Motion` drives it). Edit `src/` too; stop `serve` and save the place.
3. Check in Play with Studio in the foreground; idle must keep moving for 30+ seconds.

## Add a creature (existing rig family)

1. `run.py new <Name>`. In `creatures/<name>.py` set `PALETTE`, `PIVOTS` (joint positions), `MOTION` (design speeds,
   stride, bob, lean, roar jaw, tail swing), `FX` anchors and `build(b)`.
2. `build(b)` only places shapes on bones: `b.box`, `b.prism`, `b.spike`, `b.cyl`, `b.gem`, `b.line`, `b.trim`, `b.bricks`.
   Pass `mirror=True` to copy a left-side shape to the right bone. Coordinates are `(x, forward, up)`, feet at z = 0.
3. `run.py <name> build,render` for fast art iteration (look at `preview.png`), then `ship`. `validate` must pass.

## Add a rig family

Create `rigs/<family>.py` with `BONES` (name, parent), `ROLES`, `FAMILY`, then `animations/<family>.py` exporting `CLIPS`
(factories returning `name, duration, key_step, loop, fn, events`). Clip names `Idle`, `Walk`, `Run` are required by
`validate`; `Alert`, `Attack` are used by the game's guardian state machine. Further clips (Happy, Petting, Hatching,
Sleeping, Special) follow the same factory shape and are exported automatically.

## Materials and palette

Every palette entry is a slot. Slots named `glow*` become Neon parts; the rest are vertex-coloured SmoothPlastic.
"Texture" here means baked vertex colour plus Roblox material classes (SmoothPlastic / Neon); no image textures are used.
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
* Families that exist: `theropod` (tailed dinosaur/dragon, Crownfang), `biped` (upright stocky walker with a free Crest bone, Grand Morel), `mammoth` (Pyrotusk) and `elephant` (four-leg IK, eyelids, jaw, two-section ears, trunk, drapes and back load, Jadecolossus), `chibi` (big-headed two-legged toys and brutes, `gait` hop, tick or heavy: Marshmallow, Longspring, Frostmaw), `feline` (Regent, Overcharge), `beetle` (tripod gait and opening wing cases, Sunshell) and `skywhale` (hovering, feathered wings, Solstice) and `tyrant` (upright dinosaur with mane, cape and five-part tail, Crowntyrant). Soft-body families still need their own `rigs/` and `animations/` modules.
* `generators/forms.py` adds closed organic and ornamental shapes (ball, tube, ring, cap, plate, jewel, sheet, vein, loft, slab, star, gear, leaf, coil, eye, seam) on top of `blocks.py`. `animations/kit.py` holds spatial leg IK, gait timing and blinks.
* Loop durations must be whole frames at 30 fps (write them as `26 / 30`), or the loop check fails.
* A guardian rig key must differ from every pet key, because `Content.Models` rigs any model whose key has a `Content.Rigs` module.
* Runtime effect look is set per creature in the spec's `STYLE` dict (see creatures/grandmorel.py); without it Content/Rig uses the Crownfang ember look.
* FBX export works, but Roblox's importer was not run against it; the runtime path does not need it.

## Ranch pets

Ranch pets use the guardians' bevel kit, mesh packing and Roblox mesh baker. Original Wickwing geometry lives in `creatures/wickwing.py`. Recipes for CC0 glTF adaptations in `tools/pet_designs.py` specify the licensed base, palette and sculpted detail. Blender bakes neutral stances, vertex colour, and optional rigid leg or wing sections. Shared ranch motion drives those sections.

```powershell
$sources = Join-Path $env:TEMP 'steal-egg-creature-assets'
python CreaturePipeline/tools/fetch_pet_sources.py $sources
& $blender -b --factory-startup --python-exit-code 1 --python CreaturePipeline/tools/build_pets.py -- $sources Wickwing preview
```

A species with its own `creatures/<key>.py` needs no registry entry. The build writes text geometry and the combined preview. Afterwards run `python tools/PackMeshes.py <Key>` to pack it and `python tools/Footprints.py` to copy footprints into the registry. `CP_BLEND=1` also saves an editable scene. Collectible guardians come from `tools/build_guardian_pets.py`.

Set `$blender` to the installed Blender executable. Wickwing uses local geometry and can build without downloading the draft asset sources. Build outputs are in `src/Content/PetMeshes`. Species replaced by ready-made or voxel pets live in `src/Archive/PetMeshes`. The optional front and back stills go to `steal-egg-pet-previews` in the system temp folder. Keep a single combined `exports/pets/<Key>/preview.png` per species. When geometry changes, copy its normalized `footprint` to the species registry and mirror the affected runtime modules in Studio Edit.

## Textured sculpts

`blender -b --factory-startup --python tools/build_sculpt.py -- Key[,Key] [fast]` builds smooth pets from `sculpts/<key>.py`: geometry, painted atlas, `src/Content/PetMeshes/<Key>` and one front/back preview. A section may hold at most 19,000 triangles. Copy the printed footprint to `Content.Creatures`. Files with a leading underscore are shared helpers.
