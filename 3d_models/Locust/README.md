# Locust

An independent, non-damaging plaza character reconstructed from the supplied PSX Locust turntable. The silhouette, stepped head and asymmetrical ivory face follow the footage. The movement was authored for this rig. No uploaded mesh, animation or texture is required.

## Studio viewer

Open **Locust.rbxlx** and start Play with F5. Drag to orbit and scroll to zoom. Space pauses or resumes. H toggles the head close-up. Keys 1–4 select front, three-quarter, profile and rear views. I, W and F restart the idle, walk and lunge respectively.

## Assets

- **LocustAnimated.blend** has an editable 20-bone armature and a 30 fps action with timeline markers. Idle starts on frame 1, Walk on 145, Lunge on 253 and Retreat on 343. Maximum reach is at 290.
- **LocustAnimated.glb** exports that action, skin and vertex colors. The fixed origin keeps foot travel relative to the moving root used in the game.
- **Locust.blend** and **Locust.glb** contain the undeformed model. The design is 18 studs tall and has 1,684 triangles. Vertex colors carry the shading. The face is a separate relief mesh.
- In the game, **LocustVigil** moves the character along the left side of the plaza, opposite Sakura Oni. **Content.Rigs.Locust** supplies geometry, anchors and four clips. **Motion** steps the client routine. The root travels 10.05 studs and returns over a 15.4-second cycle. There is no combat or loot logic.

The standalone scene creates the character locally on Play. The main place also builds it on demand, within 122 studs of the camera.
