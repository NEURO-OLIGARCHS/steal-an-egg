return {
    id="celestial", name="Celestial Kingdom", order=60, enabled=true, events=true,
    art="Rough Pine", color="ffde63", palette={"94cdfc","b6deff","5a5eac","6f7ccc","ffe892","ffe694","ffde63"},
    lighting={tint="fff7ff", hour=10, density=.19},
    ambience=89952321071737, soundPitch=1.26, theme="celestial", recommended="200000000",
    guardian="Solstice", title="Solstice", motion="float", height=18, patrol="lanes",
    speed=41, accel=43, reach=6.45, recovery=2.50, kick=62,
    incomePercent=100, hpPercent=100, animals={25,92,58,60,59,93,61,26},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance).
    fossils={
        {11,"Nebula",5,11,"Large Gold",{25,58,60,92}},
        {12,"Star Crown",6,11,"LargeDiamond",{26,25,59,61,93,58,60,92},150},
    },
}
