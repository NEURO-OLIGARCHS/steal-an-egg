return {
    id="neon", name="Neon Circuit", order=100, enabled=true, events=true,
    art="Tall Birch", color="3df6ff", palette={"23265a","2b2f6c","141433","1c1c46","36e6ff","ff3fd6","3df6ff"},
    lighting={tint="c4bcff", hour=20.5, density=.32},
    ambience=9112889082, soundPitch=1.3, theme="neon", recommended="43000000000000",
    index={{10000000000000,3000000000000},{50000000000000,15000000000000},{100000000000000,30000000000000}}, -- Cash and Speed for first, featured and complete.
    guardian="Voltail", title="Overcharge", motion="tilt", height=18,
    speed=59.4, accel=59, reach=7.45, recovery=1.82, kick=74,
    incomePercent=100, hpPercent=100, animals={34,74,75,76,77,35},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species, optional hp percent.
    fossils={
        {20,"Circuit",5,16,"LargeDiamond",{34,34,34,35,74,76}},
        {21,"Overclock",6,16,"Large Copper",{35,35,34,75,77},150},
    },
}
