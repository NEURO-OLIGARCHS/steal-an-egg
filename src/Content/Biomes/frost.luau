return {
    id="frost", name="Frostpine Hollow", order=80, enabled=true, events=true,
    art="Rough Pine", color="8fdcff", palette={"e6f0ff","f3f8ff","3c4a7a","4d5d92","ffffff","8fe3ff","9fd8ff"},
    lighting={tint="cfd6ff", hour=18.4, density=.3},
    ambience=9112761455, soundPitch=0.92, theme="frost", recommended="120000000000",
    index={{30000000000,72000000000},{100000000000,120000000000},{300000000000,360000000000}}, -- Cash and Speed for first, featured and complete.
    guardian="Yetiny", title="Frostmaw", motion="grump", height=18,
    speed=50.2, accel=51, reach=6.95, recovery=2.12, kick=68,
    incomePercent=100, hpPercent=100, animals={30,66,67,68,69,31},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species, optional hp percent.
    fossils={
        {16,"Rimeshard",5,14,"LargeDiamond",{30,30,30,31,66,68}},
        {17,"Glacier Heart",6,14,"LargeDiamond",{31,31,30,67,69},150},
    },
}
