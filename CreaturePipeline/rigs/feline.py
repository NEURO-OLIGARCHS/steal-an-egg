"""Pawed quadruped with a mane or ruff, floating halo, cloak and a five-section tail: lions, foxes, wolves."""
BONES = [("Root", None), ("Hips", "Root"), ("Chest", "Hips"), ("Neck1", "Chest"), ("Head", "Neck1"), ("Jaw", "Head"),
         ("Mane", "Head"), ("Halo", "Head"), ("Cloak1", "Chest"), ("Cloak2", "Hips"), ("Charm", "Neck1")]
for s in ("L", "R"):
    BONES += [("Ear_" + s, "Head"), ("Lid_" + s, "Head"),
              ("Shoulder_" + s, "Chest"), ("Elbow_" + s, "Shoulder_" + s), ("Palm_" + s, "Elbow_" + s),
              ("Thigh_" + s, "Hips"), ("Shin_" + s, "Thigh_" + s), ("Foot_" + s, "Shin_" + s)]
for i in range(5):
    BONES.append(("Tail%d" % (i + 1), "Tail%d" % i if i else "Hips"))
FAMILY = dict(name="feline", bones=BONES, roles={})
