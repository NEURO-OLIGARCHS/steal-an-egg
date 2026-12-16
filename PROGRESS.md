# Progress

## Developer-approved

- The six ValorDoesRB review models were approved as the visual benchmark. The remaining imports have technical verification only.

- Wickwing's original Blender rebuild was approved after front and back review in Studio.
- Aim for roughly four seconds for a normal hatch. Game Feel videos and developer feedback guide presentation. Art and final polish await review.

## Implemented

- Studio Play only: F4 toggles walk speed override/reset, one-hit mining and pet spawning by display name or stable key. The server checks IsStudio. Studio profiles and leaderboards remain temporary.

- All 11 biome rosters now use 39 Creator Store replacements and 27 retained visuals. Display names changed for 25 slots. IDs, ranks, odds, motion profiles and guardian keys are unchanged. See ASSET_CATALOG.md for attribution.

- 11 biomes, 17 economy ranks, geometric progression, scheduled Starfall and tiered drilling. Balance and content locations are in PROJECT_MAP.md.
- Server-owned loot, pickup, pursuit, extraction, free ranch placement, sales, runes and collection rewards. Saved IDs remain stable. Live hatch timing is about 4 s, with 1.85 s added from ×25. Gold and Crystal apply to the visible mesh.
- Physical owner-validated upgrade signs, centered treadmill entry, sliding Speed HUD, hit lanes, route guidance and rear drill grip. Phase history is in CHANGELOG.md.
- Bumble and Surge drills, rigged Crownfang and Grand Morel, and layered hatch audio. Asset details are in ASSET_CATALOG.md.

## Technically verified

- F4 open/close, speed 96 and reset, high-HP single-hit mining, spawn by Enter and button, plaza pickup and clean session restart passed in Studio Play.

- Studio Play loaded all 66 biome pets, ran scale and pose checks, and checked Metal and Glass finishes on all 39 replacements. Server bounds and 11 guardian keys verified. BalanceCheck passed in Edit. Saved locally after stopping Play. See reviews/Biomes01-06.jpg and reviews/Biomes07-11.jpg.

- Solo Studio covered mining through extraction, placement, protected sales, claims, shop purchases, treadmills and guardian returns. BalanceCheck passed after expansion. The normal Golden Dewdrop hatch took 4.01 s. ×50 was simulated.
- Solo Studio verified both held drill models and tested rig clips and scripted chases. Later-tier drill cards and real Crownfang/Grand Morel captures remain unchecked.
- Audio fixtures completed 34/34 cues across ×1 and ×25. After balancing, mining through ×5 completed 20/20 cues and the motor stopped. Studio mirrors were verified and saved locally. Solo verification uses temporary profiles.

## Needs polish and review

- Review longer tails and wing clearance in crowded ranches. ServerStorage.PetReview retains the six approved reference models.

- The 44-creature contact sheet records the prepared roster before selective polish. Acacia Quill received a sculpted face and Thimblewool received raised fleece details.
- Review egg break and sustained sound comfort, lighting, run and hold poses, ranch spacing, treadmill feel, boards and menu readability. See reviews/ and REFERENCES.md.
- Review expansion art and the grey marble in Marble Sanctum, Crownfang's red palette and leaf cape, and Grand Morel's cap, face, scale and slam. Guardians 3–11 still use older sculpts.

## Deferred

- Add direct selection among loose creatures. Pickup currently selects the nearest eligible one.
- Expand species only at comparable quality and add missing rig families as needed. Cube remains paused after the reactivation test rejection.
- Measure real upgrade intervals, travel and late escapes. Improve late drill silhouettes and menu exit transitions. The balance simulation assumes successful trips and first-listed drops.
- Remove Starfall's fixed board fallback, version content separately from profiles, decouple positional upgrade IDs, bound mesh cache growth and test 50+ biomes. Scene changes require an Edit rebuild.
- Dedicated bat slot and extension interfaces for global encounters, fusion and Rebirth remain future scope. Bounce uses its own HUD action.
- Verify all eight spawn routes, mixed inputs, mobile graphics and memory, touch signs, avatar proportions, hatch latency, stacked runes, dense roaming and multiplayer pickup, extraction, pursuit, Bounce, claims and stale sales.
- Verify published Mesh and Image APIs, FBX import, streaming return trips, petting, giant variants and full-duration Starfall at normal HP.
- Verify live v3 migration, leases, shutdown saves, placement and milestone persistence, reconnects and full global rank boards.
