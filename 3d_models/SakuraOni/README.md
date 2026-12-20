# Sakura Oni

## Animated rehearsal

Open **SakuraOniAnimated.rbxlx** and press **Play (F5)**. The 12.3-second routine cycles through idle, six forward steps, an overhead strike and a walking retreat. Drag to orbit and scroll to zoom. Keys **1–4** switch cameras. **I**, **W** and **F** start idle, walking and the attack. **Space** pauses or resumes the routine.

**SakuraOniAnimated.blend** has the 17-bone armature and keyed action at 30 fps. Timeline markers identify the clips and impact. The game uses these poses on a separate plaza character, with world movement, sound and effects supplied by SakuraPractice.

## Original static model

A static, standalone Roblox Studio prototype built from the four supplied views. The pose, armor, mask, horns, blossoms and kanabo are modeled in three dimensions. Seven meshes contain 12,272 triangles and 7,184 positions. No pet registration or uploads are needed.

Open **SakuraOni.rbxlx** and press **Play (F5)**. Drag to orbit and scroll to zoom. Keys **1–4** switch between the front, back, grip side and club end.

Studio keeps locally built meshes only for the current session. Play recreates them each time from the embedded data. To display the figure directly in Edit after reopening the prototype, run this once in its Command Bar.

```luau
local view = require(game.ReplicatedStorage.OniStudio)
view.stage()
view.build()
view.frame(math.rad(-3.5), math.rad(5), 1)
```

**SakuraOni.blend** is the editable Blender file. **SakuraOni.glb** includes per-corner colors and flat normals. **OniStudio.rbxmx** contains the standalone builder for reuse in a blank local place. Insert it under ReplicatedStorage and run the same commands in Edit. The stage and camera are optional. Calling only `view.build()` creates the figure at the origin.
