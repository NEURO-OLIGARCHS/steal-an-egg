return {
    id="cursed", name="Cursed Lands", order=40, enabled=true, events=true,
    art="Rough Pine", color="74ffed", palette={"434473","4b4a82","221f44","332960","9666c9","20eaca","74ffed"},
    lighting={tint="b5caff", hour=19, density=.36},
    ambience=9112775175, soundPitch=0.69, theme="cursed", recommended="100000",
    guardian="Locust", title="Locust", motion="walk", height=18, patrol=true,
    speed=31.8, accel=34, reach=5.95, recovery=2.94, kick=56,
    incomePercent=100, hpPercent=100, animals={21,88,38,39,89,40,41,22},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance).
    fossils={
        {9,"Witchglass",4,9,"LargeDiamond",{21,22,38,39,40,41,88,89}},
    },
}
