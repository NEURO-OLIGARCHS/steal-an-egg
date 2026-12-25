# Biome eggs

Use the local place via Studio MCP. Existing designs work after checkout without Blender or temporary files. Use a disposable place copy for unapproved art.

1. **Reuse.** Start with the approved reviews and the relevant biome module. Register each stable ID once in `src/Content/EggVisuals.luau`. Use a unique export name. Call `Egg.build(script,name,tint,glint)` from the biome module for the shared mesh, rock and mask helpers. Keep distinctive silhouettes, colors and decorations in that module. Reuse `Heart` for the hatch, `Mossy` for breakup, `Ivy/Lotus/Monarch/Feather` for movement and `Ice` for neon. OreVisuals handles template caching, distance, reduced FX, mobile and hits. Select pollen, sand or gold, optional bob and wing motion in the registry.
2. **Import only changes.** Mirror sources into Edit without replacing children. For geometry changes use the existing Blender scripts from the repo root, e.g. `blender -b -P tools/Oasis/Eggs.py -- Scarab` or `blender -b -P tools/Jungle/Eggs.py`. Run `python tools/Eggs/Import.py Ancient Fern` with the changed export names. Pass the complete stdout of a successful run directly as one Edit execute_luau command, without displaying the JSON. Use a high enough output limit to avoid truncation. Python 3 standard library only. Import reads the Blender temporary exports, resolves modules, skips unchanged values and splits new data into head and Tail. Save the place with the sources after approval.
3. **Before Play.** Run `tools/Eggs/Check.luau` in Edit. It checks fresh copies of the configurations, active IDs, Normal/Large odds, pools, species, HP and mesh indices. Check Output for the underlying error on a failed require. Fix and rerun in Edit. Run BalanceCheck for progression changes.
4. **One Play session.** Run the same check on Server before mining. It samples 6,000 rolls and 600 site replacements per configured biome. Run `tools/Eggs/Preview.luau` on Client. Limit ids for large batches to avoid loading unrelated meshes. It tests both sizes, motion, damage, hatch shell, FX Low and culling. For gameplay changes also drill, hatch and verify a real respawn. Use biome income checks when tuning rewards.
5. **Review.** Normal left, Large right. Select with `workspace.EggReview:SetAttribute("Kind",id)`, wait 1.3 seconds, then capture the Client view once per changed design. Keep the viewport fixed. For MCP camera arguments use x = 110 times the zero-based index in the returned sorted IDs, position (x+3,4014,36), target (x,4004.7,0), FOV 29. Extra captures only for debugging or verification. Keep one approval image per design in reviews. Destroy EggReview or stop Play to restore the camera and HUD. Stop Play before saving. Record approval separately from test results.

## Special stones

- `tools/Eggs/Special.py` holds the event stones, the Power Egg and the twelve anomalies. Captions and colors live in Content/EggSkins.luau, keyed by the Special attribute. Import with `python tools/Sync.py OUT.json src/Content/EggSkins.luau --into EventEggs --egg Golden --into AnomalyEggs --egg Anomaly1`.

## Full-mesh designs

- Biomes 3 and 5 to 11 use `tools/Eggs/Biomes.py` on top of `tools/Eggs/Kit.py`. The whole scene is one mesh export, without Luau rocks. Add `--preview DIR` for a quick render before importing.
- Group names drive behavior: Heart is the shell, Glow its neon trim that rides along, Ice neon on the pedestal, MossyN breaks away with HP, SpinY/SpinZ turn (odd forward, even backward), Ivy and Lotus sway, West and East are wings.
- Exports are packed as base-91 text. Egg.decode reads both formats.
- Keep a design near 6,500 triangles and below 10,000. Eggs, guardians and drills share the client EditableMesh budget.
- To import many designs or sources without pasting them, run `python tools/Eggs/Bundle.py OUT.json Velvet Dune --src src/Motion.luau=ReplicatedStorage.Motion`, then `tools/Eggs/Unbundle.luau` in Edit and pick the file in the dialog. Checksums are verified before anything is applied.
- Preview.luau holds every listed design at once. Keep batches to four or fewer IDs.
