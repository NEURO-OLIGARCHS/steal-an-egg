# Progress · 2026-12-16

## Developer-approved

The developer set a target of roughly four seconds for a normal hatch. See GAME_DESIGN.md. No sign-off on the finished egg sequence or provisional creature art is recorded. The developer requested five new locations, a speed-scaled run animation, a much better egg break and full English documentation. No approval of the results is recorded yet.

## Needs polish

- [ ] Developer review of Grand Morel (cap proportions, face readability, slam animation, scale against the biome). Guardians of biomes 3-11 still use the older sculptures.

- [ ] Developer review of Crownfang art and animation (silhouette, red-heavy palette, thin leaf cape). Other rig families (quadruped, biped, winged, floating, soft-body) and the other biome guardians are not built.

- [ ] Developer review of the five new biomes, their ten sculpts and guardians, the new egg break and the run cadence. Marble Sanctum's marble reads slightly grey.

- [ ] Review the final lighting and run pose with the developer. Target-device graphics, other avatar proportions, touch sign interaction and extraction under multiplayer load are unverified.

- [ ] Developer review of eggs, sound mix, ranch spacing, treadmill feel, boards, menu readability and poses. Studio captures are in reviews/.

## Implemented

- [x] Reference-driven hatch presentation with short layered cues, four-second standard timing and a 5.85 s sequence at ×25+. Server draw unchanged.

- [x] Grand Morel (Freak Valley guardian) via CreaturePipeline, new biped rig family. 5,076 triangles, 24 bones, 27 runtime parts, Idle/Walk/Run/Alert/Attack, teal and pink spore effects. Technical verification: validator 0 errors; solo Play in Studio checked idle (35 s of motion), Alert, and a scripted chase with a clean console; Crownfang re-checked after the Rig effect refactor (preview: CreaturePipeline/exports/grandmorel/preview.png). Not verified: real server chase and catch, multiplayer, mobile, FBX import, published Mesh APIs. Developer approval pending.
- [x] Crownfang (Primal Jungle guardian) and CreaturePipeline. Fully Blender-authored rigged guardian: 13,190 triangles, 27 bones, 40 runtime parts, vertex colours, glow gem/crown/tail flame, Idle/Walk/Run/Alert/Attack clips and runtime FX, integrated through Content/Rig with unchanged guardian mechanics. Pipeline (build, validate, export, render, install) documented in CreaturePipeline/README.md. Technical verification: validator 0 errors; solo Play in Studio checked idle, Alert, Attack and a scripted 14 st/s chase with a clean console (preview: CreaturePipeline/exports/crownfang/preview.png). Not verified: multiplayer, mobile, FBX import into Studio, published-game Mesh APIs, real chase from the Guardians server script. Developer approval pending.
- [x] Surge (drill 2) from Blender, with idle and drilling sparks, a core light and a spinning swept-helix bit, 4,934 triangles in ten material groups. Same hold point and aim as Bumble. Developer approval pending.
- [x] Bumble drill from Blender — 53 meshes, 2,104 triangles in eight material groups, baked at runtime with its three Blender particle emitters (bit sparks, chips, gold sparks), used in hand and in the hotbar and shop cards. Falls back to the procedural drill if the Mesh APIs are unavailable. Developer approval pending.

- [x] Expansion — biomes 7–11 with 10 sculpts, deposits 14–23, 17 economy ranks, walk cap 100, speed-scaled run cadence, rebuilt egg shatter, drill shop rarity cap and DOCUMENTATION.md.

- [x] Mining Feedback — matte mineral shells, projected 75/50/25% fractures, debris, shared drill loop and limited stone impacts. Guardian returns now continue beyond visual range.

- [x] Progression and rewards — three physical egg sizes with conditional pet sizes, weighted species odds, animated luck count, Index cash, early biome pacing, training curve, sprint effects and local chase music. Existing Giant IDs remain valid.

- [x] Gameplay & UX Fixes — shared belt contact without exit latches, smooth guardian poses, fixed hatch duration, live drill affordability and flowing route ribbon. Supersedes earlier acceleration and reentry behavior.

- [x] Gameplay & Game Feel V2 — sliding Speed HUD, predicted full-belt alignment, server contact checks and footprint-based reentry. Four screen-space hit lanes and pooled ground chevrons follow existing objectives.

- [x] World Polish — fixed coplanar faces at the shop awnings, cliff seams, landscaping and ranch corners. Added warm sunlight, soft shadows and restrained airborne particles.
- [x] Rear drill grip tracks the animated hand with idle and movement poses. Ranch and treadmill cash upgrades moved to owner-validated wooden signs.
- [x] Six biomes with nine scattered fossils each. Jungle sites start at least 50 studs from safety. Guardian posts and respawn pacing updated.
- [x] Hatches now step from ×1 toward the actual server roll before the reveal. Early cues retain the ordinary four-second rhythm, with stronger color, sound and growth for rare outcomes.

- [x] Game Feel polish — size-aware placement and snapping, persisted home anchors, server-planned resident walks, greetings and pet reactions. Tiled ranches and illuminated fences, treadmills, enlarged standings.
- [x] Server luck ×1–100 with fixed rewards, varied hatches and giant growth. Drilling uses short filtered impacts, dust, fractures and recoil. Milestones at 30, 400, 3K, 24K and 216K with one-time confetti and chimes.

- [x] 1. Layered deposits and stepped eggs, four-second spring hatch, brief finder protection.
- [x] 2. Plaza 392 × 280 with eight 68 × 58 ranches, free placement and exterior treadmills. Face a clear spot on your lawn to place.
- [x] 3. Physical scrolling boards with a personal row, explicit session mode and a dash for unknown ranks. Independent drill purchases.
- [x] 4. Four HUD entries, physical shops, Ranch tabs, manual placement, removal, swaps, protected sales, Equip Best and Index speed + cash. No premium transactions.
- [x] 5. Hand-centered drill pose and arm-only petting.
- [x] Earlier Gameplay & UX Polish — Separated drilling and pickup, added hatch acceleration, applied mutations to visible sculpt clones, scaled carried pets and added Rune checks on extraction, ranch changes and choice.
- [x] §§2–6, 22 — Direct MCP workflow, preserved textured models, original painted meshes, six biome definitions with scenery, lighting and audio. 20 reviewed local-only reference hashes. Art and prompts in ASSET_CATALOG.md, captures in reviews/.
- [x] §§7–14 — Manual and automatic drilling, staged damage, local HP, timed hatch, 35 s pickup window, staggered refill, pickup-triggered pursuit, reserved recovery, extraction, ranch placement and income. Personal belts, jump exit, slow mode and trails.
- [x] §§15–19 — Three geometric economy phases, decimal arithmetic, shops, 48-slot pack, locks and protected sales, biome index, one-time claims, three-choice Runes and scheduled Starfall with cleanup.

## Technically verified

Hatch presentation, solo Studio. Timed ×1 Golden Dewdrop at 4.01 s from final hit to spawn and checked pickup UI. Previewed ×50 through a simulated Hit. Local place saved, Motion and Balance matched disk. Listening fatigue, mobile and developer review pending.

Surge drill 2, solo Studio. Held model built with 10 MeshParts, 4 emitters and 1 light, shown in the hotbar, drilled two deposits with the ray, sparks and light. Console clean, six touched runtime sources matched src, place saved. Tier was forced to 2 from the server for the test and the shop card for drill 2 was not inspected. Multiplayer, mobile and published Mesh / Image APIs unverified.

Blender Bumble drill, solo Studio. Place saved locally, four touched runtime sources matched src. Developer review pending.
- Baked in 0.02 s. Bounds 2.01 × 2.735 × 4.51 studs match the .blend, with the tip at −1.8 (aim point −1.875). Held at scale 0.7 with eight MeshParts, shown in the hotbar, drilled a Raptor deposit from 152 to 17 HP with damage numbers and cracks. Console clean. The shop card and the faster tiers 2–17 were not separately inspected. Multiplayer, mobile and published Mesh / Image APIs unverified.

Expansion, solo Studio. Fixtures removed, place saved locally, 21 touched runtime sources matched src. Developer review pending.
- BalanceCheck passed. Walk at each new recommendation beats its guardian: 66.7/65.4, 73.6/72.3, 80.5/79.2, 87.2/86.0, 94.0/92.9. BuildWorld produced 11 biome folders and 11 guardians.
- Play with a late-game fixture: walk 94.4 and a run track at 3.20 under real input (1.12 at 18). A real Sun Relic hatch produced a Mythic Scarabold with the full shatter. The Index showed all 11 sections and the drill shop all 17 drills after the rarity fix. Multiplayer, mobile and published Mesh / Image APIs unverified.

Mining Feedback, solo Studio. Fixtures removed, four runtime mirrors matched, saved locally. Developer review pending.
- Reproduced guardian 3 idle at server Z −388 but drawn at −155. After cancellation the client followed the full return to −388 at 250 studs from camera. All six passed extraction, interrupted return and capture simulations (18 cases).
- Checked 54 mineral shells, staged fractures (reviews/Fractures.jpg), real drilling and direct 26 → 4 HP. Across 35 rapid synthetic hits one motor start and nine cracks in 3.5 s. Three simultaneous breaks shared one impact and debris cue. Multiplayer and listening comfort unverified.

Progression, solo Studio. Fixtures removed, saved locally, nine runtime sources matched disk. Developer review pending.
- Enumerated 10,000 luck slots. 30,000 size trials, 5,000 Fernheart rolls per tier. BalanceCheck passed. First +2 training raised movement from 18 to 21.26. Verified Slow, FOV, cadence, $837 from claims 2–3 and duplicate rejection.
- Controlled ×100 Rainbow, extraction, capture, target music playback and background recovery. See EggScale and LuckV3 for staged views. Multiplayer, mobile and subjective mix unverified.

Gameplay & UX Fixes, solo Studio. Fixtures removed, six sources matched disk, saved locally. Developer review pending.
- Console, sides and rear corner started a loaded run track in 50–71 ms. Checked centering, alternating leg poses, short-step recovery, AFK gain, walk and jump exits. See RunV3.
- Normal hatch 4.01 s, pickup and chase. 14 authoritative pose changes, 49/49 moving frames over 0.8 s. Guardian is a single body.
- $1,000 bought tier 4 directly for $681, tier 5 rejected. Checked $680 lock and obstacle rerouting. See ShopV3 and FlowV3. Mobile and network load untested.

Gameplay & Game Feel V2, solo Studio. Play fixtures cleared, local place saved in Edit, five runtime sources matched disk. Developer review pending.
- Rear entry to visible HUD in 0.15 s on one approach. Centered facing −Z, idle gains, S exit, reentry and jump release verified. See BeltV2.jpg.
- Real hit 35 → 30 HP. Rapid simulated Hit events including crits checked visually in HitsV2.jpg. RouteV2.jpg shows spawn guidance. Temporary 20-stud obstacle caused 13.4 studs lateral deviation. Route hidden past the line. Mobile and multiplayer untested.

World Polish, solo Studio. Local place reopened and saved in Edit. Nine touched or related runtime scripts matched disk.
- Geometry scan found zero matching overlapping faces in the final checked set of rectangular Parts outside fossil and guardian models. Strafing samples recorded by the shops. See WorldBefore, WorldAfter, StrafeLeft and StrafeRight.
- One avatar at 18 studs per second showed zero forearm overlap in 73 motion samples. Compared the earlier build at 64/64 overlaps and checked both side and front poses. See DrillRun and DrillReverse.
- Clicked both physical cash buttons. Ranch went from level 1 to 2 for $112, treadmill from level 1 to 2 for $14. Remote attempt rejected. Final Play checked unobscured price and two-sided UI. See UpgradeSignsFinal.
- Counted 54 fossils and 24.14 studs minimum spacing in the built scene. Nearest jungle deposit at 61.14 studs. Observed a respawn at 50.65 and a 3.45-second return while the guardian chased.
- Test roll ×100 displayed ×1 → ×2 → ×5 → ×10 → ×25 → ×100. Final tier arrived at 3.24 s, matching Giant reward at 4.05 s. Early Q kept the order and revealed at 2.93 s. Fixtures removed. See LuckStart, LuckMiddle and LuckHundred.


Current Game Feel build, solo Studio. Fixtures removed. Local place saved. All 16 compared runtime sources matched disk.
- With two residents, 2,491/3,575 grid points passed raw placement vs 1,806 before snapping changes. Placed at X −28, observed walking and greetings, petted a roaming animal. See RanchLife.jpg.
- 100,000 seeded rolls without Prism produced 9,634 mutations, 679 giants and 8 ×100 rolls. Controlled ×25 Golden Giant matched the preselected size and mutation at 4.03 s and 2.82 s with early Q. Clean profile mining, pickup and extraction passed. See FieldHatch, LuckAtPlay, GiantReveal and DrillTouch.
- One notification crossing 400. JSON round trip preserved earned milestones. Belt gain, alignment and jump exit verified. Checked boards at ~46 studs with normal 16-stud camera. See SpeedGoal, BeltPolish and BoardWalk.
- BalanceCheck passed including placement and luck assertions. See GAME_DESIGN.md for updated travel and training estimates.

Previous UX update

Solo Studio Play, 2026-12-13. Saved locally after restoring normal profile logic. Ten changed runtime scripts matched disk.
- Sunstone checked before rollout to 90 deposits. Measured 4.02 s normal and 2.87 s with Q. See SunstoneBefore, SunstoneAfter, AmberMining, Hop, Bloom and Pop.
- Checked 12 locations through a JSON round trip, bounds, spacing, manual placement, belt gain and jump exit. See WideRanch and Treadmill.
- Bought tier 3 directly and re-equipped tiers 1 and 3 without cost. Migrated legacy tier 3 to tiers 1–3. See Standings for session scores.
- Temporary profile tests covered best 3 of 4 ($228/s), stale and protected sale rejection, removal, sale, duplicate claim rejection and field access. See RanchMenu and FieldIndex.
- No torso/head overlap in 30 idle + 30 drilling frames on one R15 rig. Stationary petting samples showed zero root displacement. Upper torso vertical excursion fell from 0.978 to 0.00032 studs. See DrillGrip and Petting.

Earlier checks

- Prior single-player MCP inspection found streaming enabled, HUD present, six biomes, 90 deposits, six guardians, eight pens, four Cube models and nine sculpts. All 32 project scripts matched src after whitespace normalization.
- Solo Play covered E drilling alongside Q pickup, recovery, placement, protected sales, claims, Bedrock echo and the previous hatch timings. Test overrides confirmed Metal at 2.28 studs and Glass at 4.36 studs on Dewdrop. First placement, third rescue and accelerated Starfall used temporary test conditions. See reviews/PlazaPolish.jpg.
- Pre-expansion simulations reached drills 2/7/12 at 15 s, 10m 57s and 44m 01s. Accelerated final drill took 14m 28s.

## Deferred

These items require a relevant developer request.

### Remaining polish and implementation

- [ ] Add direct selection among multiple loose pets. Pickup currently selects the nearest eligible one.
- [ ] §§3–6, 11 — Two species per biome plus Eclipse. Expand toward 8–12 only at comparable quality. Nine models use vertex colors and whole-body motion. Guardians reuse species art. Cube remains paused after the single clean post-reactivation rejection. No retries or source uploads.
- [ ] §§15–17 — Measure real purchase intervals. BalanceCheck assumes successful trips and first listed drops. Improve late drill silhouettes and menu closing transitions.
- [ ] §§19–20 — Remove the fixed Starfall board fallback when events are disabled. Version content independently of profiles, decouple positional upgrade IDs, bound mesh cache growth and test 50+ biomes. Scene changes still require an Edit rebuild.
- [ ] §§12, 16 — No dedicated bat hotbar slot. Bounce is a separate HUD action.
- [ ] §§19–20 — No dedicated extension interfaces for global encounters, fusion or Rebirth. Future scope only.

### Verification under target conditions

- [ ] Test dense roaming with multiple owners, long-session sound comfort, milestone persistence after a live rejoin and mobile label clearance.

- [ ] Check all eight spawn routes, mixed device controls, hatch timing under latency and stacked Rune offers. Measure actual travel and late guardian escape times.
- [ ] §§12, 16, 21, 23 — Test simultaneous pickup, guardian targeting, Bounce, repeated claims, stale sales and reconnects with multiple clients.
- [ ] §§17, 21 — Verify published v3 migration, lease conflicts, shutdown saves, placement persistence across joins and global ranks including scrolling with a full board. Studio uses temporary profiles and session scores.
- [ ] §§4, 11, 14, 17, 19–20 — Verify published Mesh / Image APIs, mobile memory, streaming return trips, touch controls, petting, giant variants and a full-duration Starfall at normal HP.