return {
    id="frost", name="Frostpine Hollow", order=80, enabled=true, events=true,
    art="Rough Pine", color="8fdcff", palette={"e6f0ff","f3f8ff","3c4a7a","4d5d92","ffffff","8fe3ff","9fd8ff"},
    lighting={tint="cfd6ff", hour=18.4, density=.3},
    ambience=9112761455, soundPitch=0.92, theme="frost", recommended="180000000000",
    guardian="Frostmaw", title="Frostmaw", motion="grump", height=18, patrol="lanes",
    speed=50.2, accel=51, reach=6.95, recovery=2.12, kick=68,
    incomePercent=100, hpPercent=100, animals={30,96,66,68,67,97,69,31},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance), optional hp percent.
    fossils={
        {16,"Rimeshard",5,13,"LargeDiamond",{30,31,66,68,96}},
        {17,"Glacier Heart",6,13,"LargeDiamond",{31,30,67,69,97,66,68,96},150},
    },
}
