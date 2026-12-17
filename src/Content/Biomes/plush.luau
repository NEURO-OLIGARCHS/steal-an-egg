return {
    id="plush", name="Plush World", order=30, enabled=true, events=true,
    art="Dogwood Tree", color="6be5fd", palette={"ffaacc","ffc6d7","a16cba","c892e1","fff1b6","66ffed","6be5fd"},
    lighting={tint="fff0e8", hour=12, density=.19},
    ambience=127571072834968, soundPitch=1.16, theme="plush", recommended="1000",
    index={{20000,500},{160000,4000},{640000,16000}}, -- Cash and Speed for first, featured and complete.
    guardian="Buttonberry", title="Marshmallow", motion="hop", height=16,
    speed=27, accel=30, reach=5.7, recovery=3.16, kick=53,
    incomePercent=100, hpPercent=100, animals={19,50,51,52,53,20},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species.
    fossils={
        {7,"Velvet",3,7,"LargeDiamond",{19,19,19,19,50,51}},
        {8,"Button Bloom",4,8,"Large Copper",{20,20,19,52,53}},
    },
}
