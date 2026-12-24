return {
    id="valley", name="Oasis", order=20, enabled=true, events=true,
    art="Palm_1", color="24efde", palette={"b178ea","c892f5","63329c","8f4ec4","ff82cf","24efde","ff5497"},
    lighting={tint="ffdbff", hour=16, density=.19},
    ambience=9114895030, soundPitch=0.84, theme="valley", recommended="30",
    guardian="Morelmonarch", title="Grand Morel", motion="wobble", height=15, patrol="lanes",
    speed=22.8, accel=24, reach=5.45, recovery=3.38, kick=50,
    incomePercent=100, hpPercent=100, animals={17,46,47,84,48,49,85,18},
    -- Size IDs remain global. The first entry is for legacy reads only.
    eggSizes={{"Small",0,.7,.5,60},{"Normal",85,1,.75,100},{"Large",15,1.5,2,156}},
    normalHP=1250,
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance).
    fossils={
        {4,"Oasis",3,4,"Large Copper",{17,46,84,47,48,49,85,18},large={16,11,7,28,20,17.737,.21,.053}},
        {5,"Giggle Geode",3,5,"Large Gold",{17,18,47,48,49},archived=true},
        {6,"Scarab",3,6,"LargeDiamond",{17,46,47,48,49,85,18},large={20,7,35,20,17.737,.21,.053},tint="ffb326"},
    },
}
