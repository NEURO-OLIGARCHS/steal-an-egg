# Changelog

## 2026-12-16

- Balanced mining debris and hatch rebounds. Preloaded effects finish independently. Rare reveals add staggered notes at lower per-note levels.

- Reworked hatch hops, ground arcs, color charge, star glints, reveal silhouette, debris and short audio cues. Rolls of ×25 and higher hold for 1.85 extra seconds.

- Added Grand Morel, the Freak Valley guardian, authored with CreaturePipeline (new `biped` rig family with a free Crest bone for caps and hats, 24 bones, 5,076 triangles, Idle/Walk/Run/Alert/Attack). It replaces the Pompom sculpture as guardian 2 (biome `guardian="GrandMorel"`, height unchanged); mechanics are untouched.
- Content/Rig effects are now data-driven: a creature spec can carry STYLE (ambient emitters with idle/alert/chase rates, dust, roar and impact colours, light levels). Crownfang keeps its ember look through built-in defaults.
- Fixed the render camera in CreaturePipeline: clip preview frames had drifted because a loop variable overwrote the camera scale. Contact sheets now crop every frame of a clip to a common framing.
- CreaturePipeline now has one entry point: `python CreaturePipeline/run.py ship <name>` (build, validate, export, render, install, per-clip contact sheets and a Studio sync script, about 40 s) plus `new <Name>` to scaffold a creature spec, `serve` and `list`. Render cameras scale with creature height and clip frames are chosen automatically.
- Fixed Crownfang freezing a few seconds after load: Content/Rig kept per-model state in a weak-keyed table, and Luau collected the model wrapper, so Rig.update silently stopped. The table is now strong and cleared on Destroying. Checked over 35 s of idle in Play.
- Added CreaturePipeline/, a local Blender + Python pipeline (spec -> meshes, rig, baked vertex colours, animation clips -> validation -> Luau/FBX export -> install). Includes a theropod rig family with Idle, Walk, Run, Alert and Attack clips, a validator (budgets, skin weights, materials, loop continuity, ground contact) and a README.
- Added Crownfang, a fully authored Primal Jungle guardian (13,190 triangles, 27 bones, glow gem/crown/tail flame, leaf cape), replacing the Emberjaw sculpture as guardian 1 (biome height 14). New runtime module Content/Rig (baking, Motor6D rig, clip player, dust, embers, roar ring, gem light) and Content/Rigs data. Models routes rigged creatures to Rig; Motion drives Rig.update from the existing guardian state machine and plays step, roar and impact sounds from clip events. Gameplay mechanics, hitboxes and chase logic are unchanged.

- Replaced the second drill (Surge) with a Blender model: navy barrel with armor plates and glowing energy veins, side capacitors, a white core in a crystal frame, a voxel front ring and a spinning bit with three swept helical flutes edged in neon. Built by tools/BuildSurge.py, exported by tools/ExportDrill.py (now shared by both drills) into Content/Tools/Surge.luau.
- Surge carries four Blender particle emitters (core and body sparks, tip sparks, tip shards) plus a core PointLight. Core and body sparks keep a share of their rate while the drill is held (Idle). The Motion controller raises rates and light while drilling and turns everything off with FX Low.
- Emitters now have their own position and box in the export, so Bumble was re-exported with the new format. ToolMesh warms both drills at client start.
- Replaced the first drill (Bumble) with a model authored in Blender. Its geometry is exported by tools/ExportDrill.py into Content/Tools/Bumble.luau and baked at client start by Content/ToolMesh with EditableMesh. The bit stays a separate spinning Rotor. Other drills are unchanged.
- Added the drill's spark and chip particles from the Blender emitters (SparkEmitterBit, SparkEmitterTip, SparkEmitterTip2). The exporter writes their rates, lifetimes, speeds, gravity and colors into `fx`, ToolMesh builds ParticleEmitters from them, and Motion turns them on while the drill works. They stay off with FX Low.

## 2026-12-15

- Added five biomes after Celestial Kingdom: Sunbaked Savanna, Frostpine Hollow, Marble Sanctum, Neon Circuit and Gilded Vault. They bring ten painted sculpts (IDs 28–37), five guardians, deposits 14–23, egg palettes and styles, free ambience loops, themed scenery, entrance gates with nameplates and an aurora.
- Extended the economy to 17 drill and treadmill ranks with the drills Mirage, Rime, Halo, Voltage and Midas, a 13–17 phase and a walk cap of 100. Added an optional per-deposit HP percent.
- The run animation now speeds up with walk speed in the field and on the treadmill.
- Rebuilt the egg break with a wind-up, glowing zigzag fissures and palette-tinted shell plates, lining and lid with physics, plus a core flash, light pillar and rays.
- Fixed a drill shop crash for drills past rarity six. BalanceCheck now looks up deposits by rank.
- Added DOCUMENTATION.md, a full English game reference.

## 2026-12-14

- Reworked mineral surfaces, threshold fractures, drilling audio and stone fragmentation. Fixed stale guardian poses when returning past 180 studs.

- Progression and game feel — weighted rarity, continuous luck count, three physical egg sizes, revised Jungle and Valley pacing, Index payouts, run effects and target-only APM chase music.

- Gameplay & UX Fixes — removed hatch acceleration, fixed belt reentry, smoothed guardian presentation, added balance-aware drill locks and replaced chevrons with a flowing route.

- Gameplay & Game Feel V2 — contextual Speed HUD, full-belt alignment and exit, four animated damage lanes, and client-side terrain chevrons for existing objectives.

- Fixed overlapping environment faces, revised sunlight and added subtle airborne particles.
- Added rear-grip drill handling, scattered fossil placement and physical cash upgrade signs.
- Staged the server-determined luck reveal through timed tiers. Preserved the four-second hatch and player acceleration.

## 2026-12-13

- Expanded to six configurable biomes with ambient loops, new guardians, themed fossil shells and landmarks. Preserved all four textured Cube models. Added nine painted mesh designs.
- Added drilling automation, Bedrock echoes, bounded fragment displacement, rarity-dependent reveals, sizes, pet interactions and server-controlled Bounce.
- Added 48-slot inventory, protected sales, scrolling collection sections, discovery rewards, leaderboards and the Starfall guest.
- Preserved legacy IDs in profile v3. Updated geometric progression checks for the longer world.
- Cataloged 20 reference hashes for local use. Recorded asset IDs, prompts, visual reviews and generation limits.
- Gameplay & UX Polish widened the plaza, moved personal spawns, separated pickup from mining, added server-timed hatch acceleration and corrected carry scale, sculpt mutations and Rune checks.
- Rebuilt eggs, layered deposits and the four-second hatch. Added spring beats, bounded acceleration and brief finder priority.
- Doubled plaza dimensions, enlarged all eight ranches and added saved free placement, exterior treadmills and physical rankings.
- Added individual drill ownership, consolidated Ranch controls, Equip Best and Index speed rewards. Improved drill grip and replaced full-body petting with arm IK.
- Added size-aware ranch placement, roaming and social reactions. Refined ranch surfaces, treadmills and physical ranking boards.
- Introduced server luck tiers, giant shell growth, reward-specific effects, quieter impact envelopes and tool-only recoil.
- Rebalanced training and pursuit. Added once-per-biome milestones, persistent SpeedAwards and updated BalanceCheck routes.
