"""Upright two-legged dinosaur: heavy skull on a neck, small arms, leaf or feather mane, two-part cape and a five-section tail."""
BONES = [("Root", None), ("Hips", "Root"), ("Chest", "Hips"), ("Neck1", "Chest"), ("Head", "Neck1"), ("Jaw", "Head"),
         ("Mane", "Neck1"), ("Cape1", "Chest"), ("Cape2", "Hips"), ("Charm", "Chest")]
for s in ("L", "R"):
    BONES += [("Lid_" + s, "Head"), ("Arm_" + s, "Chest"), ("Forearm_" + s, "Arm_" + s), ("Hand_" + s, "Forearm_" + s),
              ("Thigh_" + s, "Hips"), ("Shin_" + s, "Thigh_" + s), ("Foot_" + s, "Shin_" + s)]
for i in range(5):
    BONES.append(("Tail%d" % (i + 1), "Tail%d" % i if i else "Hips"))
FAMILY = dict(name="tyrant", bones=BONES, roles={})
