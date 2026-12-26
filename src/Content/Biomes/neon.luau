return {
    id="neon", name="Neon Circuit", order=100, enabled=true, events=true,
    art="Tall Birch", color="3df6ff", palette={"23265a","2b2f6c","141433","1c1c46","36e6ff","ff3fd6","3df6ff"},
    lighting={tint="c4bcff", hour=20.5, density=.32},
    ambience=9112889082, soundPitch=1.3, theme="neon", recommended="120000000000000",
    guardian="Overcharge", title="Overcharge", motion="tilt", height=18, patrol="lanes",
    speed=59.4, accel=59, reach=7.45, recovery=1.82, kick=74,
    incomePercent=100, hpPercent=100, animals={34,100,74,76,75,101,77,35},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance), optional hp percent.
    fossils={
        {20,"Circuit",5,15,"LargeDiamond",{34,35,74,76,100}},
        {21,"Overclock",6,15,"Large Copper",{35,34,75,77,101,76,74,100},150},
    },
}
