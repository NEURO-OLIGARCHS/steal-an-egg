"""Plantigrade quadruped with two-section ears, eyelids, jaw, trunk, saddle drapes and a loose load on its back."""
BONES = [("Root", None), ("Hips", "Root"), ("Chest", "Hips"), ("Head", "Chest"), ("Jaw", "Head"), ("Hoard", "Hips")]
for side in ("L", "R"):
    BONES += [("Ear1_" + side, "Head"), ("Ear2_" + side, "Ear1_" + side), ("Lid_" + side, "Head"),
              ("Drape_" + side, "Hips"),
              ("Shoulder_" + side, "Chest"), ("Elbow_" + side, "Shoulder_" + side), ("Palm_" + side, "Elbow_" + side),
              ("Thigh_" + side, "Hips"), ("Shin_" + side, "Thigh_" + side), ("Foot_" + side, "Shin_" + side)]
for stem, parent, count in (("Trunk", "Head", 5), ("Tail", "Hips", 3)):
    for i in range(count):
        BONES.append((stem + str(i + 1), parent))
        parent = stem + str(i + 1)
FAMILY = dict(name="elephant", bones=BONES, roles={})
