return {
    id="savanna", name="Sunbaked Savanna", order=70, enabled=true, events=true,
    art="Normal Tree", color="ffb347", palette={"f4c77a","f8d58f","b8552f","cf6b3a","e9c255","4fd8d0","ffb347"},
    lighting={tint="ffe6c4", hour=16.6, density=.24},
    ambience=9114894498, soundPitch=1.08, theme="savanna", recommended="6000000000",
    guardian="Sunshell", title="Sunshell", motion="stomp", height=16, patrol="lanes",
    speed=45.6, accel=47, reach=6.7, recovery=2.30, kick=65,
    incomePercent=100, hpPercent=100, animals={28,94,62,64,63,95,65,29},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance), optional hp percent.
    fossils={
        {14,"Dune Bloom",5,12,"Large Copper",{28,29,62,64,94}},
        {15,"Sun Relic",6,12,"Large Gold",{29,28,63,65,95,62,64,94},150},
    },
}
