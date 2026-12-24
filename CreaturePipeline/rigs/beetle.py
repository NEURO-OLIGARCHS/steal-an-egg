"""Six-legged beetle with opening wing cases, hind wings, mandibles and two-section antennae."""
BONES = [("Root", None), ("Hips", "Root"), ("Chest", "Hips"), ("Head", "Chest"), ("Horn", "Head"), ("Core", "Hips")]
for s in ("L", "R"):
    BONES += [("Lid_" + s, "Head"), ("Mandible_" + s, "Head"), ("Antenna1_" + s, "Head"), ("Antenna2_" + s, "Antenna1_" + s),
              ("Shell_" + s, "Hips"), ("Wing_" + s, "Hips")]
    for row, parent in (("A", "Chest"), ("B", "Hips"), ("C", "Hips")):
        BONES += [("Femur%s_%s" % (row, s), parent), ("Tibia%s_%s" % (row, s), "Femur%s_%s" % (row, s)),
                  ("Claw%s_%s" % (row, s), "Tibia%s_%s" % (row, s))]
FAMILY = dict(name="beetle", bones=BONES, roles={})
