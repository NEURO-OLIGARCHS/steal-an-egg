return {
    id="savanna", name="Sunbaked Savanna", order=70, enabled=true, events=true,
    art="Normal Tree", color="ffb347", palette={"f4c77a","f8d58f","b8552f","cf6b3a","e9c255","4fd8d0","ffb347"},
    lighting={tint="ffe6c4", hour=16.6, density=.24},
    ambience=9114894498, soundPitch=1.08, theme="savanna", recommended="6700000000",
    index={{2000000000,500000000},{10000000000,2500000000},{30000000000,7200000000}}, -- Cash and Speed for first, featured and complete.
    guardian="Scarabold", title="Sunshell", motion="stomp", height=16,
    speed=45.6, accel=47, reach=6.7, recovery=2.30, kick=65,
    incomePercent=100, hpPercent=100, animals={28,62,63,64,65,29},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species, optional hp percent.
    fossils={
        {14,"Dune Bloom",5,13,"Large Copper",{28,28,28,29,62,64}},
        {15,"Sun Relic",6,13,"Large Gold",{29,29,28,63,65},150},
    },
}
