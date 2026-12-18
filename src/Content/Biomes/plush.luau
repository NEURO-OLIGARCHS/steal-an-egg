return {
    id="plush", name="Plush World", order=30, enabled=true, events=true,
    art="Dogwood Tree", color="6be5fd", palette={"ffaacc","ffc6d7","a16cba","c892e1","fff1b6","66ffed","6be5fd"},
    lighting={tint="fff0e8", hour=12, density=.19},
    ambience=127571072834968, soundPitch=1.16, theme="plush", recommended="400",
    guardian="Buttonberry", title="Marshmallow", motion="hop", height=16,
    speed=27, accel=30, reach=5.7, recovery=3.16, kick=53,
    incomePercent=100, hpPercent=100, animals={19,50,51,52,53,20,86,87},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species.
    fossils={
        {7,"Velvet",3,7,"LargeDiamond",{19,19,19,19,50,51,86}},
        -- Playtest: this egg was 4/5 Epic; now half Rare so the biome reads Rare-first.
        {8,"Button Bloom",4,8,"Large Copper",{20,19,19,51,52,53,87}},
    },
}
