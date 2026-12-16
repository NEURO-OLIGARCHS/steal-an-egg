# Asset catalog

## Wickwing art pilot

Wickwing is an original Blender sculpt with a layered face and expressive eyes, embossed wing panels, bronze lantern and baked vertex colours. See `CreaturePipeline/creatures/wickwing.py` and `wickwing.blend`. The two wing sections use the shared ranch motion.

## CC0 ranch roster

The other 43 ranch additions reuse Quaternius models. `CreaturePipeline/tools/pet_designs.py` maps each adaptation to its source. `fetch_pet_sources.py` pins the glTF mirror and `CreaturePipeline/exports/pets` keeps one front and back preview per creature.

- Quaternius, Cube World Kit, CC0. [Source and license](https://quaternius.com/packs/cubeworldkit.html)
- Quaternius, Cute Animated Monsters Pack, CC0. [Source and license](https://quaternius.com/packs/cutemonsters.html)
- Quaternius, Ultimate Animated Animal Pack, CC0. [Source and license](https://quaternius.com/packs/ultimateanimatedanimals.html)
- Quaternius, Animated Mech Pack, CC0. [Source and license](https://quaternius.com/packs/animatedmech.html)

## Blender-authored rigged creatures

Built by CreaturePipeline/ (see its README). Source spec, .blend, FBX, previews and validation.json live in CreaturePipeline/creatures and exports; runtime data in src/Content/Rigs.

### Crownfang

Primal Jungle guardian (replaces the Cube Emberjaw sculpture as guardian 1). Theropod rig family, 27 bones, 26 meshes / 40 runtime parts, 13,190 triangles, vertex-coloured (no textures), height 14.4. Clips: Idle, Walk, Run, Alert (Roar event), Attack (Impact, StepL events). FX anchors: Crown, Mouth, EyeL/R, FootL/R, TailTip, Back, Gem, Impact. validation.json: 0 errors, 0 warnings.

### Grand Morel

Freak Valley guardian (replaces the Pompom sculpture as guardian 2). Biped rig family, 24 bones, 23 meshes / 27 runtime parts, 5,076 triangles, vertex-coloured, authored height 18.65 (scaled to the biome height 15). Shaggy teal mushroom monarch with a rose-red spotted cap on a cream grin, gold regalia, glowing spore pods and a mushroom-bulb tail. Clips: Idle, Walk, Run, Alert (Roar event), Attack (two-fisted slam, Impact event). Runtime effects are spores in teal and pink (spec STYLE). validation.json: 0 errors, 1 warning (palette slot `plum` unused).

## Textured Cube models

Stored under ReplicatedStorage.Library. Historical input numbers are local catalog references only. Never resubmit the source images. The generation budget was 7,500 triangles per model with 4 × 5 × 5 bounds and no segmentation.

Historical style template — [personality and species], [primary silhouette and asymmetry], [facial expression and catchlights], [surface and palette], [signature detail]. [Biome] designer toy, full body, upright neutral idle, separated limbs, balanced stance, economical closed geometry, no text or scenery.

### Emberjaw

Primal Jungle · stomp · reference 18 · model 77783461749536 · mesh 112503821645328 · texture 86348328924581 · generation e0b6519e-5b21-4c32-adab-b542c74071e1

Mischievous scarlet baby tyrannosaur, enormous smiling square snout with two tiny ivory fangs, raised brow and glossy amber eyes, cream chest, mango orange crown ridges, plum freckled scales, short reaching arms and heavy curved tail. Primal Jungle collectible designer toy. One complete full-body creature, expressive rounded chunky silhouette, saturated hand-painted stylized materials with clean color separation, readable at a distance. Centered upright neutral idle, limbs clearly separated for animation, balanced feet, no props, lettering, scenery or base. Game-ready economical closed geometry.

### Pompom

Freak Valley · wobble · text only · model 132721705316953 · mesh 116993885826922 · texture 93261162390599 · generation 3d290a4f-52f3-4c9c-8106-7d0ff7075184

A cheerful rotund shaggy mushroom garden mascot, teal green fur sculpted in chunky scallops, two wide silly eyes looking up, broad happy grin with one tooth, small golden feet, an oversized red mushroom cap with cream spots tilted playfully sideways. Freak Valley collectible designer toy. One complete full-body creature, expressive rounded chunky silhouette, saturated hand-painted stylized materials with clean color separation, readable at a distance. Centered upright neutral idle, limbs clearly separated for animation, balanced feet, no props, lettering, scenery or base. Game-ready economical closed geometry.

### Pillowbun

Plush World · hop · text only · model 107450452719786 · mesh 97204152348750 · texture 115697514539517 · generation 781b486c-e852-4976-b493-e47528534d95

Sleepy pastel peach stuffed bunny with mint floppy ears, star embroidery, dark glossy bead eyes with white glints, pink fabric cheeks and an embroidered little smile. Oversized round head, chubby sitting paws and velvety cream belly, visible coarse sewn seams. Plush World collectible designer toy. One complete full-body creature, expressive rounded chunky silhouette, saturated hand-painted stylized materials with clean color separation, readable at a distance. Centered upright neutral idle, limbs clearly separated for animation, balanced feet, no props, lettering, scenery or base. Game-ready economical closed geometry.

### Moonpurr

Cursed Lands · float · text only · model 129188661720919 · mesh 84184157988226 · texture 100646195633379 · generation 0e7954e4-5d64-4140-8d01-7fa47ded411c

A beautiful luminous twilight cat spirit sitting upright, two enormous pointed violet ears, crescent moon on forehead, turquoise glass eyes, smiling muzzle, four lavender paws. Painted pale aqua star constellations on navy coat. Oversized curled translucent-looking tail like a flame. Cursed Lands collectible designer toy. One complete full-body creature, expressive rounded chunky silhouette, saturated hand-painted stylized materials with clean color separation, readable at a distance. Centered upright neutral idle, limbs clearly separated for animation, balanced feet, no props, lettering, scenery or base. Game-ready economical closed geometry.

## Painted runtime sculpts

These use vertex colors and custom topology. No external model upload or texture ID is required. Each source lives in Content.Sculptures under its model key. All profiles use mesh-level motion.

| ID | Model | Motion |
| --- | --- | --- |
| 15 | Dewdrop | tilt |
| 18 | Grumble | grump |
| 20 | Buttonberry | tilt |
| 22 | CountPeep | flap |
| 23 | Ticktock | clock |
| 24 | Twizzle | spring |
| 25 | Wishwing | flutter |
| 26 | Orione | float |
| 27 | Eclipse | float |
| 28 | Sandsnoot | hop |
| 29 | Scarabold | stomp |
| 30 | Puffrost | flap |
| 31 | Yetiny | grump |
| 32 | Gildfin | float |
| 33 | Lumane | stomp |
| 34 | Bytebit | spring |
| 35 | Voltail | tilt |
| 36 | Coinpurr | wobble |
| 37 | Jadetusk | stomp |

## Blender drill

Bumble (drill 1) was modeled by the developer in Blender. Source file `Desktop/ai_model_roblox/drill.blend` (an older backup is in 3d_models/drill/drill test 1). `tools/ExportDrill.py` exports the DrillModel collection read-only into `src/Content/Tools/Bumble.luau`. Axis mapping is X = Blender Y, Y = Blender Z − 1.45, Z = Blender X + 0.5. Materials map to Gold (SmoothPlastic, ffb420), Navy (Metal), BlackStripe, Cream and neon CyanGlow and ToothGlow. `Content/ToolMesh` bakes each group into a MeshPart. No upload or asset ID is used. The script also reads the three particle systems on the scene (SparkEmitterBit, SparkEmitterTip, SparkEmitterTip2) into an `fx` table. Blender values are scaled in ToolMesh (SPEED, SIZE, RATE) for the game camera. Re-run the script after changing the model or the emitters.

## Surge drill (Blender)

Drill 2 was modeled in Blender by tools/BuildSurge.py in its own collections (SurgeModel, SurgeStage, SurgeSources), beside the existing drill and without touching it. The look follows the developer's glowing voxel scythe video reference: navy and blue body, neon cyan and blue accents, white core, cubic sparks. Materials added: DeepBlue, Steel, CoreGlow, BlueGlow and the spark materials. A full copy of the scene is `3d_models/drill/surge/drill_scene_with_surge.blend` with two previews beside it. `tools/ExportDrill.py` with `DRILL = "Surge"` writes `src/Content/Tools/Surge.luau`. The script and the .blend copy are the sources. No upload or asset ID is used.

## Other assets

Retired generated R15 petting clip 78875992570919 due to torso movement. Motion uses right-arm IK. EggArt builds original stepped shells and mineral layers. Spring cue 2772396665 accompanies hatch impacts. MaterialService.SunAmber is used for fossil details. The material batch returned 100491283088433, 132641449315742, 131211332377903 and 85581775752501. Original Creator Store credits remain in ASSETS.md.

| Zone | Free ambience | Creator |
| --- | --- | --- |
| jungle | [9114892930](https://create.roblox.com/store/asset/9114892930) | ProSoundEffects |
| valley | [9114895030](https://create.roblox.com/store/asset/9114895030) | ProSoundEffects |
| plush | [127571072834968](https://create.roblox.com/store/asset/127571072834968) | DistrokidOfficial |
| cursed | [9112775175](https://create.roblox.com/store/asset/9112775175) | ProSoundEffects |
| factory | [6151863159](https://create.roblox.com/store/asset/6151863159) | WhoStoleMyPassport |
| celestial | [89952321071737](https://create.roblox.com/store/asset/89952321071737) | DistrokidOfficial |
| savanna | [9114894498](https://create.roblox.com/store/asset/9114894498) Jungle Insects 1 | ProSoundEffects |
| frost | [9112761455](https://create.roblox.com/store/asset/9112761455) Convict Lake 1 | ProSoundEffects |
| marble | [9120552550](https://create.roblox.com/store/asset/9120552550) Waterfall Steady Stream 1 | ProSoundEffects |
| neon | [9112889082](https://create.roblox.com/store/asset/9112889082) Transformer Hum 1 | ProSoundEffects |
| vault | [9120526794](https://create.roblox.com/store/asset/9120526794) Water Drip Into Tin Bucket 5 | ProSoundEffects |

The five newest biomes use procedural BuildWorld scenery and Library meshes only. No new uploads.

## Generation log

Earlier Mumble, Wispwhisker and Truffle requests hit moderation. Sprig, Seraph, Peachscale, Rivet, Blink and Sunseed did not yield usable models. PetEgg texture export failed. Preserve the four successful Cube models and their portraits.

After account reactivation one inspected original Grumble render was rejected with “Moderation failed”. The response supplied no reason. SHA-256 40BB2DC8F66D42BCE23628AEC97F854D9B88B6154F7F6310FCC1ECFE4881C27F. No further attempts. All reference associations are local design notes.

Hatch audio uses impact 9119319842, tap 9120917813, air 9113070119 and crack 9113959343. Rewards layer plucked cello 98343299757051 and marimba 85627339784091. Motion manages the mining motor, filtered one-shots and reward timing. Earlier sparkle and spring cues are retired.
