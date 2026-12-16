# Content guide

## Add or change a biome

1. Copy a module in src/Content/Biomes. Assign a unique permanent id, order and display name. Choose a palette, Library art key, theme, lighting, free ambience ID and guardian. Use a decimal string for recommended speed.
2. Append species to Content.Creatures. Each numeric key maps to model key, display name, economy rank, rarity, motion profile and optional normalized footprint radius. Keep retired entries and art resolvable. Give each active species one home biome.
3. List the IDs in animals. The final ID defines the featured reward. Each fossil specifies a unique numeric ID, name, rarity, economy rank, Library mineral, weighted list of local species and an optional HP percent. Repetition adds weight. Fossil IDs are permanent and independent of ranks. Check EggArt palettes and details when adding a theme. Preview both the deposit and free shell. Use incomePercent and hpPercent for local adjustments.
4. Mirror the module in ReplicatedStorage.Content.Biomes. Balance discovers enabled modules, sorts order, checks references and creates index rewards. Refresh affected modules in Edit before rebuilding Expedition with BuildWorld. Save locally and playtest extraction, guardian, index and income.

Use enabled=false and rebuild to retire a biome. Leave permanent species IDs, old assets and claim keys intact. Balance.Phases and CostFactors control progression. Append matching rank data before referencing new ranks. Preserve array positions for drills, trails, runes, sizes and mutations. Run BalanceCheck for changes to pacing. Its 17-rank routes use sequential drills, 89 safe studs each way, the first regular deposit of each rank and Index speed awards. A new theme also needs EggArt palettes and BuildWorld scenery. Gate any extra random draws in BuildWorld to the new theme so older biomes keep their seeded layout. Keep Balance.Luck weights at 10,000 total. EggSizes spawn weights and each conditional size row total 100. Balance.ChaseMusic controls the hosted track, playback speed, volume, background ducking and fade. Check zone recommendations against C.walk and guardian speeds. Use stable biome IDs for SpeedAwards.

## Add a model

Use a curated model with a matching Library.Portraits entry or add a painted mesh function in Content.Sculptures with the exact model key. Match the forward direction, centered bounds and floor contact of existing artwork. Test world, ranch and viewport views in Play. Check mesh memory on target devices. The published experience needs Mesh / Image APIs for runtime sculptures.

## Add an event

Append a Calendar entry with unique id and fossil number. Set interval and duration in seconds, starts and ends as Unix timestamps (zero means unrestricted), eligible as biome IDs (empty means all opted-in zones), and the announcement with one %s for the biome. Supply rank, tier, tint, mineral and weighted drops. The first drop is the index portrait. Use a dedicated event per distinct collectible reward. Disable the entry to suspend spawns. Owned specimens keep their provenance and remain protected from bulk sales.

## Reference intake

Run `./tools/References.ps1` from the project root. Only new or pending SHA-256 hashes need visual review. For each match, use `./tools/References.ps1 -Fingerprint HASH -Biome jungle -Traits "Color and silhouette" -Asset Dewdrop`. Omit Asset for unused work. Use reserve for unsuitable images. The scanner runs on demand, the developer session handles visual classification, and all images stay local. Follow AGENTS.md before any generation work.
