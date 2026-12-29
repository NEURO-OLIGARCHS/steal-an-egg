# Rift Incubator

## Stage 1 visual revision

[Master specification](RIFT_INCUBATOR.md) · [Studio lineup](reviews/Rift/Lineup.jpg) · [Incubator](reviews/Rift/Incubator.jpg)

The developer selected this exact pet lighting and composition. Rift Turtle remains approved. Wait for explicit approval of Stage 1 before Stage 2.

- Hub.Permanent.RiftIncubator stands beside Trail Shop at (49, 0, 41). Both shop approaches remain clear. The central seasonal tree and train remain. Play replaces the Edit stand-ins with the tall violet tear, flowing edges, faceted egg, orbiting rings and seven suspended rocks. Open Egg and Odds remain visual only.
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

## Verification

- All 17 baseline Turtle files matched. Compared the repeated lineup with the supplied lighting screenshot after frame alignment and trimming the UI. Mean absolute RGB channel difference was 1.67 on a 0–255 scale.
- Studio Play loaded all 87 MeshParts. A two-second sample recorded movement on 43 of 55 pet motors at about 60 FPS on desktop. All 12 moving landmark elements changed pose in a separate sample.
- Both currents returned exactly to their starting positions after 12 seconds. All 32 points moved in between. Reduced mode used 16 beam segments and one flame tongue instead of three. Distant beams and fire were off. All dragon parts had collisions, touches and queries disabled.
- A transient EditableMesh budget warning occurred on startup. Staggered the landmark load and confirmed it loaded fully. No physical phone test. Verified 28 runtime mirrors, removed Play fixtures, stopped Play and saved the local place. No publishing or gameplay integration.

## Next stages

Keep Stage 2 on hold. Reserve the shared opening anticipation and variants for Stage 3 using 1.5–2 s, 3–4 s and 6–8 s per section 7.
