# Rift Incubator

Current local revision supersedes the older Stage 2 odds and UI below. Random mutations use 1,250 of 5,000 tickets, including 50 for Christmas. The separate Rift spray remains 5%. Each cash boost adds two minutes. Regular capsules require eight qualifying deliveries after the introductory opening. Delivery credit carries to the new highest biome. Earned capsules retain their original biome. See PROGRESS.md for verification.

## Stage 1 visual revision

[Master specification](RIFT_INCUBATOR.md) · [Studio lineup](reviews/Rift/Lineup.jpg) · [Incubator](reviews/Rift/Incubator.jpg)

The developer selected this exact pet lighting and composition. Rift Turtle remains approved. Stage 1 approved by the developer before starting Stage 2.

- Hub.Permanent.RiftIncubator stands beside Trail Shop at (49, 0, 41). Both shop approaches remain clear. The central seasonal tree and train remain. Play replaces the Edit stand-ins with the tall violet tear, flowing edges, faceted egg, orbiting rings and seven suspended rocks. Stage 2 connects Open Egg and Odds to the UI.
- [Lineup preset](tools/Rift/Lineup.luau) reproduces the selected composition in a fresh Studio Play client. It sets the three violet lights, dark backdrop, poses and camera. Set RiftReview's Animate attribute to true for motion. Stop Play to discard the review scene. Preserve this lighting for future Rift showcases. Map lighting is unchanged.
- [Blender masters](3d_models/Rift) use fitted meshes, painted vertex colors and armatures. The four previous CreaturePipeline drafts are superseded. Preserve them as history. Only the existing export adapter and mesh packing are used after modeling. The reference is the supplied lineup, with the dragon in the lower right. The reverse views are inferred.

| Blender preview | Triangles | MeshParts |
| --- | ---: | ---: |
| [Glow Fox](3d_models/Rift/GlowFox.png) | 3,368 | 19 |
| [Rift Turtle](CreaturePipeline/exports/riftturtle/preview.png) | 7,814 | 11 |
| [Rift Gorilla](3d_models/Rift/RiftGorilla.png) | 6,780 | 17 |
| [Rift Leviathan](3d_models/Rift/RiftLeviathan.png) | 3,756 | 13 |
| [Eclipse Dragon](3d_models/Rift/EclipseDragon.png) | 12,082 | 27 |

Content.Rig drives Idle, Walk and Run. Content.RiftEffects layers a two-second Breath action on the dragon's neck, skull and jaw during idle flight every 21 seconds after a staggered start. The dark sphere follows the root with a vertical hover. The rim faces the viewer without spinning. Its fixed angular control points vary in radius, width and tint over 12 seconds. Reduced effects and distance thin the currents and flame. Distant views beyond 100 studs omit both effects.

## Studio inspection

In Play, use F4 → Pet species → Spawn or Enter. Enter GlowFox, RiftTurtle, RiftGorilla, RiftLeviathan or EclipseDragon. Spaces and case are optional. A new Rift preview replaces the previous one. Enter clear to remove it. Only the local client sees the animated base model. The Studio mutation selector, pickup, inventory and rewards do not apply. Other species still use the standard server test command.

Base F4 heights in studs are 6.8 for GlowFox, 6.6 for RiftTurtle, 15 for RiftGorilla, 11.4 for RiftLeviathan and 20.3 for EclipseDragon. The art lineup keeps its original framing. RiftMoon maps a shared 80 x 80 texture to the existing sphere with a 16-second loop. The original rim and hover remain. Verified changing texture pixels and all five default previews individually on a 66 x 56 lawn through idle cycles, including non-colliding parts and positive horizontal edge clearance. Oversized traits and simultaneous placement are outside that check. Saved locally after verifying the four updated mirrors.

## Stage 1 verification

- All 17 baseline Turtle files matched. Compared the repeated lineup with the supplied lighting screenshot after frame alignment and trimming the UI. Mean absolute RGB channel difference was 1.67 on a 0–255 scale.
- Studio Play loaded all 87 MeshParts. A two-second sample recorded movement on 43 of 55 pet motors at about 60 FPS on desktop. All 12 moving landmark elements changed pose in a separate sample.
- Both currents returned exactly to their starting positions after 12 seconds. All 32 points moved in between. Reduced mode used 16 beam segments and one flame tongue instead of three. Distant beams and fire were off. All dragon parts had collisions, touches and queries disabled.
- A transient EditableMesh budget warning occurred on startup. Staggered the landmark load and confirmed it loaded fully. No physical phone test. Verified 28 runtime mirrors, removed Play fixtures, stopped Play and saved the local place. No publishing or gameplay integration.

## Stage 2 implementation and review

[Incubator panel](reviews/Rift/Stage2Pets.jpg) · [Odds](reviews/Rift/Stage2Odds.jpg) · [Mutation confirmation](reviews/Rift/Stage2Mutation.jpg) · [Ranch](reviews/Rift/Stage2Ranch.jpg) · [Index](reviews/Rift/Stage2Index.jpg)

- Profiles retain prior IDs. The first three rescues count retroactively. Tutorial completion and rescue three lock one free opening to the current Speed biome. After use, every eight qualifying deliveries earn a capsule. Counts are keyed by origin biome, lowest first. The server checks distance, revision, serial and pack space, rolls and commits before notifying the client, then queues a coalesced profile save. A full pack blocks opening without consuming a capsule.
- Pets 148–152 use existing size rolls and immutable slot 9. Only one equipped dragon receives slot 10, selected for greatest additional income. Equip Best accounts for this. World display height caps at 112% of the approved base on the ranch. The size trait still pays its full rate.
- Index pays one second of unmodified base cash at first discovery biome, once per pet, with no Speed. The 15% boost reuses double income for 60 seconds. Repeats extend duration and never multiply Golden Rush. Mutation item 12 is Rift at 2.5x with no natural weight. Only ordinary and Rift pets accept items, one slot at a time.

### Stage 2 verification

- [Server regression checks](tools/Rift/Checks.luau) passed in Studio Play Server. All 4,800 tickets and 15 outcomes match, including 24 dragon tickets. Checked 1,152 biome, size and mutation combinations, multiple dragons, highest-biome changes, duplicate deliveries, blocked claims, boost expiry, Secret and Medusa exclusions and JSON profile migration.
- In Play, the world Odds sign showed all 15 outcomes at 0/3. Tested a free opening, a regular capsule, out-of-range refusal, direct pet click and Ranch selection. Confirming Rift on an Oasis dragon changed 7,500/s to 18,750/s and the next biome raised it to 150,000/s. Forged and replayed confirmations consumed no extra items. Repeated Index requests paid 7,500 once. Tested portrait mutation layout in a simulated field.
- BalanceCheck passed. A temporary comparison replayed its active route with seeds 3547–3610 and a separate Rift RNG at seed + 23000. Median seconds were 27,157.5 without Rift, 26,847 with only the free opening and 24,079 with regular openings. Assumes tutorial complete once Speed reaches biome two and three rescues are delivered, immediate use of rewards, best eligible mutation gains, immediate claims, and no detour or animation time. Modeled median 41.4 qualifying deliveries/hour, 28 total openings over progression. The 11.3% reduction warrants a Stage 3 review. Approved rates remain unchanged.
- At that constant rate after the free egg, expected additional time from zero copies is 0.8 / 1.3 / 4.8 / 16.1 / 48.3 hours for Fox / Turtle / Gorilla / Leviathan / Dragon respectively. Collecting all five averages 217.4 rolls or 52.5 hours. These are projections, not measured player throughput.
- Stopped Play, removed test hooks, verified 16 mirrors and saved locally. No publication. Studio skips live datastore writes. Startup sometimes reported EditableMesh budget pressure, including a guardian that subsequently loaded. Physical device, sustained high-speed farming, live persistence and performance checks remain for Stage 3.

## Stage 3 implementation and verification

[Charging](reviews/Rift/Stage3Charge.jpg) · [Eclipse Dragon](reviews/Rift/Stage3Dragon.jpg) · [Portrait mode](reviews/Rift/Stage3Mobile.jpg)

- RiftHatch stages a local copy with three motion variations and a shared 0.78 s wind-up. Standard rewards take 1.94 s. Gorilla, Leviathan, Rift, Rainbow, Shadow and Celestial items take 3.68 s. Dragon takes 7.32 s with silhouette, illuminated eyes, moon and full flight. Sound cues layer ten loaded effects from the existing bank. Skip via button, Space, Enter or gamepad B. Settings > Effects reduces beams, flashes and shake.
- Ranch sends nearby pulse timing after committing rewards and announces real Leviathan and Dragon discoveries at reveal time. Stage 2 rates and progression remain unchanged.
- Studio Play covered all five pets, both item branches, boost, reduced effects, skip after a real grant and forced UI interruption. Camera, controls and HUD recovered. Desktop samples ran at 58.9–60 FPS. iPhone 6 Plus portrait simulation at 413 × 735 measured 59.9 FPS on Dragon. Transient EditableMesh budget warnings remain at startup. No physical phone, live DataStore or simultaneous multiplayer test. Sound loading and cue scheduling checked, final listening review pending.
- Play stopped, temporary probes removed, all eight affected mirrors verified and place saved locally. No publication. Developer review pending.
