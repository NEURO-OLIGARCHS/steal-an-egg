# Project map

Open `Steal an Egg.rbxl` locally. Studio owns the scene and hosted asset links. The runtime sources in `src/` mirror Studio. DOCUMENTATION.md is the full English game reference. No automatic file sync.

| Location | Responsibility |
| --- | --- |
| ReplicatedStorage.Content.Biomes | One configuration per stable biome ID |
| Content.Creatures, Calendar | Permanent species registry and the ×50 / ×100 egg schedule |
| Content.EventClock | One UTC timetable for all events and seasons, shared by server, HUD and plaza board. Seasons switch holiday content off here. Studio: workspace attribute EventOverride "id\|start\|end" forces an event |
| Content.EggSkins, EventEggs, AnomalyEggs | Looks of special stones by the deposit attribute Special. Geometry from tools/Eggs/Special.py |
| Content.Achievements | Goals and titles. The row number is saved, so only append |
| Content.MeshPack | Decodes pet and guardian geometry packed by tools/PackMeshes.py |
| ReplicatedStorage.EventFX | Local effects of events, meteors and special stones |
| ReplicatedStorage.FestiveClient, ScheduleBoard, Titles | Snow, train, exhibits, plaza schedule and titles above players |
| Content.Models, Sculpt, Sculptures, PetMeshes | Mesh loading, painted sculpts, licensed pet mesh adaptations and lightweight pet joints |
| Content.MutationFX | Mutation recolor ramps, particles, orbits, ground seals and lights. Models bakes the recolor and calls it. Sprites come from tools/Mutations/Bake.py |
| ReplicatedStorage.Library | Curated meshes, portraits, mineral models, icons and scenery |
| ReplicatedStorage.Library.RanchPets | Ready-made pet templates keyed by stable creature asset name. Models.attach uses these before earlier pet art for non-guardians |
| ReplicatedStorage.Amount, Balance | Decimal arithmetic, progression, encounter timing, luck distribution, prices and content registration |
| ReplicatedStorage.EggMesh | Client-only bevelled voxel eggs baked per theme into EditableMesh MeshParts (Body, Glow, Glass). In Play, Specimens sends ShellPose and ShellScale. Motion clones the EggArt preview locally and swaps in EggMesh or OreVisuals when ready. |
| ReplicatedStorage.Specimens, EggArt, RanchStyle, Cutter | Actors, deposits and shells, free placement and drill visuals. Cutter builds drills procedurally, except Blender-authored ones |
| ReplicatedStorage.Content.MeshBake | Finishes every baked mesh: opaque content first, compact editable copy as the fallback |
| ServerStorage.Archive | Unused earlier PetMeshes and guardian rigs, mirrored in src/Archive. Not downloaded by clients. Move a module back to Content before using it |
| ReplicatedStorage.Content.ToolMesh, Tools | Bakes drill data (tools/ExportDrill.py: Bumble, Surge; tools/BuildDrills.py: drills 3-17) into MeshParts, ParticleEmitters and a PointLight |
| ReplicatedStorage.Content.Rig, Rigs | Runtime for Blender-authored rigged creatures (CreaturePipeline/ output in Content.Rigs.<Name>): EditableMesh bake, Motor6D rig, clip player, FX. All 12 guardians use it; Motion drives them via Rig.update, with footprints and glow per rig in TRACKS |
| ReplicatedStorage.Interface, Motion | HUD, index, shops, upgrade SurfaceGuis, effects and grip/hatch animation |
| ReplicatedStorage.HudStyle, HudLocale | Expedition controls, counters, menu frames and scoped Russian translations. Interface owns navigation, settings and the shop opened from the HUD or stalls |
| ReplicatedStorage.RanchMenu, RanchPortraits | Ranch and pack window, scoped Russian translations, selected 3D preview and on-demand thumbnails. Uses StudUI, StudMotion and CheckUIIcons from the local stud-ui-clean-roblox kit |
| Content.IndexPortraits | Static Volcanic Ascent cards from the packed sculpt geometry. Rebuild with CreaturePipeline/tools/index_portraits.py after changing the models. The selected discovered pet still uses a live 3D preview. |
| ReplicatedStorage.HatchFX | Shared client textures, rare egg spawn and aura, rarity rays, rings, lift and landing dust |
| ReplicatedStorage.Content.EggVisuals | Egg design registry, shared mesh bake, rocks and aura masks. Workflow and Studio checks in tools/Eggs/README.md. |
| Content.BiomeEggs | Eggs of biomes 3 and 5 to 12 except Glacier Heart and Caldera. One StringValue per design, plus a Tail for long ones. Sources: tools/Eggs/Kit.py and Biomes.py. |
| Content.JungleEggs, OasisEggs | Biome decorations and approved StringValue exports. Preserve all children when syncing. Existing Blender scripts live in tools/Jungle and tools/Oasis. |
| ReplicatedStorage.OreVisuals | Client ore skins and HP-driven breakup for every EggVisuals design plus 17 and 25. Ore.range sets load distances. Preserve the JadeBloom, CinderCrown and PolarisGeode model children when syncing the module. ServerStorage.OreConcepts holds the original studies. |
| ReplicatedStorage.SakuraPractice | Local Sakura Oni plaza performance. Motion steps the four clips in Content.Rigs.SakuraOni through Rig.pose |
| ReplicatedStorage.Content.Rift, RiftMenu | Stable IDs, reward tickets, eligibility display, opening panel, mutation quotes and world taps. Interface and RanchMenu expose collection and selection |
| ServerScriptService.RiftService | Profile transitions, delivery credit, rolls, item replacement, income and single-dragon scaling. Ranch validates the player, range, revisions and confirmation tokens. Run tools/Rift/Checks.luau in Studio Play Server |
| ReplicatedStorage.RiftHatch | Client-only opening stage and recovery. Content.Rift.timing drives presentation and server notifications. RiftIncubator.pulse animates the world copy |
| ReplicatedStorage.RiftIncubator | Festive/Build creates Hub.Permanent.RiftIncubator in Edit. Motion drives the client mesh layers. Content.Rig uses Content.RiftEffects for the dragon. Studio F4 calls Content.RiftPreview for local visual inspection only. See RIFT_PROGRESS.md for Blender masters, lineup lighting and approval status |
| ReplicatedStorage.LocustVigil | Non-interactive Locust performance opposite Sakura Oni. Motion plays the four Content.Rigs.Locust clips with Rig.pose. Blender, GLB and the standalone viewer are in 3d_models/Locust |
| ReplicatedStorage.UiKit | Shared UI style: candy surfaces with a bottom lip, navy pills, patterned fields, rarity shimmer, counting numbers |
| StarterPlayer.StarterPlayerScripts.ExpeditionClient | Input, steering, wall sweeps, targeting, training and local atmosphere |
| StarterPlayer.StarterPlayerScripts.Tutorial | First-session arrows, highlights, captions and grouped three-second upgrade notices. Ranch owns progression and records the Trail Shop visit. |
| ServerScriptService.Ranch | Authoritative loop, movement validation, fall recovery, rewards, inventory and remote handling |
| ServerScriptService.HatchRoll, Roaming | Server luck, species, size and mutation rolls and resident paths. RanchStyle.sample shares travel positions with Motion |
| ServerScriptService.Profiles, Rankings | Profile migration, leases, saves and global scores |
| ServerScriptService.Guardians, Events | Patrol (biome field patrol: true, "terraces" or "lanes"), pursuit, timed strikes and immediate return after drops, the scheduled ×50 and ×100 pair and entrance countdown |
| ServerScriptService.EventDirector, Showcase | Turns deposits into special stones during events, removes seasonal decor, fills the exhibit beside each ranch |
| ServerStorage.Treadmills | Themed treadmill skins by tier (see ASSET_CATALOG.md). RanchStyle.apply places one on each pen's invisible Mill/Belt |
| Workspace.Expedition | Terrain, biome scenery, stalls, Standings, Fossils and Guardians. Pens/<slot> holds Lawn, Mill/Belt, RanchBoard, MillBoard and Showcase. Hub holds Permanent and Christmas, built by src/Festive/Build.luau |

Run `src/BuildWorld.luau` in Edit only to regenerate the Expedition hierarchy after structural world changes. Move any manually placed custom art into the builder first. Run `src/BalanceCheck.luau` in Edit for diagnostics. Neither script ships at runtime. `tools/Sync.py` bundles source mirrors and `tools/Sync.luau` imports them in Edit with hash and syntax checks. Edit tools land in ServerStorage.Dev. Delete that folder before saving.

CreaturePipeline/README.md covers the Blender creature pipeline (build, validate, export, install). See CONTENT_GUIDE.md for edits, GAME_DESIGN.md for tuning, ASSET_CATALOG.md for new assets, ASSETS.md for legacy store credits and reviews/ for Studio captures.

Use the official MCP for the local Studio file. Dynamic Hatchlings and Residents appear under Expedition in Play. Upgrade signs are BaseParts in the world with interactive SurfaceGuis mounted in PlayerGui. See AGENTS.md for the edit, verify and save workflow and REFERENCES.md for the original screenshots.
