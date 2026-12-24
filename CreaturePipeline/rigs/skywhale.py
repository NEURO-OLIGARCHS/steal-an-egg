"""Hovering sea beast: three-section feathered wings, four-section tail with flukes, halo and whiskers."""
BONES = [("Root", None), ("Hips", "Root"), ("Head", "Hips"), ("Jaw", "Head"), ("Halo", "Head")]
for i in range(4):
    BONES.append(("Tail%d" % (i + 1), "Tail%d" % i if i else "Hips"))
for s in ("L", "R"):
    BONES += [("Lid_" + s, "Head"), ("Horn_" + s, "Head"), ("Whisker1_" + s, "Head"), ("Whisker2_" + s, "Whisker1_" + s), ("Fluke_" + s, "Tail4"),
              ("Wing1_" + s, "Hips"), ("Wing2_" + s, "Wing1_" + s), ("Wing3_" + s, "Wing2_" + s), ("Fin_" + s, "Hips")]
FAMILY = dict(name="skywhale", bones=BONES, roles={})
