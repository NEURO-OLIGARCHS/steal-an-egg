# Progress

## Developer-approved

- Fluffkit's chibi style approved 2026-12-19 as the template for new species.

- Pet scale x1.5 (C.PetScale) approved 2026-12-19; ranch spacing (Style.radius) follows it.

- The six ValorDoesRB review models were approved as the visual benchmark. The remaining imports have technical verification only.

- Wickwing's original Blender rebuild was approved after front and back review in Studio.
- Aim for roughly four seconds for a normal hatch. Game Feel videos and developer feedback guide presentation. Art and final polish await review.

## Implemented

- Playtest stage 6, treadmills (2026-12-19; developer chose the Creator Store pack and confirmed rights, kept runes as they are, asked for the click bonus): pens show themed treadmill models from ServerStorage.Treadmills, the theme following treadmill level (17 levels over 11 themes). The procedural Mill stays invisible as the authoritative Belt, lowered to the model's tread height. Training plays an athletic Rthro run (a sprint from treadmill level 9) with local dust behind the feet and speed streaks along the tread, both scaling with cadence. The per-second +N popups are replaced by one stacking Speed tally over the head that pulses on each gain, colours by treadmill level and fades after 1.8 s. Active bonus (C.Boost): clicks/taps while on the belt fill a charge bar (server accepts at most 8 per second, leaks when idle); a full bar doubles training for 10 s.
- Playtest stage 5 polish (2026-12-19): players spawn facing the biome entrance and the start camera looks past them toward it (ranch slots sit far off-centre, so the old straight -Z view stared at the plaza wall). The intro's last shot sweeps over the ranch into that start view with no cut. While the guide runs the step card carries the objective, so the duplicate top hint and the route hints for steps 6-8 are silent (the default line now says egg, not fossil). The card waits for the intro and hides while a menu is open; tips sit under the card, or bottom right while a menu is open, so they never cover shop cards or the close button.
- Playtest stage 5 follow-up (2026-12-19, developer decision): the treadmill is always open; the lock, OpenMill and the Earn/Unlock steps were removed, so the guide has eight steps (find, crack, pick, run, place, train, buy Surge, visit Trails and Index). Fixed a pre-existing bug where upgrade signs said "Visit your own ranch to upgrade": the boards' saved Slot attributes did not match their pen folders (pen 2 had Slot 1 and so on). The client now compares the player's Pen with the board's pen folder, and the Slot attributes in the place were corrected.
- Playtest stage 5, first session (2026-12-19, plan approved by the developer): new profiles start with Tutorial=1 and a locked treadmill (MillOpen=false); profiles from before keep their treadmill and skip the guide. Ranch tutorial() advances ten server-side steps from real actions (find, crack, pick, run, place, earn $25, unlock treadmill, train, buy Surge, visit Trails and Index), skips steps already met and drops back from Run to Pick on a catch. Until the first rescue the chasing guardian runs at 80% (C.Tutorial.firstChase). OpenMill costs C.MillUnlock ($25) at the treadmill sign; the locked treadmill has a ForceField barrier, hazard bars, a padlock and an Unlock Treadmill sign, and training is refused until it is open. New StarterPlayerScripts.Tutorial: a skippable ~7 s intro flyover (biomes, a guardian, the player's ranch) when the step is 1, a top-right step card with progress, one explanation each for the Drill Shop, Trails, Index and treadmill while the guide runs, and bobbing ! badges over the drill shop, trail shop and own upgrade signs when the next useful purchase is affordable. ExpeditionClient routes to the treadmill sign, the belt and the shops for steps 7-10.
- Drill surface polish (2026-12-19, developer request with two style references): BuildDrills bakes per-vertex colours (height gradient and top sheen on paint, dark-to-bright chrome bands, saturated neon cores; the bit shades by length and radius so it does not flicker while spinning), auto-smooths round parts at 40 degrees, rounds bodies with 24 sides, adds a neon collar at the bit, a dark top rail with a neon strip and side neon strips. Trim and steel use SmoothPlastic with Reflectance (no stretched Metal texture on UV-less meshes). ToolMesh applies optional `c` colours and `reflect`. Ring segments lost their bevel so every module stays under Studio's 200 000-character Source limit (60-150 KB, fewer triangles than before).
- Playtest stage 4 drills (2026-12-19): tools/BuildDrills.py builds drills 3-17 headlessly in Blender (shared rear grip; bodies barrel, boxy, rocket, orb or twin tanks; bits spiral, tri, auger, crown, plasma, fang or gem cone; props such as glow rings, fins, ice spikes, coils, exhaust, halo, disc, crown and gem) and writes Content.Tools modules in the Bumble/Surge format with coloured core, tip and chip emitters and a light. Cutter uses any Content.Tools module by drill name; the client bakes 3-17 in the background after Bumble and Surge. Contact sheet reviews/Drills3-17-stage4.png.

- Playtest stage 4 mutations (2026-12-19): stronger looks in Models.looks (Golden metal with reflectance, see-through Crystal glass, charred Infernal and dark Shadow bodies that also darken vertex-coloured pet meshes) and client props via Models.dress, called from Motion.register: Golden glints, Crystal back shards, Sakura head blossom, Rainbow hue cycling plus a floating arc, Frozen icicles, Infernal ember crest with flickering light, Shadow shoulder wisps, Celestial halo with orbiting stars; each adds a coloured light. Server mutation Highlight fill lightened (.82) with a strong outline so the material shows.

- Playtest stage 4 roster expansion (2026-12-19): shared kit CreaturePipeline/creatures/chibi.py (Fluffkit proportions with selectable ears, tails, mane, horns, accessories and glow eyes for top tiers) and 21 original species, ids 83-103, two per biome so every biome has 8: Mossbun; Capcub, Gigglehorn; Stitchpaw, Yarnbear; Hexkit, Gloomhorn; Cogpup, Pistonhog; Cometpup, Halolynx; Dunecub, Sunmane; Snowkit, Glacibear; Laurelpup, Marblehorn; Glitchpup, Pixelynx; Coincub, Gemhorn. Each uses its biome's economy rank, joins one egg pool (lower tier in the common egg, top tier in the rare egg) and has exports/pets/<Name>/preview.png; contact sheet reviews/NewPets-stage4.png.

- Playtest stage 4 reference pet (2026-12-19): Fluffkit (id 82), an original Blender fox kit (CreaturePipeline/creatures/fluffkit.py, 3.5k triangles, four leg sections), is the new Primal Jungle starter: Sunstone pool {82,82,82,15}, Fernheart gets one Fluffkit slot; Dewdrop stays collectable. Preview: CreaturePipeline/exports/pets/Fluffkit/preview.png. Awaiting visual approval before more species.

- Playtest stage 4, mechanics (2026-12-19): egg HP follows egg size (Small 60%, Normal 100%, Large 200%; weighted mean ~105%) via C.eggHP, so big eggs are a real choice (slower, x2.5 luck). Plush Button Bloom pool rebalanced from 4/5 Epic to 3/6. Prototype C.PetScale=1.5 for hatchlings and residents (not approved; ranch spacing still uses the old footprint). Procedural drills (tier 3+) get coloured working effects at the bit: sparks, flames from tier 5, plasma core from tier 9.

- Playtest stage 3, completion (2026-12-19): rarity shimmer on shop, rune, ranch and pack cards, Rare+ hotbar slots and the discovery toast. Shops show the gain against the equipped item (damage multiplier, trail % difference), a NEXT badge, shimmering affordable buy buttons, grey locked prices for drills and trails, and page arrows. The objective hint and toasts are navy pills that size to their text and pop on change. Upgrade signs name the gain (slots, Speed per step). Ranch upgrades play a fence bounce wave from the gate, grow the lanterns and bushes in and raise a level plate; no camera move.

- Playtest stage 3, reference UI (2026-12-19): new ReplicatedStorage.UiKit in the style of the developer's HUD reference (glossy surfaces with a darker lip, navy pills, accent window frame over a dark patterned field, glossy close button, pastel green active tabs, rarity shimmer, counting numbers). All Interface buttons and panels use it. Money and Speed are permanent bottom-left pills with counting values and a floating "+$" for non-income gains. New Index: collection progress on the frame, biome tabs, compact rarity cards with shimmer from Rare, a selected-pet panel (turning model, rarity badge, income, biome, variant dots) and zone rewards under the grid.

- Playtest stage 2, reference loop (2026-12-19): nests removed (EggArt keeps an invisible Foot; 99 placed deposits lowered to the ground, 5805 nest parts deleted). Egg auras scale with rarity (Common: theme wisps only; ring from Uncommon, bubbles and shockwave from Rare, vortex from Epic, one orb per tier above Uncommon). Drill contact squashes the egg mesh; crits add an orange flare, burst, sound, FOV punch and a CRIT number. Hatchlings pop up, hover and land over C.HatchLock (1.75 s) with server-side pickup lock, a rarity glow behind Rare+ pets and a small fading local tag (rarity, size, mutation); the screen-wide size and mutation banners are gone. The neon bar from drill tip to egg is replaced by a contact glow with a light and sparks thrown back toward the drill. Extraction flash (F.secured), stronger purchase feedback, and a compact world pickup badge ([E]/[Q] with countdown) replace the old plate on keyboard; touch keeps its buttons.

- Playtest stage 1, guardians and atmosphere (2026-12-19): 3 s pickup protection (C.Grace) during which the guardian shadows at reach+3; guardian top speed is walk(recommended)/1.05 with a distance rubber band (C.Chase); a caught pet returns beside the guard post with a 3 s pickup lock, so catch/re-pick chains no longer carry runs forward; knockback pushes away from the guardian; fast return home after a 0.6 s stun. Biome name signs and guardian names removed; guardians show a difficulty face from local speed vs chase speed. Per-biome lighting, ambience and weather changes removed; one map-wide track (C.Music, Marimba Sunshine).

- Egg update 4 (2026-12-17): Titanic ×12 and Extra Giant ×15 sizes, ground-based pickup reach for big pets (fixes unpickable giants), egg aura spheres removed, x128+ jackpot hatch tier and x1000 grand finale, new licensed hatch sounds, stray generated deer model removed from Workspace. EggMesh now bakes only themes near the player and releases them, fixing invisible guardians 7–11 and sculpt pets caused by the EditableMesh memory budget.

- Egg update 3 (2026-12-17): sizes up to ×9.5 (Giant), higher luck weights with a 6% per-biome boost, luck counter above the egg, shaking/strobing hatch with chained blasts, and a single Jackpot Egg in Gilded Vault (always ×1000, Giant Celestial).

- Egg visuals v2 (2026-12-17): ReplicatedStorage.EggMesh bakes one bevelled-brick voxel egg per biome (lathe tile shell plus voxel horns, leaves, crowns, wings, crystals; Body, Neon Glow and Glass groups) into EditableMesh MeshParts on the client. Nearby eggs get a ForceField and glass bubble aura, orbiting orbs with trails, a ground vortex and shockwave, theme particles and colour shimmer; the hatch animates the same mesh. Server part eggs stay for queries and as the fallback.

- Egg update (2026-12-17): geometric luck ×1–×1000 that rises with each biome and drives species, five sizes (Normal–Giant) and eight mutations (Golden, Frozen, Crystal, Infernal, Sakura, Shadow, Rainbow, Celestial). Tiered casino-style counter with flashes, confetti, tier banners and post-break size/mutation banners. Biome-themed voxel eggs on nests with client orbit rings, wisps, glow and nearest-egg outlines. Cursor/tap placement on the lawn, no ranch upgrade animation or gate arch, six ranches. Old size and mutation IDs stay valid; Giant pets now use 2.3 scale and 450% income.

- Studio Play only: F4 toggles walk speed override/reset, one-hit mining and pet spawning by display name or stable key. The server checks IsStudio. Studio profiles and leaderboards remain temporary.

- All 11 biome rosters now use 39 Creator Store replacements and 27 retained visuals. Display names changed for 25 slots. IDs, ranks, odds, motion profiles and guardian keys are unchanged. See ASSET_CATALOG.md for attribution.

- 11 biomes, 17 economy ranks, geometric progression, scheduled Starfall and tiered drilling. Balance and content locations are in PROJECT_MAP.md.
- Server-owned loot, pickup, pursuit, extraction, free ranch placement, sales, runes and collection rewards. Saved IDs remain stable. Live hatch timing is about 4 s, with 1.85 s added from ×25. Gold and Crystal apply to the visible mesh.
- Physical owner-validated upgrade signs, centered treadmill entry, sliding Speed HUD, hit lanes, route guidance and rear drill grip. Phase history is in CHANGELOG.md.
- Bumble and Surge drills, rigged Crownfang and Grand Morel, and layered hatch audio. Asset details are in ASSET_CATALOG.md.

## Technically verified

- Stage 6: RanchStyle, Balance, Ranch, ExpeditionClient and Motion imported with matching sizes; candidate fixtures removed. In Play the belt still trains, the Rthro run plays, BeltFx exists, the tally read +24 Speed, about 40 accepted pumps triggered the boost and Speed rose 12 in 3 s instead of 6. Style.apply picked Classic, Sci-Fi, Flame, Hacker, Angelic and Astral for levels 1, 2, 5, 9, 13 and 17. The new treadmills, run, effects, tally and bar were not seen by eye (Studio minimized); the candidate sheet is reviews/Treadmill-candidates-stage6.png.
- Stage 5 polish: Ranch, ExpeditionClient and Tutorial imported with matching sizes. Studio captures show the intro biome flyover with letterbox and title, the start view toward the shops and biomes with the STEP 1 / 8 card and no duplicate hint, and the Drill Shop tip in the bottom-right corner clear of the menu. The guardian shot of the intro was not captured.
- Stage 5 follow-up: seven scripts imported with matching sizes. In Play the own-board check passes, the treadmill has no barrier and trains at step 1, and the card reads STEP 1 / 8. The intro title, subtitle and skip line render; the 3D flyover itself was not seen (Studio minimized).
- Playtest stage 5: all eight scripts imported with matching sizes. Scripted Play run on a fresh profile went through every step: steps 1-3 on hitting and cracking the starter egg and picking up Fluffkit; a catch returned the guide from step 4 to 3; a normal-walk escape with the 80% guardian succeeded; placing gave step 6; $25 arrived in seconds (Fluffkit pays about $4/s); OpenMill removed the barrier (step 8); training, buying Surge and the Tutor action finished the guide (step 11). Badges hide while a menu is open. The old-profile migration keeps Mill 2 and MillOpen and marks the guide done. The intro flyover, the card and the locked treadmill were not seen by eye (Studio window minimized).
- Drill surface polish: 15 modules and ToolMesh imported with matching sizes; in Play all 15 bake and build with vertex colours. A first daylight capture showed washed-out chrome, so chrome was darkened and neon saturated; the second pass is imported; the developer moved on to stage 5 without a final capture.
- Drills: all 15 modules imported byte-identical; in Play every drill bakes (0.3 s total) into an authored model with three emitters and a light, and the Drill Shop shows them at Bumble/Surge scale. The held drill in hand and the bit spin are not checked (no paid drill in a temporary Studio profile).

- Mutations: Studio Play built all eight variants on Fluffkit with the right material and props and no console errors (a first attempt broke server start because the new RenderStepped loop ran on the server; fixed with an IsClient guard). Not seen by eye: Studio was minimized while the developer used the PC.

- Roster expansion: all 21 meshes, Creatures and the 11 biome modules imported into Studio byte-identical (StudioService import dialog); full BalanceCheck passed in Play (every species obtainable, routes normal 7850 s / fast 13263 s to drill 17); five new species spawned with meshes and no console errors. Not yet seen in-game by eye.

- Playtest stage 3 completion: Studio Play captures show the hint pill, Trail Shop (NEXT badge, gain chips, arrows, shimmer) and the Index with rendered pet models and a fitted turning detail model. The ranch upgrade animation ran without errors (triggered client-side; a real purchase was not made). No console errors. Mirrors verified by size, saved locally.

- Playtest stage 3: Studio Play opened Index (empty and with client-faked finds), Drill Shop, Ranch and Trails without console errors; captures show the new frame, tabs, cards, shimmer, detail panel and wallet. Pet and drill ViewportFrames render empty in Studio captures, so models in cards are unverified by image. Mirrors byte-identical, saved locally.

- Playtest stage 2: Studio Play broke a real egg, the hatchling spawned locked for 1.72 s, rose ~2.5 studs and settled, carried its rarity aura, showed the pickup badge, was picked up and secured with the flash. No console errors or warnings. Mirrors verified by size, saved locally. Not seen by eye: captures render the 3D view dark here, so crit effects, auras, egg squash and the hatch tag need a visual review. Rare-drop sequence (video 03) and the 1000x animation are unchanged.

- Playtest stage 1: Studio Play chases in Cursed Hollow (recommended 3000): walk 37 (Speed ~200) caught at 3.4 s, walk 42 (Speed ~1000) caught at 4.4 s, walk 46 (recommended) escaped with the guardian ~20 studs behind. Caught pet appeared by the post with a lock; guardian returned Idle. Music loads and plays. FPS ~60 across zones 3–11 with one 33–37 ms spike per zone entry (likely EggMesh baking or model warm-up, not weather; unprofiled). Mirrors verified, saved locally. Full BalanceCheck not rerun (economy untouched); guardian asserts passed. Multiplayer sequential pickup and Bounce knockback untested.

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
- Measure real upgrade intervals, travel and late escapes. Improve late drill silhouettes and menu exit transitions. The balance simulation assumes successful trips and first-listed drops.
- Remove Starfall's fixed board fallback, version content separately from profiles, decouple positional upgrade IDs, bound mesh cache growth and test 50+ biomes. Scene changes require an Edit rebuild.
- Dedicated bat slot and extension interfaces for global encounters, fusion and Rebirth remain future scope. Bounce uses its own HUD action.
- Verify all eight spawn routes, mixed inputs, mobile graphics and memory, touch signs, avatar proportions, hatch latency, stacked runes, dense roaming and multiplayer pickup, extraction, pursuit, Bounce, claims and stale sales.
- Verify published Mesh and Image APIs, FBX import, streaming return trips, petting, giant variants and full-duration Starfall at normal HP.
- Verify live v3 migration, leases, shutdown saves, placement and milestone persistence, reconnects and full global rank boards.
