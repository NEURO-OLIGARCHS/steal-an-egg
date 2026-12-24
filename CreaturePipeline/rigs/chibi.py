"""Big-headed two-legged guardian: plush toys, clockwork dolls, yetis. Unused bones cost nothing at runtime.
Neck1/Neck2 may be a spring, Back hangs behind the body (cape, key, quiver), Spin_* turn continuously."""
BONES = [("Root", None), ("Hips", "Root"), ("Chest", "Hips"), ("Neck1", "Chest"), ("Neck2", "Neck1"), ("Head", "Neck2"),
         ("Jaw", "Head"), ("Crest", "Head"), ("Back", "Chest"), ("Charm", "Chest"), ("SpinA", "Head"), ("SpinB", "Chest"), ("Tail1", "Hips")]
for s in ("L", "R"):
    BONES += [("Ear1_" + s, "Head"), ("Ear2_" + s, "Ear1_" + s), ("Lid_" + s, "Head"),
              ("Arm_" + s, "Chest"), ("Forearm_" + s, "Arm_" + s), ("Hand_" + s, "Forearm_" + s),
              ("Thigh_" + s, "Hips"), ("Shin_" + s, "Thigh_" + s), ("Foot_" + s, "Shin_" + s)]
FAMILY = dict(name="chibi", bones=BONES, roles={})
