# Progress

## Egg caption centering and lucky drops

Egg captions follow the projected center of the shell. Lucky rolls transfer low-income tickets to the third-highest distinct income in larger pools or second-highest in smaller pools. Transfer completes at x24. Normal size upgrades to at least Big by x24 outside Jungle and x50 in Jungle. No changes to x1, luck frequency, Giant or mutation tickets. Repeat mitigation preserves income and tier above x4.

Checked visible captions from three angles and 1,000 x24 draws per active pool and size in all 12 zones. Jungle minimum 15/s. BalanceCheck passed in Edit and Play. Median first drill 29 s and Oasis 123 s unchanged. Two runtime mirrors verified and saved locally. Visual approval pending.

## Guardian drop anti-abuse

The three-second timer blocks voluntary drops on every pickup. Removed pickup immunity and the visual standoff, including for the tutorial. The first chase speed multiplier remains 0.8. Voluntary drops preserve pursuit speed on the animal for immediate recovery or handoff. No new alert on re-pick. Forced drops retain their separate pickup lock.

Studio verified all 12 in-range contacts, BalanceCheck and a live drop sequence. Drop requests at 0.2 and 2.76 seconds failed, 3.08 succeeded. Re-pick resumed Chase and blocked the next early drop. Four mirrors verified and saved locally. Multiplayer handoff untested.

## Guardian strike and launch

Shortened contact to 100 ms after a valid swept catch. Protected carriers see extra visual separation. Chase steering, speed, reach and grace deadlines are unchanged. Game Feel 02 at 85 s guided the ballistic launch, gold streak, body tilt and sliding landing. Studio server simulations passed all twelve zones. Live Jungle hit arrived 116 ms after the attack began, rose 9.1 studs and moved 76 studs along the route. Upright again by 0.9 s. Six mirrors verified, saved locally. Visual approval and multiplayer checks pending.

## Guardian contact, Rift cadence and Obsidian

Implemented locally. Guardian attack markers trigger drop, impact and launch before direct return. Staggered drill baking and bounded mesh retries reduce contention. Added camera clearance, per-second Speed and individual gain popups, Equip Best availability, transparent luck signage and two hatch star bursts. Rift uses 8 qualifying deliveries after the unchanged 3-delivery tutorial opening. Existing 8/10 and 9/10 credit banks one capsule and retains any excess. Presentation takes 1.16–1.62 s. Fuse Machine remains a proposal.

[Obsidian](reviews/Eggs/Obsidian.jpg) (27) alternates with Caldera at startup. Cinder Crab (153), Ember Hare (154) and Obsidian Moth (155) preserve the 89.1/9.5/1.4 tier split. Weighted base income at 1x is 495.77T vs 492.2T for Caldera. The 3Qa peak is unchanged. Factory Mech Titan now earns 3.6M/s vs Robo Rex 1.62M/s, verified over 96 matching size/mutation pairs.

Studio checks passed for BalanceCheck, Rift migration and 5,000 tickets, all 12 guardian rigs and simulated returns, one live Jungle catch (268 ms), camera floor clamp, individual gains, Equip Best toggle, three Rift timings, egg batches, both Obsidian sizes, drilling, hatch and respawn. Cold restart showed no further mesh budget warnings. Physical mobile and multiplayer remain unverified. Visual approval pending.

64 paired BalanceCheck routes per threshold with immediate free opening on rescue three, independent reward tickets, auto-equipped pets and timed boosts. Excludes item use, dragon rescaling and Rift Index payouts. Median first drill 29 s and Oasis 119 s at both thresholds. First repeat 443 to 380 s, active route 24,849 to 24,571.5 s. These are estimates, not player telemetry.

## Ranch movement fixes

Walks can cross. Only destinations reserve space. Unchanged residents keep their live paths across roster edits and mutation rebuilds retain the current leg. Distant residents use throttled sampling instead of freezing at their home cutoff. Pet geometry is excluded from runner sweeps. Movement validation runs independently of roaming. Invalid falls from the lawn recover to the last validated grounded lawn position when available.

Studio checks: 80 stacked groups, near/far camera, removal during a walk, simulated lawn fall and a round trip to the biome entrance at speed 40 carrying a pet. No rollback observed. The reported unexpected return to the first biome was not reproduced. Pending player confirmation.

## Ranch showcase and Rift captions

[Display](reviews/Rift/RanchTrophy.jpg) and [resident labels](reviews/Rift/RanchBadge.jpg) implemented locally, pending review. Rift and Secret rank first, then Guardian and Event, then ordinary pets. Recorded rarity breaks ties within each group. Restored lower-priority legacy records from existing inventory and exclusive discoveries. No roll or income changes. Verified all five animated badges, six nonblocking stands, display changes and retention, 5,000 tickets and 1,152 rate cases. A short desktop sample near the dragon ran at 60 FPS. Physical mobile and multiplayer verification remain open.

## Resident walks and earnings feedback

Manual and saved homes stay intact. Residents walk from their current positions and choose spaced destinations, including exits from stacked placements. A single reusable green +$ label cycles through nearby visible owned pets on cash increases, using one second of income including the active multiplier. No payout changes.

Local Studio simulations: 80 center/corner runs with 5 or 12 pets, no coincident positions at 30 seconds. Verified normal and doubled text and cleanup in Play. Large silhouettes can still intersect in transit. Awaiting review.

## Rift Incubator rewards refresh

Implemented locally, awaiting review. One rewards screen, spray icons, inventory shortcut, rate details, single Rewards plaque, delivery meter and ready lighting. Christmas takes 1% per egg within the unchanged 25% random pool. Cash boosts stack in 120-second increments. No changes to opening sequences or capsule provenance.

Verified in Studio on desktop and iPhone 17 Pro landscape. Synthetic server checks covered all 5,000 tickets, 1,152 rate combinations, boost stacking, progress and capsule origins across biome changes and profile reloads. No publishing.

## Rift Incubator Stage 3

Cinematic openings implemented locally and ready for review. [Stage 3 results](RIFT_PROGRESS.md) cover the five pets, mutation and boost reveals, recovery, mobile simulation and remaining live checks. No balance changes or publishing.

## Rift Incubator Stage 2

Stage 1 approved. Stage 2 implemented and tested locally, awaiting review. Server-bound openings, the five Rift pets, Index claims, inventory and mutation confirmation are live in the local place. [Rift progress](RIFT_PROGRESS.md) includes screenshots, Studio checks and the 64-route comparison. Modeled active progression fell from 7.54 to 6.69 hours with immediate reinvestment. Multipliers unchanged. No publishing.

## Bonus Index rewards

Added 36 one-time discoveries after the 96 existing entries. Event prizes use the first rescue biome. Jackpot Pets remain a separate future collection. Verified the full catalog, identical ordinary and Secret rates before and after, three bonus classes, duplicate rescues, locked and repeated claims, the existing Index button and badge from three to zero in Studio. Play stopped and mirrors checked. Approval pending.

Removed the placement disc. Manual homes can overlap anywhere within ranch bounds. The expansion marker requires a full pen, a selected extra animal nearby and enough cash. Studio verified three identical corner placements, rejection outside the lawn and the $249/$250 client threshold. Play stopped and local place saved.

Collect cash stays visible with its progress bar while saving, including during toasts. A Studio clock test verified visibility after 60 seconds and normal fading on the next step.

## Tutorial recovery and shop guidance

The guide keeps completed steps, retargets available starter-zone eggs, and fades each lesson caption after 2.85 seconds over 0.45 seconds. The stationary marker clears the title, HP and HUD. The store follows the highest affordable upgrade as income changes. Trail Shop keeps its optional purchase pointer during the completing visit. Selecting another animal no longer repeats delivery. A full ranch points to its own upgrade sign.

Verified fresh Studio runs on desktop and iPhone 17 Pro emulation using simulated inputs, scripted movement and server-validated actions. Covered all steps, early trail and drill purchases before training, a live $75 to $250 recommendation change, completion without buying a trail, reselecting a pet, a full pen and its expansion. Used Studio spawns for extra residents. A two-client Studio test confirmed retargeting, pickup reservation and retaining the rescue step after a drop. Checked 40 stationary arrow frames and sampled the caption fade. Removed test scripts, stopped Play, restored the simulator, matched four source mirrors and saved locally. Physical phone testing and developer approval pending.

## Adaptive controls and first-session guide

Added safe-area HUD spacing, touch hold beside Jump, menu touch-control suppression, gamepad prompts and space for two future rewards shortcuts. Removed the Bounce button and server action. The existing Crack step now reads “Drill it!”. Based on keyframes from the supplied 09.46 clip, the route uses moving #963CFF arrows with white rims, a pulsing destination and a downward marker. Step IDs and completion rules are unchanged.

Studio emulation covered iPhone 7 and 17 Pro, iPad A16, Windows and Xbox One. Tested touch hold and release, E and X damage, portrait rotation, Shop, Index and Ranch. Verified marker and path removal in reach, then a temporary client Run transition and return. Physical devices, simultaneous touch gestures and a complete new-player run remain unverified. Play stopped, simulator restored, eight mirrors verified and saved locally. Approval pending.

## Drill impacts and shell opening

Client-only wrist and ore recoil, load-sensitive motor pitch, directional chips, eased HP numbers and trailing damage bar through zero. Three landings throw shaded dust and broken ground rings. Rare shells charge through a color sequence before cracking. Server timing, rewards, animal entrance and backdrop unchanged.

Studio Play used temporary Hit events and HP changes at 677×338 with touch controls. Verified a single-hit ×1 and repeated-hit ×50, three landings each, 0 / 160 on the last hit, motor playback, transient cleanup and camera reset. Across 601 frames each, 60 FPS with p95 17.79 ms and 18.04 ms respectively. Physical phones and multiplayer not tested. Play stopped, three source mirrors verified, saved locally. Approval pending.

## Jungle luck floor

Common weights fade from ×4 to zero at ×25 for both Jungle deposits and shell sizes, including repeat substitutions. BalanceCheck passed. Studio server sampled 10,000 rolls each at ×3 and ×30. Chicken counts were 1,579 and zero. Minimum base income at ×30 was $5/s. Play stopped, HatchRoll verified and saved locally. Approval pending.

## Economy and route speed

Rebalanced 12 biomes, 17 drills and mills, seven ranch levels and Index rewards. Twenty independent trails (×2 to ×16M) use original icons from tools/TrailIcons.py. Preserved the six original ownership IDs. Pursuit now sweeps relative motion and scales its approach distance with speed. Late training warms guardian templates.

BalanceCheck passed including migration and 16 seeded routes. Studio Play verified direct Meteor purchase with exact cash, no skipped ownership, rejection at zero balance, free re-equip, all 20 effects and 120T per treadmill tick across 200Qa. Measured 515.95 studs/s in the field matching F4 at 200. Caught at 200 Speed in Plush, escaped at 900 and twice at 40Qa in Volcano. Studio averaged 60.0 FPS on the belt and plaza, 58.4 FPS on the full sprint (p95 21.6 ms, peak 64.2 ms) and 59.7 FPS on the final Volcano return. Stable 60 throughout streaming remains open. Final logs clean, Play stopped, fixture removed, 23 mirrors verified, saved locally. Approval pending.

## Client streaming and rapid upgrades

Combined camera offsets, paired sign mounting with removal, guarded streamed tutorial targets, and kept active pursuit rigs lit and outlined through obstacles. Added immediate shell previews, terrain-relative hatch effects, pet retries, bounded concurrent rig conversions and compact Volcano portraits. No economy or server movement changes.

Studio Play verification used a temporary funded profile. Rapid Mill 0–17 and Ranch 1–7 ended at 70° FOV (previously 56.84°). Volcano grid from first card to claim controls took 0.007 s vs 4.61 s, with selected 3D art loaded separately. Checked 1,680 nearby egg samples and 172 guardian samples at base 132 with no misses. At test speed 260, the mammoth reached the bag and the pursuit stayed visible for 416/416 sampled frames up to 3,935 studs. Verified through-wall silhouette, Caldera and Ancient Jungle hatches, F4 1000 stress run, signs and resident after restream, and clean final client/server logs. Play stopped, fixture removed, eight mirrors verified, saved locally. Approval pending.

## Expedition expansion

Expanded the route from 3,636 to 5,060 studs and 146 to 223 sites. Kept the first two depths. Rebuilt biomes, guardians and fossils only. Play at base speed 132 from the red line to within six studs of the rim took 21.18 s before and 15.18 s after with the new top-end acceleration. Verified 2,530 floor samples, all sites, BalanceCheck and runtime mirrors. Saved locally. Approval pending.

## Index reward selection

Opening Index selects the earliest unclaimed discovery and scrolls to its card. The server records first rescue order per species. Older discoveries use first resident then stable ID. Verified selection of 147 before 82 and reopening on 82 after a simulated claim in Play. Mirrors checked, saved locally. Approval pending.

## Index reward indicator

Removed the first resident Index prompt, guide targets and forced selection. Existing server rewards remain intact. With pending rewards the button scales to 105% on hover and the red count pulses every 5.4 seconds (estimated from one recorded pulse). Verified two cycles, zero-count reset and opening Index in Play using client-only reward state. Five mirrors checked and saved locally. Approval pending.

## Lucky eggs and event cadence

Removed rune offers, bonuses and personal streak eggs. Saved fields remain inert. The centered countdown covers one scheduled ×50 and one ×100 in distinct biomes every 30 minutes. Natural ×50+ target wait is 62.5 minutes at six active players. All events share 15-minute slots with three minutes active. Overcharged keeps prior credit and counts scheduled eggs. Verified 192 slots, three accelerated pair replacements, legacy migration, BalanceCheck and ten source mirrors. Saved locally. Approval pending.

## Resident income

Round combined mutation and size income once per resident, half up. Play verified 12,936 species/mutation/size combinations. Frozen Fox showed $4/s above the animal, in Ranch and on the HUD. Server cash advanced 92, 96, 100, 104. Restored the test profile and saved locally.

## Capture feedback and drill guide

Secured animals show a brief portrait above the hotbar. New species also show a discovery hint. Index counts eligible unclaimed rewards. The drill step now requires ownership regardless of rescue count. Trail Shop follows it on the plaza when affordable, superseding the two-rescue rule. Play tested new and repeat capture events, badge clearing on claim, and the Surge purchase before Trail Shop. Saved locally, approval pending.

## Index rewards and Ranch preview

Species claims now sit below variants in the detail card. Limited event claims remain separate. Ranch rotates the selected preview with reduced motion support and uses HUD cash icons and green income. Play verified Fox +$100/+10 Speed, disabled Claimed on reopen, Locked on an undiscovered card and camera motion. Removed the test profile override and saved locally. Approval pending.

## Upgrade notices and Trail Shop

Removed persistent upgrade hints, badges and purchase cards. Grouped notices last three seconds with a 15-second cooldown and per-tier session deduplication. Replaced the second-biome objective with an optional Trail Shop visit after two rescues. Play verified the $99/$100 threshold, stall completion without purchase, prior ownership with an unequipped trail, and a three-second grouped notice. Approval pending.

## Treadmill fixes

Removed click charging and its multiplier. Fixed a truncated HudLocale hint blocking client startup. Cold Play verified HUD, Index, Shop, Ranch, 23 eggs and 12 guardians. Level 1 test belt raised HUD Speed from 4 to 16 without input. Restored Profiles and saved locally.

## Textured sculpts: Volcanic roster and Medusa — implemented, approval pending

- Nine smooth models with one painted texture each: Lava Lizard, Lava Snake, Fire Monkey, Lava Golem, Lava Wolf, Fire Horse, Phoenix, Fire Dragon and Medusa. Lizard, golem, wolf, horse, dragon and Medusa follow the developer references. Snake, monkey and Phoenix are original designs without a reference.
- 12.5k to 19.2k triangles with 640 px textures, Medusa 25.4k and 1024 px. Specs in CreaturePipeline/sculpts, built by tools/build_sculpt.py, decoded by Content/SculptPack. Footprints in Content.Creatures match the exports. The previous voxel Medusa was replaced under the same key.
- Same save also carries the earlier balance pass: fewer repeats, no Small eggs, Secrets at double size and simple names. Eight replaced Volcanic meshes moved to ServerStorage.Archive.
- Studio Play spawned all nine, plus four with mutations (recolor works). About 60 FPS with eight on screen on the development PC. BalanceCheck passes. All 321 mirrors matched, saved locally, no publication.
- Not tested: natural Volcanic hatches with the new models, carrying and ranch cards for them, memory on phones, multiplayer.
- Review: CreaturePipeline/exports/sheets/volcano.png.

## Winter update — implemented and tested in local Studio, approval pending

- Events, special stones, anomaly stones with 12 Secrets including Medusa, Power Egg, collectible guardians, Void and Christmas mutations. Rules and odds in DOCUMENTATION.md section 13.
- 90 new pet meshes: 46 replacements for duplicates and weak models, 8 Christmas, 4 Void, 12 Secret, a Volcanic roster of 8 and 12 collectible guardians converted from the biome guardians. IDs, asset keys, tiers and odds of existing species are unchanged. Tier 9 is now displayed as Astral, because Secret names the new class. Replaced ready-made templates moved to ServerStorage.Archive.RanchPets.
- Pursuit: runners below the recommended Speed are run down, a small gap leaves a chance. A dropped animal stays where it fell and the guardian circles it for 11 s. A second pickup has 1 s of protection. Manual drop after 3 s.
- Winter plaza with shops at the sides, schedule board and an exhibit beside every ranch. New nine-step guide without a starting treadmill, 26 achievements with titles, bonus index pages, static navigation icons.
- Balance: Giant to Extra Giant scales 2.8 to 3.7 (were 9.5 to 15), Large and Huge follow. Volcanic Ascent recommends 6Qa instead of 40Qa. BalanceCheck passes completely, including the future zones. Modeled time to the second biome 126 s.
- Performance: pet and guardian geometry ships packed, distant deposits are tinted silhouettes instead of hidden 75-part copies (6,273 of 9,786 client parts before).
- Measured in Studio on the development PC (RTX 3050, 60 FPS cap): spawn 60 FPS, p95 18.2 ms. One pass through all biomes at each recommended speed 59 FPS, p95 19.8 to 21.4 ms (55 FPS and 26 ms before the silhouettes). Dash at 125 studs/s 58 FPS, p95 22.2 ms. Ranch with 12 residents including giants and event mutations 60 FPS, p95 18.0 ms. Single spikes up to 144 ms remain while new biomes load.
- Studio Play covered the whole guide by a bot (73 s), all seven events, meteor twins, a Power Egg, a protected foreign egg, chases at several speeds, drop rules, title validation, purchases, a full ranch and the HUD on a simulated iPhone 17 Pro in both orientations.
- Not tested: a physical phone, more than one real client, live DataStores, season end on a live server, Russian text in the new windows. An anomaly was cracked in Play, but the Secret drop itself was only verified by 8,000 simulated rolls each in biomes 1, 6 and 12.
- Console notes "No asset content representation found" concern earlier uploaded sprites. They still render. Check them after publishing.
- Reviews: reviews/WinterHub.jpg, reviews/SpecialStones.jpg and CreaturePipeline/exports/sheets. Saved locally, no publication.

## Pre-release audit — fixes verified in Studio, release checklist open

- Server: per-player token bucket (C.Requests) replaces the shared 0.052 s gate, which dropped 32 of 40 ordinary actions while drilling. The finder keeps a hatchling for 1.15 s after it unlocks (C.FinderReserve). The old reservation ended before the unlock. A pickup ends the launch speed allowance. One failing player update no longer stalls the server tick. Crowded saved ranches overlap instead of failing to load. Pending Rune offers are saved (d.Offer), so reconnecting cannot reroll them.
- Saves: a failed autosave keeps the player until the lease is lost or about to expire. The release write gets five attempts. Records carry the user ID for data requests. 15 checks of the real module against a mock store passed: rejoin, outage, lease takeover, stale server, v1 migration. No live DataStore test.
- Client: camera punches return to the lens without the running offset (the view widened by about 3 degrees per rescue). Content.MeshBake converts baked meshes to opaque content and frees the EditableMesh budget. Same route at 131 studs/s: no budget errors, against repeated Locust failures with the previous bake. Frame times were not compared under equal window conditions. Both scripts wait for game.Loaded. A second finger no longer stops the drill. Two fast ranch upgrades leave the fence in place.
- Menus: a contextual Rune button reopens a dismissed offer, which previously blocked all later Runes until rejoin. Settings adds Music. The empty Gift window is hidden behind C.GiftEnabled. Full-screen menu dimming, larger HUD and guide card on short phones, touch text in the intro, corrected Index tip, 27 more Russian strings.
- Download: 43 unused PetMeshes and the old Crownfang and GrandMorel rigs moved to ServerStorage.Archive and src/Archive. Client script source 19.9 to 14.5 MB.
- Tested: newcomer run through all eight steps, two real clients twice (contested hatch, Bounce, leaving with a pet, rejoin into the freed ranch, rival lawn), 571 malformed requests, 15 consecutive rescues without leaks, all 12 biomes on desktop and a simulated Galaxy A06 in both orientations. 76 Russian strings resolved by the Translator. Place saved locally, mirrors matched. No publication.
- Not tested: a physical phone, a live server, more than two clients, multi-touch input.
- Release checklist: server size 6 (the place reports 30 and the seventh player is kicked), Enable Mesh / Image APIs, a private live test of third-party asset permissions (sampled meshes belong mostly to other creators), the RTBF template User_{UserId}.
- Open balance decision: biomes 1 to 11 take about 2.2 h in a simple model. Volcanic Ascent then needs about 5.7 h of treadmill time at 40Qa without the active boost. Unchanged.
- 17 mesh IDs in Library.Portraits of retired species 1 to 14 deny access. They are not obtainable.

## Expedition HUD and remaining menus — approval pending

- Gift, Index and Shop on the left, Ranch on the right. Gift opens an empty 7-day rewards window. Settings holds auto drill, slow mode and effects. Both store tabs work from the HUD and physical stalls. Premium and Runes shortcuts removed. Pending rune prompts wait for open menus to close. Rune rules, server purchases and ranch menu sources are unchanged.
- Updated counters, hotbar, collection, shop cards, notifications, guide, signs and feedback using the ranch style. English source labels and a scoped Russian table support Roblox localization.
- Studio Play verified the HUD, empty gift window, settings toggle, both shop purchases, an Index claim, Ranch access, automatic rune prompt and full hotbar. Tested English and Russian strings via Roblox Translator on desktop and iPhone 17 Pro simulation in both orientations. No physical device, multiplayer or live cloud translation test.
- Six updated source mirrors and three unchanged ranch mirrors matched Edit. Removed test profile fixture, stopped Play and saved locally. Reviews in reviews/HudExpedition.jpg and reviews/ShopExpedition.jpg.

## Ranch inventory redesign — approval pending

- One window for residents and pack, with server income, Equip Best, a 3D animal card and animated palettes for all 15 tiers. Direct equip uses server placement and explicit replacement when full. Manual placement, protection and confirmed sales remain available. No save format, rate or ID changes.
- On-demand thumbnails project the existing flat-shaded pet geometry to avoid exhausting the mesh budget. Ready-made pets use viewports. The selected animal uses a real ViewportFrame.
- Studio Play checked 12 residents, all 48 pack slots, the empty state, 15 animated tiers, lock, stale revision, equip, remove, swap, sale cancellation and confirmation. Best matched the highest rates and total income with Harvest. The last Play run logged no errors.
- Checked English and the scoped Russian translations with the Roblox translator and iPhone 17 Pro simulator in both orientations. No physical phone, live cloud translation or multiplayer test. Seven source mirrors matched, Play stopped, local save only. Review in reviews/RanchCards.jpg.

## Eggs of eight biomes, egg rarity captions and drill tiers — approval pending

- Fifteen original designs: Velvet, Button Bloom, Monster Vat (new ID 26), Clockwork, Nebula, Star Crown, Dune Bloom, Sun Relic, Rimeshard, Pearl Font, Regal Halo, Circuit, Overclock, Coin Hoard and Jade Idol. Glacier Heart keeps its approved art. Caldera keeps Cinder Crown.
- Developer decisions: the caption shows the best rarity with at least a 1% base chance, drills after Mythical climb one tier each, and Monster Vat copies the pool, odds and HP of Clockwork. Pools, HP, income and saved IDs are unchanged.
- Captions sit above the visible art and slide in front of it at close range. Tiers through Legendary keep a static color. Mythical and higher sweep, Secret adds a colored rim, Singularity a slow pulse, Ethereal two twinkles and Prismatic four. FX Low stops all of it. Drill cards show the tier on a dark plate.
- UiKit gradients used weak keys and could freeze after garbage collection. They now use strong keys with a cleanup pass. The target outline is off for authored eggs because Highlights draw over captions.
- Checks: Egg check passed in Edit and on the Play server. Visual check passed for all 15 designs at two sizes. All 16 kinds were broken and hatched with Studio OneHit, and refills appeared with art. FX Low disabled all egg emitters and beams.
- BalanceCheck fails before and after on the same known assertion for future zones (line 564). With that line skipped, the only report difference is the added row for ID 26.
- One dash through all biomes at 130 studs/s: p95 33.4 ms and p99 50.0 ms, against 35.2 and 61.1 ms with the previous voxel eggs. Standing still 16.6 ms. Development PC only.
- The mesh budget message still appears for a moment on fast runs, as it did with the voxel eggs. Eggs and guardians retry and load. Phones, multiplayer and translated captions were not tested. No publication.
- Reviews: one <Name>-Variants.jpg per design, reviews/EggLabels.jpg and reviews/DrillRarities.jpg.

## Primal Jungle and Oasis guardians — approval pending

- Crowntyrant (1) and Morelmonarch (2) rebuild Crownfang and Grand Morel at the new detail level. Biome titles, balance and pets are unchanged. The old Crownfang and GrandMorel rigs stay in the project as the previous versions.
- New tyrant rig family. Grand Morel uses the chibi family with its own arm limits so the paws clear the cap. 14,966 and 13,168 triangles, five clips each, no validation errors or warnings.
- Both patrol the two-lane loop with footprints and are silent. The newcomer intro in Tutorial now follows the live guardian of biome 2, since its post is usually empty.
- Studio Play ran patrol, Alert, Chase, Attack with a catch, Recovery, Return and patrol for both. The intro camera stayed within 6 degrees of the guardian. 16.6 ms median, 18.3 ms p95. Two passes through biomes 1 to 5 loaded every nearby guardian.
- One mesh budget message appeared in the first seconds of a cold start and recovered by itself. A real newcomer run through the first rescue, BalanceCheck, phones and multiplayer were not run.
- Matched 19 source mirrors and saved locally. Review: reviews/Guardians.jpg, bottom row.

## Guardian rebuilds, seven biomes — approved

- Marshmallow (3), Longspring (5), Solstice (6), Sunshell (7), Frostmaw (8), Regent (9) and Overcharge (10) replace the older sculpts. Each keeps its character and palette. Rig keys match the guardian titles, and pet keys stay as they were.
- New rig families in CreaturePipeline: chibi (plush, clockwork, yeti), feline, beetle and skywhale, with shared spatial leg IK in animations/kit.py. 10.8k to 14.2k triangles, 27 to 36 bones, five clips each. Validation has no errors or warnings.
- All seven patrol the two-lane loop with their own footprints. Balance numbers are unchanged.
- Developer request: guardians are silent. Motion no longer plays step, roar or impact sounds for any rigged guardian. The GuardianChase music is separate and still plays during a chase.
- Studio Play ran patrol, Alert, Chase, Attack with a catch, Recovery, Return and patrol in biomes 3 and 5 to 11. Outlines and labels worked, no guardian sound started, patrol held 16.7 ms median. All 23 stops along the route loaded every nearby guardian, with up to four rigs live. One transient mesh budget message for Locust appeared during a fast test dash.
- BalanceCheck, phones, multiplayer and FX Low on the seven new rigs were not run. Matched the source mirrors and saved locally. Review: reviews/Guardians.jpg.

## Jade Colossus guardian (Gilded Vault) — approved

- First of eight guardian rebuilds. Approved by the developer, with guardian sounds removed on request.
- Rig key Jadecolossus replaces the Jadetusk sculpt on post 11. Pet 37 keeps the Jadetusk key, so guardian rigs must not reuse pet keys. Balance numbers are unchanged.
- Blender source in CreaturePipeline: new elephant rig family, four-leg IK clips (Idle, Walk, Run, Alert, Attack) and shared generators/forms.py. 15,486 triangles, 34 bones, 48 runtime parts. Validation has no errors or warnings.
- patrol="lanes" in Guardians.luau walks a two-lane loop around the whole flat biome and steers around eggs. Motion TRACKS holds the footprint and glow look per patrolling rig.
- Studio Play checked patrol, Alert, Chase, Attack with a real catch, Recovery, Return and patrol again, the danger outline and label, FX Low, and guardians 11 and 12 rigged together at 16.7 ms median and 18.4 ms p99. Simulated patrol on six egg layouts brushed 3 of 96 eggs.
- One EditableMesh budget message appeared during a 500 studs/s test dash through all biomes. It did not repeat at the zone 11/12 border. BalanceCheck, phones and multiplayer were not run.
- Removed test fixtures, stopped Play, matched 11 source mirrors and saved locally. Review: reviews/Jade-Colossus.jpg.

## Mutation looks — approved

- Reworked the look of all eight mutations in Content.MutationFX: a three-tone body recolor that keeps markings and eyes, original sprite particles, orbiting shards, ribbons and stars, and ground seals. IDs, odds and income are unchanged. Mutated pets no longer use the server highlight, aura or light.
- Fifteen original sprites from tools/Mutations/Bake.py are uploaded and listed in ASSET_CATALOG.md. ParticleEmitter does not render an EditableImage, so image IDs are required.
- Studio Play dressed all 103 registered species, each with one rotating mutation, without errors. Checked by eye: all eight looks on Patchpup and Fluffkit, one mutation on each of eight ranch residents, and a carried Frozen Fluffkit. Distance culling worked. FX Low cut total emission from 198 to 70 particles per second and disabled the lights. Eight residents ran at 16.7 ms per frame on the development PC. No live hatch, phone or multiplayer test.
- The Studio F4 panel spawns a pet with a chosen mutation or all eight. Play verified a single mutation, all eight, no mutation through Enter and the speed field.
- Review: reviews/Mutations.jpg on the ranch and one close-up per mutation in reviews/Mutations. Approved by the developer as shown, including particle sizes. Removed test fixtures, stopped Play and verified the edited mirrors. No publication.

## World labels and Volcanic Ascent

- Updated the existing guardian, egg, rarity, luck and biome labels. Guardian warnings follow the projected visual bounds. English phrases use Roblox automatic localization separately from icons and numbers. Volcanic Ascent explicitly recommends 40Qa.
- Studio Play verified all 12 guardians from three angles each, the 40Qa header, natural and simulated luck labels and the rolling hatch multiplier. English and temporary Cyrillic text fit. Cloud translations were not tested. reviews/WorldLabels.jpg shows the temporary ×50 egg. No visual approval or device benchmark.
- The balance diagnostic passed through zone 12. The full forecast fails the one-hour training assertion for future zones 13–15 (13,333 seconds per step). No training or expansion tuning changes.
- Removed test fixtures, stopped Play, verified all six source mirrors and saved locally. No publication.

## Traversal and streaming

- Added analog steering, braking, swept wall contacts, non-colliding runners, runway handling and server fall recovery at the ranch. Kept guardian and player knockback. Removed the remaining volcanic entrance title in Edit and BuildWorld.
- Persistent guardian bounds and markers now keep their warnings during streaming. Prioritized nearby visual bakes and released unused templates. The 146 Edit egg previews remain intact. Play recreates those same part shells locally from the server transform and scale before applying the existing client art. HP, rolls and rewards stay on the server.
- Studio Play on the same plaza-to-Z −3100 route at 172.86 studs/s measured Heartbeat p95 34.2 → 24.1 ms and p99 48.3 → 38.4 ms with the revised loading and 512-stud target. Individual spikes remain. Verified all 12 guardians and warnings, wall contacts, turns, analog input, jumps, a real hatch and replacement, guardian catch and launch, void recovery and Studio stress traversal up to 1309.52 studs/s. Egg checks passed in Edit and Play. No device or multiplayer benchmark.
- Verified source mirrors, stopped Play and saved locally. No screenshots, publication or new art approval.

## Shared egg workflow

- Extracted shared presentation and built the Edit check, batch import, Play checks and fixed preview in tools/Eggs. Approved geometry and reward data retained.
- Edit rejected a deliberately invalid pool on a clone. Verified fresh import on two isolated exports and unchanged detection on four. BalanceCheck passed. One Play session verified eight variants, 12,000 rolls and 1,200 simulated replacements. One verification capture per design. No new art approval or mobile FPS measurement. Play stopped and place saved locally.

## Primal Jungle eggs — approved and integrated

- Approved both designs in reviews/AncientJungle-Variants.jpg and reviews/Fernheart-Variants.jpg. Replaced the nine local Jungle sites in place. ID 3 remains registered. Added Large clearance, reservations during reveal and motion in FX Low.
- Studio Play passed 6,000 rolls and 600 simulated replacements (minimum center spacing 24.09). All nine nearby shells moved with active sheen. Mean HP 97 vs 96.93, modeled income 7.95 vs 7.90. BalanceCheck passed with fresh module copies. Play stopped and saved locally. No publication.

## Oasis — approved designs and balance integrated

- Developer approved the refined Oasis and Scarab variants and balance. Reviews: reviews/Oasis-Variants.jpg and reviews/Scarab-Variants.jpg. In-place scenery changes preserved the river, sky, path and collision.
- Server uses designs 4 and 6 with equal selection and an independent 85% Normal / 15% Large roll. ID 5 remains registered for compatibility. Both designs have 1,250 / 1,950 HP. Size-specific loot and provenance use the same pool. No pet or profile changes.
- Updated the nine Oasis sites in Edit at their existing positions. Client templates reuse OreVisuals, the compact drill baker, indexed masks and existing hit/hatch animations. ServerStorage.OasisStudies retains the authored data. Runtime imports live under Content.OasisEggs.
- BalanceCheck passed in Edit. In Play, the server diagnostic checked 6,000 rolls, mean income 202.90 vs 201.86 originally, mean HP 1,355 vs 1,356.25 and modeled cycle 32.24 vs 32.20 s. Confirmed all four visual variants, range culling and both designs taking normal damage. Finished two hatches with Studio OneHit, then verified both respawns. Stopped Play. No device FPS measurement or publication.

## Developer-approved

- Locust is a separate plaza character alongside Sakura Oni. Idle, walking and a non-damaging lunge were requested.

- Sakura Oni is a separate character. Keep all existing guardians.

- Wickwing reveal and English labels approved. Keep the 1.75 s pickup lock and 35 full seconds after landing. Retain all 88 active species until the expansion. B10 has two each from Exotic through Ethereal. B11 has three Ethereal, three Absolute and two Prismatic. For six active players in one biome, target ×25+ every 2–5 min and ×50+ every 10–15 min. Keep ×500 at 0.01% and the 30-minute ×50 or ×100 event at 2 to 1.

- The developer approved the Primal Jungle visual direction and requested it across the remaining biomes. The full set awaits visual review.

- Fluffkit's chibi style approved 2026-12-19 as the template for new species.

- Pet scale x1.5 (C.PetScale) approved 2026-12-19; ranch spacing (Style.radius) follows it.

- The six ValorDoesRB review models were approved as the visual benchmark. The remaining imports have technical verification only.

- Wickwing's original Blender rebuild was approved after front and back review in Studio.
- Aim for roughly four seconds for a normal hatch. Game Feel videos and developer feedback guide presentation. Art and final polish await review.

## Implemented

- Cursed Lands has a crimson river and falls, 12 ruined towers and local facade mist. Studio Play verified the lighting transition from density 0.39 to 0.46 and back in zone 5. Later Edit pass verified all 12 stepped foundations inset into wall caps by 0.24 studs. Increased district density to 0.485 and facade mist rate to 1. Decorative buildings do not collide. Visual review pending.

- OreVisuals animates Jade Bloom (Fernheart 2), Cinder Crown (Clockwork 10, crown removed) and Polaris Geode (Glacier Heart 17). Motion uses the same egg skins for the existing hatch sequence. Client effects follow rarity and replicated HP. The original studies remain in ServerStorage.OreConcepts. Review recording in reviews/OreShowcase.mp4. Further biomes await approval.

- LocustVigil brings the 18-stud Locust into the plaza at (-23.5, 0, 16.5) near the camera. The four clips include a retreat to the start. The model has 20 joints and 1,684 triangles, including a separate ivory face. The Blender sources, GLB exports and standalone Studio viewer are in 3d_models/Locust.

- Integrated Sakura Oni with the progressive route. Both places and the common base use identical bird geometry. Restored the Plumage source mirror to those Studio values. The previous source-only values from b1649b1 are recorded here for reuse.

    L(i==1 and a or d,s*(.52+.156*i),h+.604,.318,s*(.941+.187*i),h+1.259-i*.139,.145,.25,.299,.082)
    k.feathers(s,.669,1.427,-.041,k.tier==6 and 1.896 or 1.749,d,c,a,g,true)

- Sakura Oni practices beside the Trail Shop in the plaza. A client-side 17-joint rig loops idle, forward steps, an overhead kanabo strike and a walking retreat. It has no damage, collision, loot or AI. The original static model remains available. The animated Blender source and Studio rehearsal are in 3d_models/SakuraOni/.

- 3d_models/SakuraOni/ contains a separate static samurai study from four supplied views. The local Studio scene rebuilds the figure on Play. The Blender and GLB files retain the painted geometry. This initial version predates the plaza character.

- Merged 96dd6cc with c61fc76. Rebuilt the remote place with the progressive route and retained server luck rolls, 15 tiers and HatchFX. Encounter calculations use actual zone midpoints and site counts. BalanceCheck passed. Verified 27 runtime mirrors, 134 deposits, both early guardian rigs and the lift curve in Play. Full visual hatch review pending.

- 2026-12-20 video follow-up. Fewer mirrored landmarks (5,683 to 3,802 decorative parts), paired harps and beacons in Celestial Kingdom, smooth ground finishes and lower specular intensity. One collision path per biome, eight atomic visual floor sections each. Channel and bank geometry, colors and materials match the prior build. Streaming radii remain 192/768. Client egg and guardian builds yield between batches, with earlier detail loading and at most one new egg effect assembly per frame.
- Verified in Studio. No overlapping floor tiles or near-coplanar overlapping block faces in the scan, 3,213 collision rays passed. At 173 studs/s the two directional runs had p95 frame times 29/28 ms versus 34/35 ms before, with 4 frames over 50 ms versus 11 (different start points). At 124 studs/s with simulated 4G, p95 was 23 ms. No missing wall groups or floor sections within the sampled window (-50 to +200 studs), no backward corrections. Network settings restored, Play stopped, nine mirrors verified, saved locally. Physical mobile frame rates and visual approval remain unverified.

- 2026-12-20 environment pass, superseding the uniform route below. The route grows from 182 to 402 studs (+22 per biome, 3,212 total). Server sites favor gaps, 134 across 11 zones. Shared boundaries drive spawns, events, movement checks and client transitions. Themed skylines, mirrored landmarks, retained factory machinery and jungle rainbow, blended channel ends, softer lighting and dynamic clouds. Atomic scenery groups, minimum/target streaming radii 192/768, opportunistic streaming retained.
- Verified in local Studio Edit: 4,400 floor pieces without overlaps, 412 connected channel sections with matching boundary colors, 5,683 decorative parts without collision, queries, touch or shadows, 11 guardians, 134 sites, BalanceCheck and five runtime source mirrors. Play checked spawn streaming and requested Frostpine before final color rounding fix. Local save only. Final Play sweep moved replication focus at 110 studs/s over all 3,212 studs. No missing wall groups in 3,580 checks from 50 studs behind to 185 ahead. Fixture removed and Play stopped. Device-specific rendering, mobile frame rate and visual approval remain unverified.

- The server rolls fractional luck at each spawn. The 15-tier roster, 22 loot pools, income, Index, labels and effects share the same rarity data. Existing IDs and discovery keys remain valid. HatchFX adds the egg aura and rarity-colored reveal. Motion limits the ×500 fountain and fireworks on touch devices. The entrance sign counts down to one extra event egg per server. The fixed Vault jackpot is retired. Earlier egg notes below describe previous builds.

- All 11 landscapes now have themed banks, channels, cascades, terraces, silhouettes and local particles. One static cloud sky and global lighting. The plaza junction is staggered, floor sections meet edge to edge, and the builder separates aligned decorative faces. Each stretch is 220 studs long and 176 wide. Seeded sites and posts retain X and proportional Z. Route speed and longitudinal guardian motion scale by 220/168. The later widening pass removes entrance gates, moves functional boards to plaza walls, raises floating landmarks and thins mirrored scenery. See reviews/Wider-Valley.jpg and reviews/Wider-Biomes.jpg.

- Integrated optimization economy and rendering changes with the latest playtest main. Decimal luck display, 88 species, per-species Index, training boost and themed assets are retained. The planned ceiling is 15 biomes and a future seasonal event; the seasonal event remains deferred.

- Developer feedback pass (2026-12-19, screenshots and three reference videos): uncollected pets show a live despawn countdown (C.Lifetime 35 s, red under 10 s); the 1 in X line is gone. Egg luck is fractional: C.spreadLuck spreads each rolled tier log-symmetrically inside its band (x1 only upward), and the continuous loot formula (species luck^1.5, size tilt, mutation odds) turns it into better drops; C.luckStep now means the highest tier at or below the value, and the hatch counter ends on the exact roll (x2.22 LUCK). Guardian catches launch the runner from their own client the moment Caught arrives (server sends the launch vector, keeps the movement allowance). Guardians show a big emoji over a coloured English difficulty label from C.Difficulty (Easy to Impossible by biome), pulsing in a chase. A top-centre biome header (difficulty emoji, name in biome colour, recommended Speed) replaces the entry toast; the unlock card sits directly below it, then the objective and toasts, laid out every frame. New luck event lucky50 (Calendar) reuses Events: every 5 min the biome's top regular egg spawns with LuckBoost 50 and no respawn, and a rainbow ??? x50 Egg sign over the biome entrance counts down or names the biome. Drilling: every local hit throws chips and ticks, the egg squash has a rebound, crits add a big flare, shockwave ring, more chips, a short CameraOffset shake and a larger gold CRIT number; mining speed is unchanged.
- Developer fixes after stage 6 (2026-12-19, screenshot and video references): (1) drill and trail unlocks show a bottom-right card (NEW DRILL/TRAIL UNLOCKED!, close, portrait, YOU CAN NOW BUY, name, price, BUY, 9 s timer bar) once per item per session instead of ! badges over the shops; the ranch and treadmill signs keep their badges. (2) Ranch placement and roaming use Style.spacing, which ignores the size trait (capped 4.5 studs), so big pets fit beside others; Style.radius stays the visual ring. (3) Big sizes (rank 2+) roll with weight scaled by biome, C.BigSizeScale 0.25 in biome 1 to 1.0 in the last; Normal is unchanged. (4) A guardian catch flings the runner high and far toward the plaza (C.Fling, scaled by the zone kick) with a rainbow trail; movement checks allow the flight.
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

- Studio Play only: F4 toggles walk speed override/reset, one-hit mining and pet spawning by display name or stable key with a chosen mutation, or all eight at once. The server checks IsStudio. Studio profiles and leaderboards remain temporary.

- All 11 biome rosters now use 39 Creator Store replacements and 27 retained visuals. Display names changed for 25 slots. IDs, ranks, odds, motion profiles and guardian keys are unchanged. See ASSET_CATALOG.md for attribution.

- 11 biomes, 17 economy ranks, centralized progression, a scheduled rare egg and tiered drilling. Balance and content locations are in PROJECT_MAP.md.
- Server-owned loot, pickup, pursuit, extraction, free ranch placement, sales, runes and collection rewards. Saved IDs remain stable. Live hatch timing is about 4 s, with 1.85 s added from ×25. Gold and Crystal apply to the visible mesh.
- Physical owner-validated upgrade signs, centered treadmill entry, sliding Speed HUD, hit lanes, route guidance and rear drill grip. Phase history is in CHANGELOG.md.
- Bumble and Surge drills, rigged Crownfang and Grand Morel, and layered hatch audio. Asset details are in ASSET_CATALOG.md.

## Technically verified

- Studio Play on PC with local test deposits. At half HP, 6/8 Jade, 14/17 Cinder and 7/10 Polaris pieces had begun fading. At 4% HP the eggs and decorations remained intact. All three client hatch calls completed. Checked reduced effects, distance gating and ×500 auras. Physical mobile performance remains untested.

- Locust passed joint continuity, support-foot and limb clearance checks. Reimported the animated GLB and checked the pose at full reach. Studio Play verified both plaza actors together, range cleanup and a single instance on return. No collision, query or touch parts. The server retained 11 guardians, 134 egg sites and 88 discovery rewards. Verified all 184 saved source mirrors and tested the standalone camera, pause and clip controls. Play stopped. Visual approval pending.

- Merge check in local Studio. Compared all 176 runtime sources and the incoming scene hierarchy and references. BalanceCheck passed for all 22 pools. Play verified 11 guardians, 88 discovery rewards, all 134 sites after respawn, streaming at zones 1, 6, 10 and 11, and both early guardian rigs. Sakura Oni ran all four clips on 17 joints with trail, impact and ground ring. An actual x36.44 hatch rejected early pickup, showed 35 seconds after landing and allowed pickup. Play stopped. No live data or publishing.

- Sakura Oni loaded 17 Motor6Ds in Studio Play. Checked all four motion phases, ground contact, step travel, impact, range cleanup and single-instance reload. The server retained all 11 guardians and 88 discovery rewards. Verified the 18 source mirrors and saved the game locally. The separate rehearsal keeps the whole character in frame from the default camera.

- Sakura Oni passed Blender mesh and contact checks. Studio Edit and Play built seven MeshParts with 12,272 triangles. Checked the four camera views and mouse orbit. Visual approval is pending.

- Studio Edit verified 24 script mirrors, 99 ordinary sites and 88 unique species. BalanceCheck passed across all 22 pools and six test profiles. Estimated mean waits with six active players in a single biome are 3.50 min for ×25+ and 12.51–12.52 min for ×50+. The ×500 boundary is exact in every zone. Median active progression was 10,396.5 s across 16 seeds.
- Studio Play matched natural ×58.35 in biome 6 to the displayed value and restored 99 sites. Forced ×50 and ×500 hatches blocked early pickup and allowed it after landing. Verified expiry, Prismatic ranch labels, the ten moving gradients and reduced effects. Two accelerated event cycles announced locations and replaced the prior egg. Play stopped and the local place was saved.

- Width pass in Studio Edit. All 11 floors cover 176 × 220 studs. The final planar overlap check found no coincident block faces. Reviewed Valley, Cursed Lands and Neon Circuit. No new Play benchmark.

- Checked all 11 in Edit. 18,469 floor rays passed and the rectangular face check found no overlapping coplanar faces. BalanceCheck passed. Direct escape counts matched the previous course per biome at 70%, 100% and 115% of target walk speed (297 simulated runs each way of comparing the two builds). Play confirmed speed switching across the red line. The developer stopped further profiling. Later render counters were stale, and physical mobile FPS remains unverified.

- Primal Jungle Studio Play on PC, 1185x764, 120 frames each at entrance, side and exit. Mean 60 FPS, p95 17.7–18.0 ms. Non-shadow draws 396/139/427 vs 434/150/449 before. Jungle BaseParts 1751 to 1641, colliders unchanged at 168, no scenery shadows, collisions, touches or queries. Edit view checked. Play capture returned a white background behind the HUD. Physical mobile performance untested.

- Integrated BalanceCheck passed across 16 seeds for the live 11 zones and the 15-zone projection. First drill median 27 s, Valley readiness 141 s, active Vault target 10,444 s. Studio Play fresh profile: first drill at 21 s, Drill IV and Breeze at 89 s. Index displayed all eight claims for Jungle. Ranch II and mill II purchased with earned income; the active training boost triggered. Console had no errors during the route. A separate Play-only fixed-luck egg verified 37 observed counter states from exactly 1.00x to 2.22x. All edited runtime sources match the saved Studio place, with 99 deposit HP values verified.

- Feedback pass: seven scripts and Calendar imported with matching sizes. Play: pet timer read 35s and the odds line was empty; the biome header read the Primal Jungle line; guardian 1 showed the Easy label; the x50 sign counted down; a LuckBoost egg hatched with luck 50; a catch gave the runner (-29, 48, 104) velocity in the event frame and 82 studs of flight; normal and crit F.hit ran without errors and the shake reset. Luck proxy E[luck^1.5] rose about 3% (95.1 to 98.1 in biome 1). Not seen by eye: sign, labels, header and crit effects (Studio minimized).
- Developer fixes: eight scripts imported with matching sizes. Play: big-size share is 7.4% in biome 1 (was 22.7%), 20.8% in biome 6 and 36.3% in biome 11 (20 000 rolls each); a Giant Fluffkit was placed beside two normal ones; a catch in zone 1 flew the player 75 studs toward the plaza with a 24-stud peak and the trail; the drill (Vortex) and trail (Orchid) unlock cards appeared and the trail card was captured. The Classic treadmill capture shows the runner facing its console.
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

- Check encounter times and income with live traffic, plus frame time on physical mobile devices. The full rollout awaits visual review.

- Review Giant ×9.5 pets in crowded ranches and on the carry pose, the faster economy from the luck boost, and hatch shake comfort. Studio captures do not show AlwaysOnTop billboards, so the luck counter was verified by state, not by image.

- Review the new biome eggs, ring VFX density on low-end devices, casino effect comfort, Giant 2.3 scale in crowded ranches and the faster income curve from mutations.

- Review longer tails and wing clearance in crowded ranches. ServerStorage.PetReview retains the six approved reference models.

- The 44-creature contact sheet records the prepared roster before selective polish. Acacia Quill received a sculpted face and Thimblewool received raised fleece details.
- Review egg break and sustained sound comfort, lighting, run and hold poses, ranch spacing, treadmill feel, boards and menu readability. See reviews/ and REFERENCES.md.
- Review expansion art and the grey marble in Marble Sanctum, Crownfang's red palette and leaf cape, and Grand Morel's cap, face, scale and slam. Guardians 3–11 still use older sculpts.

## Deferred

- Add four species to B10 later to reach three each of Exotic, Singularity, Sakura and Ethereal.

- Add direct selection among loose creatures. Pickup currently selects the nearest eligible one.
- Expand species only at comparable quality and add missing rig families as needed. Cube remains paused after the reactivation test rejection.
- Measure real upgrade intervals, travel and late escapes. Improve late drill silhouettes and menu exit transitions. The route model samples drops and estimates failed escapes.
- Version content separately from profiles, decouple positional upgrade IDs and validate the 15-biome target. Scene changes require an Edit rebuild.
- Dedicated bat slot and extension interfaces for global encounters, fusion and Rebirth remain future scope. Bounce uses its own HUD action.
- Verify all eight spawn routes, mixed inputs, mobile graphics and memory, touch signs, avatar proportions, hatch latency, stacked runes, dense roaming and multiplayer pickup, extraction, pursuit, Bounce, claims and stale sales.
- Verify published Mesh and Image APIs, FBX import, streaming return trips, petting, giant variants and the future seasonal event.
- Verify live v3 migration, leases, shutdown saves, placement and milestone persistence, reconnects and full global rank boards.

## Cursed Lands guardian
Locust now patrols biome 4 instead of performing in the plaza. CountPeep remains in the library. Studio verified live patrol and motor animation, plus an isolated carrier test through catch and return to patrol. Saved locally.

## Witchglass in Cursed Lands
Red Witchglass at all 10 sites, including the hatch shell and red fallback. Edit geometry and server roll/scatter checks passed. After bounded mesh allocation retries, Play loaded 10/10 models and a height-4 hatch shell. Local save only. Visual review pending.

## Witchglass eyes
Removed raised tubes. Instanced articulated eyes and lids on both faces. Play: 10 live eggs, full blink and 0.8 rad gaze change sampled on closest egg, hatch shell height 4. Local save only.

## Witchglass storm
Removed spark geometry and star masks. Local mist and short arc bursts only on kind 9 inside zone 4. Checked 20 fog emitters, 12 facade bounds, both edges, wrong zone, live arc and removal in Play. Duplicate QA mesh hit memory cap, tested the live instance instead. Saved locally.

## Wine Witchglass
Wine shell, white sclera with capillaries, red pupil. Denser flank mist and stronger arcs. Studio loaded 10 models. Simulated Hit reveal sampled 235 frames, shell aspect 0.71557, drift below 1e-7, six ocular parts and shard cleanup confirmed. Local save.

## Witchglass slime and motion
Removed the two crown ridges, added purple slime and 8 raised trails. Play loaded 10 eggs. Nearest egg showed 11 moving arms with less than 0.001 stud root drift and six fading arcs in four seconds. Local save.

## Cursed Lands second shell
Five normal Witchglass and five Maw variants share ID 9 and its existing rolls. Restore retains the variant. Removed Witchglass slime and muted zone 4 guardian step cues. Edit geometry and Play server checks passed. Client saw 5+5, simulated Maw hatch preserved aspect across 236 samples and cleaned up shards. Saved locally.

## Maw bite
Client-only jaw and three-section tongue, single snap on approach. Studio simulated proximity by moving a client site near the avatar. Health unchanged, no repeat while held nearby. Simulated hatch: 236 samples, nine face parts, cleanup confirmed. Local save.

## Witchglass grasp
Studio client proximity test: five of each egg. Reached from both sides, relaxed to original size, gaze tracked avatar, zero health change. Restored previously tested Maw mouth mesh after reopening the local place.

## Volcanic Ascent (12)
Four ramps from Gilded Vault, 424 studs long and 48 up. Emberjaw guards 12 Caldera eggs. Vault collection and rewards shared, no duplicate species. Studio server: 3834 ground rays, avatar ran up and down at 65 without jumping, 120 spare site trials, BalanceCheck passed. Client checked warm lighting, CinderCrown eggs and Emberjaw rendering. Local save and source parity verified. Visual approval pending.

## Pyrotusk
Volcanic Ascent guardian replaces Emberjaw on the existing post. Emberjaw remains a pet. Blender validation 9944 triangles, 28 bones, five clips, no warnings. Studio checked 169 frames, 35 mesh parts and 27 active joints through simulated alert, chase and attack. Local save, visual approval pending.

## Pyrotusk patrol
Volcanic Ascent now has a two-lane loop across all four terraces, slope alignment, cooling hoofprints and pulsing armor and tail glow. The moving pose marker stays streamed. Studio checks covered a simulated full lap, catch and patrol recovery, client slope pitch, light and track expiry. Saved locally.

## Twinforge
Twinforge replaces Pyrotusk on the volcanic patrol. Pyrotusk assets and animation code retained. Studio Play verified independent head turns on patrol. Isolated pose checks covered alert, chase, attack, recovery, return and patrol. Local save only, visual approval pending.

Twinforge relief pass added 85 non-colliding details including distinct crests, armor seams and a pulsing core. Tested 450 pose samples and independent turns during Studio patrol. Visual approval pending.

Twinforge fissures now cover all 11 joints with 117 thin segments and subdued underlying cores. Studio checked 216 pose samples for local alignment. Visual approval pending.

Restored Pyrotusk as zone 12 guardian. Studio Play verified patrol, slope tilt, fading tracks and tail light. Twinforge retained for future pet adaptation, no roster or loot changes.
