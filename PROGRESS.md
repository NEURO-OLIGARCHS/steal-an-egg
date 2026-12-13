# Progress — master prompt audit · 2026-12-13

Read-only MCP inspection of the running local Play session. One player, streaming enabled, HUD present, six biomes, 90 deposits, six guardians and eight pens. All 32 project scripts matched src after whitespace normalization. Four Cube mesh and texture pairs and nine sculpture modules are present. No new gameplay tests in this audit.

## Gameplay & UX Polish — 2026-12-13

- [x] Expanded the plaza to 196 × 140 studs, widened aisles and moved spawn to each assigned gate. See reviews/PlazaPolish.jpg.
- [x] Simultaneous drill and pickup actions. E drills, Q collects when both are available. Q during a reveal shortens remaining time once on the server. Solo timing was 0.65 s for a 1.15 s hatch.
- [x] Apply Golden and Crystal to visible sculpt clones and scale carry height by size. Client test overrides confirmed Metal at 2.28 studs and Glass at 4.36 studs on Dewdrop.
- [x] Recheck Rune offers on extraction, ranch changes and choice. Play verified first placement and third rescue with two temporary low-HP deposits. No test overrides saved.
- [ ] Check all eight spawn routes, mixed device controls, repeated accelerations under latency and stacked Rune offers. Rebaseline travel times after changing plaza distances. Previous simulations below predate this layout.
- [ ] Add direct selection among multiple loose pets. Pickup currently selects the nearest eligible one.

## Implemented for the current scope

- [x] §§2–6, 22 — Direct MCP workflow, preserved textured models, original painted meshes, six biome definitions with scenery, lighting and audio. 20 reviewed local-only reference hashes. Art and prompts in ASSET_CATALOG.md, captures in reviews/.
- [x] §§7–14 — Manual and automatic drilling, staged damage, local HP, timed hatch, 35 s pickup window, staggered refill, pickup-triggered pursuit, reserved recovery, extraction, ranch placement and income. Personal belts, jump exit, slow mode and trails.
- [x] §§15–19 — Three geometric economy phases, decimal arithmetic, shops, 48-slot pack, locks and protected sales, biome index, one-time claims, three-choice Runes and scheduled Starfall with cleanup.

Prior evidence includes solo recovery and re-pickup, placement, pack protection, claims, Bedrock echo and accelerated Starfall with a reduced-HP test fossil. BalanceCheck modeled drills 2/7/12 at 15 s, 10m 57s and 44m 01s. Accelerated final drill took 14m 28s. These are simulations.

## Partial implementation and known issues

- [ ] §§3–6, 11 — Two species per biome plus Eclipse. Expand toward 8–12 only at comparable quality. Nine models use vertex colors and whole-body motion. Guardians reuse species art. Cube remains paused after the single clean post-reactivation rejection. No retries or source uploads.

- [ ] §§15–17 — Measure real purchase intervals. BalanceCheck assumes successful trips, first listed drops and fossil IDs equal to ranks. Improve late drill silhouettes and menu closing transitions.
- [ ] §§19–20 — Remove the fixed Starfall board fallback when events are disabled. Version content independently of profiles, decouple positional upgrade IDs, bound mesh cache growth and test 50+ biomes. Scene changes still require an Edit rebuild.

## Missing

- [ ] §§12, 16 — No dedicated bat hotbar slot. Bounce is a separate HUD action.
- [ ] §§19–20 — No dedicated extension interfaces for global encounters, fusion or Rebirth. Future scope only.

## Implemented but not verified under target conditions

- [ ] §§12, 16, 21, 23 — Test simultaneous pickup, guardian targeting, Bounce, repeated claims, stale sales and reconnects with multiple clients.
- [ ] §§17, 21 — Verify published v3 migration, lease conflicts, shutdown saves and global rankings. Studio uses temporary profiles and session scores.
- [ ] §§4, 11, 14, 17, 19–20 — Verify published Mesh / Image APIs, mobile memory, streaming return trips, touch controls, petting, giant variants and a full-duration Starfall at normal HP.