return {
    id="valley", name="Freak Valley", order=20, enabled=true, events=true,
    art="(Editable) Low Poly Mushrooms", color="ff5497", palette={"b178ea","c892f5","63329c","8f4ec4","ff82cf","24efde","ff5497"},
    lighting={tint="ffdbff", hour=16, density=.19},
    ambience=9114895030, soundPitch=0.84, theme="valley", recommended="30",
    index={{1500,50},{12000,400},{48000,1600}}, -- Cash and Speed for first, featured and complete.
    guardian="GrandMorel", title="Grand Morel", motion="wobble", height=15,
    speed=22.8, accel=24, reach=5.45, recovery=3.38, kick=50,
    incomePercent=100, hpPercent=100, animals={17,46,47,48,49,18},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species.
    fossils={
        {4,"Sporecap",2,4,"Large Copper",{17,17,17,17,46}},
        {5,"Giggle Geode",3,5,"Large Gold",{17,17,17,18,47,48}},
        {6,"Wyrmwood",4,6,"LargeDiamond",{18,18,17,47,49}},
    },
}
