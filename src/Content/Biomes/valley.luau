return {
    id="valley", name="Freak Valley", order=20, enabled=true, events=true,
    art="(Editable) Low Poly Mushrooms", color="ff5497", palette={"b178ea","c892f5","63329c","8f4ec4","ff82cf","24efde","ff5497"},
    lighting={tint="ffdbff", hour=16, density=.19},
    ambience=9114895030, soundPitch=0.84, theme="valley", recommended="30",
    guardian="GrandMorel", title="Grand Morel", motion="wobble", height=15,
    speed=22.8, accel=24, reach=5.45, recovery=3.38, kick=50,
    incomePercent=100, hpPercent=100, animals={17,46,47,84,48,49,85,18},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance).
    fossils={
        {4,"Sporecap",2,4,"Large Copper",{17,46,84}},
        {5,"Giggle Geode",3,5,"Large Gold",{17,18,47,48,49}},
        {6,"Wyrmwood",4,6,"LargeDiamond",{18,17,47,49,85}},
    },
}
