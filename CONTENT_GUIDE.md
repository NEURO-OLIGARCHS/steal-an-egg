# Content guide

## Add or change a biome

1. Copy a module in src/Content/Biomes. Assign a unique permanent id, order and display name. Choose a palette, Library art key, theme, lighting, free ambience ID and guardian. Use a decimal string for recommended speed.
2. Append species to Content.Creatures. Each numeric key maps to model key, display name, economy rank, rarity, motion profile and optional normalized footprint radius. Keep retired entries and art resolvable. Give each active species one home biome.
3. List the IDs in animals. Each species receives a stable Index key. Assign its base income in the biome rates table in Balance. Each fossil specifies a unique numeric ID, name, rarity, economy rank, Library mineral, weighted list of local species and an optional HP percent. Keep each pool in sync with the loot table in Balance. Base weights at ×1 must sum to 100. Repeated entries count separately. Fossil IDs are permanent and independent of ranks. Check EggArt palettes and details when adding a theme. Preview both the deposit and free shell. Use hpPercent for local toughness.
4. Mirror the module in ReplicatedStorage.Content.Biomes. Balance discovers enabled modules, sorts order, checks references and creates index rewards. Refresh affected modules in Edit before rebuilding Expedition with BuildWorld. Save locally and playtest extraction, guardian, index and income.

Use enabled=false and rebuild to retire a biome. Leave permanent species IDs, old assets and claim keys intact. Balance defines 17 authored ranks. Append a drill name and color for a new rank. Balance.Expansion extends its costs, gains, damage and HP. For future zones, omit recommended to scale the previous target by the training factor. Use cash, speed and peak in Balance to tune the range of discovery awards. Use decimal strings for large integers.

Preserve drill, trail, rune, size and mutation positions. Run BalanceCheck for changes to pacing. A new theme needs EggArt palettes and BuildWorld scenery. Gate any extra random draws in BuildWorld to the new theme so older biomes keep their seeded layout. Balance.Luck supplies counter milestones. Check cumulative thresholds in Balance.luckWeights, with 100 of 1,000,000 tickets reserved for ×500 in every biome. EggSizes weights total 100. Balance.ChaseMusic controls the hosted track, playback speed, volume, background ducking and fade. Check recommendations against C.walk and C.guardSpeed. Use stable biome IDs for SpeedAwards.

## Add a model

Use a curated model with a matching Library.Portraits entry or add a painted mesh function in Content.Sculptures with the exact model key. Match the forward direction, centered bounds and floor contact of existing artwork. Test world, ranch and viewport views in Play. Check mesh memory on target devices. The published experience needs Mesh / Image APIs for runtime sculptures.

## Add an event

For a fixed luck event, supply a unique Calendar id, name and a luck list of equally likely multipliers. The event uses the final deposit of the chosen biome. Leave ID 24 reserved. Set interval and duration in seconds, starts and ends as Unix timestamps (zero means unrestricted), eligible as biome IDs (empty means all opted-in zones), and the announcement with %s for the biome and %d for the multiplier. A separate seasonal fossil requires a unique fossil number, rank, tier, tint, mineral and weighted drops. The first drop is the index portrait. Use a dedicated event per distinct collectible reward. Disable the entry to suspend spawns. Owned specimens keep their provenance and remain protected from bulk sales.

## Reference intake

Run `./tools/References.ps1` from the project root. Only new or pending SHA-256 hashes need visual review. For each match, use `./tools/References.ps1 -Fingerprint HASH -Biome jungle -Traits "Color and silhouette" -Asset Dewdrop`. Omit Asset for unused work. Use reserve for unsuitable images. The scanner runs on demand, the developer session handles visual classification, and all images stay local. Follow AGENTS.md before any generation work.
