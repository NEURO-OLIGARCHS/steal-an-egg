# Progress

## Developer-approved

- 2026-12-18. Use the economy proposal as the foundation for the eleven-biome adaptation of Melt an Egg.

- The six ValorDoesRB review models were approved as the visual benchmark. The remaining imports have technical verification only.

- Wickwing's original Blender rebuild was approved after front and back review in Studio.
- Aim for roughly four seconds for a normal hatch. Game Feel videos and developer feedback guide presentation. Art and final polish await review.

## Implemented

- 2026-12-18. Supersedes earlier economy targets. Balance now owns per-species income, deposit weights, claim bases, 17 drill and training ranks, six Trail multipliers and ranch prices. Retired Starfall, preserving IDs and legacy pets. Luck, pursuit and access unchanged.

- 2026-12-18 hatch polish. Motion adds rarity-scaled rays, expanding rings, sparks, shell recoil and a decaying finder camera impulse. Giant and Extra Giant skip the centered size banner.

- 2026-12-18 luck and progression rebalance. Server luck and the visible counter start at exactly 1.00x. Ordinary eggs keep the full range of sizes and mutations through ×512. Ordinary ×1000 rolls Huge or larger and Shadow or better. Vault still guarantees a top-rarity Extra Giant Celestial. Late drill savings targets and mill prices drop 20%. See GAME_DESIGN.md for the 15-biome economy audit.

- 2026-12-17 sign purchase follow-up. Ranch and Treadmill upgrades use the front of the physical signs. The server validates the clicked board against the player's assigned ranch. The ranch menu manages pets.

- 2026-12-17 ranch and hatch pass. The Ranch menu and owned signs buy both upgrades without a proximity check. Owners can place pets at any point on their lawn, including shared spots, subject to ranch capacity. Loose pets use compact rarity and income tags with a 45-second despawn countdown. The clover counter animates through decimal values to the server roll. Ordinary ×1000 odds are 300–956 per million across the current biomes and guarantee an Extra Giant Celestial pet from the egg's top rarity. The v3 profile, content IDs and guaranteed Vault Jackpot remain compatible.

- 2026-12-17 balance pass. Matched the eleven observed Speed recommendations in zone order. Retuned rank income, drills, HP, training, purchases and the existing three Index awards per biome. Regular luck uses a bounded tilt. Vault Jackpot guarantees, Starfall scheduling, server authority, v3 format and the performance pass remain intact. Updated the existing zone signs and all 99 saved HP values. No additional content shipped. See GAME_DESIGN.md for evidence and assumptions, DOCUMENTATION.md for prices.

- 2026-12-17 performance pass. Local streaming target 512 studs, minimum 64. Active guardians stay replicated through return. Clients release streamed visuals and idle meshes, build egg effects near the camera, skip some distant offscreen tool updates and window shop and pack previews. Hit effects use a conservative audience radius. Exact drill price arithmetic now handles projected rank 41 and beyond. No tuning or save format changes.

- Egg update 4 (2026-12-17): Titanic ×12 and Extra Giant ×15 sizes, ground-based pickup reach for big pets (fixes unpickable giants), egg aura spheres removed, x128+ jackpot hatch tier and x1000 grand finale, new licensed hatch sounds, stray generated deer model removed from Workspace. EggMesh now bakes only themes near the player and releases them, fixing invisible guardians 7–11 and sculpt pets caused by the EditableMesh memory budget.

- Egg update 3 (2026-12-17): sizes up to ×9.5 (Giant), higher luck weights with a 6% per-biome boost, luck counter above the egg, shaking/strobing hatch with chained blasts, and a single Jackpot Egg in Gilded Vault (always ×1000, Giant Celestial).

- Egg visuals v2 (2026-12-17): ReplicatedStorage.EggMesh bakes one bevelled-brick voxel egg per biome (lathe tile shell plus voxel horns, leaves, crowns, wings, crystals; Body, Neon Glow and Glass groups) into EditableMesh MeshParts on the client. Nearby eggs get a ForceField and glass bubble aura, orbiting orbs with trails, a ground vortex and shockwave, theme particles and colour shimmer; the hatch animates the same mesh. Server part eggs stay for queries and as the fallback.

- Egg update (2026-12-17): geometric luck ×1.01–×1000 that rises with each biome and drives species, five sizes (Normal–Giant) and eight mutations (Golden, Frozen, Crystal, Infernal, Sakura, Shadow, Rainbow, Celestial). Tiered casino-style counter with flashes, confetti, tier banners and post-break size/mutation banners. Biome-themed voxel eggs on nests with client orbit rings, wisps, glow and nearest-egg outlines. Cursor/tap placement on the lawn, no ranch upgrade animation or gate arch, six ranches. Old size and mutation IDs stay valid; Giant pets now use 2.3 scale and 450% income.

- Studio Play only: F4 toggles walk speed override/reset, one-hit mining and pet spawning by display name or stable key. The server checks IsStudio. Studio profiles and leaderboards remain temporary.

- All 11 biome rosters now use 39 Creator Store replacements and 27 retained visuals. Display names changed for 25 slots. IDs, ranks, odds, motion profiles and guardian keys are unchanged. See ASSET_CATALOG.md for attribution.

- 11 biomes, 17 economy ranks, an inactive calendar and tiered drilling. Balance and content locations are in PROJECT_MAP.md.
- Server-owned loot, pickup, pursuit, extraction, free ranch placement, sales, runes and collection rewards. Saved IDs remain stable. Live hatch timing is about 4 s, with 1.85 s added from ×25. Gold and Crystal apply to the visible mesh.
- Physical owner-validated upgrade signs, centered treadmill entry, sliding Speed HUD, hit lanes, route guidance and rear drill grip. Phase history is in CHANGELOG.md.
- Bumble and Surge drills, rigged Crownfang and Grand Morel, and layered hatch audio. Asset details are in ASSET_CATALOG.md.

## Technically verified

- 2026-12-18. BalanceCheck passed (16 seeds). Median first upgrade 27 s, Valley readiness 130 s, active Vault target 10,676 s. Automated fresh Studio Play with normal movement speed and server rolls reached drill II at 22 s and IV with Breeze and 80 Speed at 111 s. Bought ranch II and mill II on earned income. Training increased from 4 to 10 Speed/s.

- Studio Play simulated common and overlapping high-tier hatch events. All three impact anchors appeared and cleared, camera offset returned to zero and neither Giant banner appeared. Reviewed the impact frame against the 36.3–36.9 s reference. Visual approval pending.

- 2026-12-18 BalanceCheck passed after reopening the local Studio file. The 16-seed route reached Midas and Vault Speed in 10 h 08 min active or 25 h 19 min with online idle income. The 15-biome projection reached rank 21 and its Speed target in 18 h 34 min active or 49 h 56 min with online idle income. A real Studio Play hatch rolled 1.00x, displayed 1.00x and used the four-second reveal. Runtime mirrors verified and saved locally. Tuning awaits review.

- Sign purchase follow-up. Studio clicks bought both upgrades on the front faces, debited the displayed prices and updated both boards. Back clicks, a neighboring board request and a request without a board left levels unchanged. The Ranch menu still manages pets. BalanceCheck passed and the place was saved locally.

- Ranch placement follow-up. Facing-based placement now uses the full lawn bounds. Studio checked the exact corner, overlapping placements up to capacity, a fourth pet retained in the pack, rejection of a neighboring lawn's coordinates and placement through simulated ButtonX input. BalanceCheck passed. Mirrors were verified and the local place was saved.

- Ranch and hatch pass. Studio Play verified both purchases from the field, cash debits and board updates. Mouse placement saved the previewed coordinates. A remote placement check rejected off-lawn coordinates and kept a fifth pet in the pack after four residents shared an edge location. Two Rare Mini Rex sizes showed the countdown and separate $15/s and $22/s rates. BalanceCheck passed across 11 live pools and the 50-zone projection. The new presentation and tuning await developer approval.

- BalanceCheck passed in reopened Studio Edit. Six full test profiles round-tripped. A separate compatibility check retained all 34 claim keys, old cash, Speed, level 17 ownership and legacy sizes. Exact joint odds were checked against 2,048 actual draws per regular pool. Sixteen seeded runs reached Midas and Vault Speed in a median 11.48 h active, 29.75 h with online waiting after up to six trips per rank, or 6.56 h with favorable Harvest and Prism picks.
- A detached 50-zone, 56-rank fixture with one six-species pool per synthetic zone completed the same checks. Median active time was 132.84 h total. The straight midpoint escape test succeeded at recommended Speed in all 50 simulated zones. Deeper starting points can require a lateral detour. Play verified five starter hits, a four-second hatch, chase, extraction, single-use $100 and 10 Speed award, a $100 Surge purchase, +2/s training and the ×1000 Extra Giant Celestial override.

- Studio Play, one client. At spawn with 72 synthetic residents, Expedition descendants fell from 39,093 to 25,874 and median render callback time from 0.97 to 0.90 ms. Frame median stayed near 16.7 ms. Opening a full pack took 234 → 45 ms in sampled runs, with 48 → 9 previews. All 66 species rendered across 72 residents. Scene Analysis counted 71 unparented instances held by Models with that roster and 4 after removal.
- Toured all 11 zones and revisited the endpoints with camera and replication focus. Nearby eggs had meshes and rings, with no duplicate rings. Tested mining, pickup, pursuit, safe return and pin release. Temporary copies of Vault deposits and guards brought Play to 450 deposits and 50 guards. At zone 50 the client held 36 deposits and all 9 nearby eggs were dressed. This excludes future scenery and new art.
- Separate synthetic tests covered 50 registered biomes, 56 economy ranks, 2,700 rolls, migration, six simultaneous guardian targets and six hit recipients. Six colocated miners produced 36 deliveries per volley, six spaced 500 studs apart produced 6. These are simulated delivery counts. BalanceCheck passed after reopening the local file. All earlier route and cost results matched. See GAME_DESIGN.md for projections awaiting review.

- Egg update 4: full Studio Play tour of all 11 zones showed every guardian rendered and no mesh-budget warnings; an Extra Giant was picked up; all eight new sounds loaded; the x1000 finale ran without errors. BalanceCheck passed.

- Egg visuals v2: all 11 themes baked in Edit and Play without mesh-budget warnings (55/55 streamed deposits swapped), aura and trails render near the player, and a real hatch used the mesh egg. Published Mesh API behaviour and low-end memory are unverified.

- Egg update: Studio Play hatched a real egg (×4 counter), forced ×128 and ×1000 reveals showed tier and result banners, cursor click and server Vector2 placement both placed residents, six pens and 99 rebuilt deposits load. BalanceCheck passed in Edit. Mirrors verified, saved locally. Players.MaxPlayers must still be set to 6 in Game Settings.

- F4 open/close, speed 96 and reset, high-HP single-hit mining, spawn by Enter and button, plaza pickup and clean session restart passed in Studio Play.

- Studio Play loaded all 66 biome pets, ran scale and pose checks, and checked Metal and Glass finishes on all 39 replacements. Server bounds and 11 guardian keys verified. BalanceCheck passed in Edit. Saved locally after stopping Play. See reviews/Biomes01-06.jpg and reviews/Biomes07-11.jpg.

- Rebuild check: Studio mirrors of Ranch, ExpeditionClient, Interface, Motion, Content.Models and Content.Creatures matched src after the latest commit. BalanceCheck passed in Edit. Saved locally.

- Solo Studio covered mining through extraction, placement, protected sales, claims, shop purchases, treadmills and guardian returns. BalanceCheck passed after expansion. The normal Golden Dewdrop hatch took 4.01 s. ×50 was simulated.
- Solo Studio verified both held drill models and tested rig clips and scripted chases. Later-tier drill cards and real Crownfang/Grand Morel captures remain unchecked.
- Audio fixtures completed 34/34 cues across ×1 and ×25. After balancing, mining through ×5 completed 20/20 cues and the motor stopped. Studio mirrors were verified and saved locally. Solo verification uses temporary profiles.

## Needs polish and review

- Review Giant ×9.5 pets in crowded ranches and on the carry pose, the faster economy from the luck boost, and hatch shake comfort. Studio captures do not show AlwaysOnTop billboards, so the luck counter was verified by state, not by image.

- Review the new biome eggs, ring VFX density on low-end devices, casino effect comfort, Giant 2.3 scale in crowded ranches and the faster income curve from mutations.

- Review longer tails and wing clearance in crowded ranches. ServerStorage.PetReview retains the six approved reference models.

- The 44-creature contact sheet records the prepared roster before selective polish. Acacia Quill received a sculpted face and Thimblewool received raised fleece details.
- Review egg break and sustained sound comfort, lighting, run and hold poses, ranch spacing, treadmill feel, boards and menu readability. See reviews/ and REFERENCES.md.
- Review expansion art and the grey marble in Marble Sanctum, Crownfang's red palette and leaf cape, and Grand Morel's cap, face, scale and slam. Guardians 3–11 still use older sculpts.

## Deferred

- Add direct selection among loose creatures. Pickup currently selects the nearest eligible one.
- Expand species only at comparable quality and add missing rig families as needed. Cube remains paused after the reactivation test rejection.
- Measure live purchase intervals, skipped drills, recovery after failed escapes, large-pet placement and repeat Vault Jackpot farming. The balance simulation assumes successful trips and excludes guaranteed jackpots. Improve late drill silhouettes and menu exit transitions.
- Version content separately from profiles and decouple positional upgrade IDs. Scene changes require an Edit rebuild.
- Verify six real clients under latency, mobile mesh budgets and streaming with distinct expansion art. Review the projected balance before adding ranks.
- Dedicated bat slot and extension interfaces for global encounters, fusion and Rebirth remain future scope. Bounce uses its own HUD action.
- Verify all eight spawn routes, mixed inputs, mobile graphics and memory, touch signs, avatar proportions, hatch latency, stacked runes, dense roaming and multiplayer pickup, extraction, pursuit, Bounce, claims and stale sales.
- Verify published Mesh and Image APIs, FBX import, streaming return trips, petting and giant variants.
- Verify live v3 migration, leases, shutdown saves, placement and milestone persistence, reconnects and full global rank boards.
