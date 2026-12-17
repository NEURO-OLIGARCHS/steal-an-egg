return {
    id="vault", name="Gilded Vault", order=110, enabled=true, events=true,
    art="Palm_1", color="ffc93c", palette={"3a3046","443853","1d1722","2a2131","ffc93c","1fe67e","ffc93c"},
    lighting={tint="ffe7bd", hour=19.2, density=.27},
    ambience=9120526794, soundPitch=0.86, theme="vault", recommended="1600000000000000",
    index={{100000000000000,80000000000000},{400000000000000,160000000000000},{2000000000000000,320000000000000}}, -- Cash and Speed for first, featured and complete.
    guardian="Jadetusk", title="Jade Colossus", motion="stomp", height=20,
    speed=64, accel=63, reach=7.7, recovery=1.70, kick=77,
    incomePercent=100, hpPercent=100, animals={36,78,79,80,81,37},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species, optional hp percent.
    fossils={
        {22,"Coin Hoard",5,17,"Large Gold",{36,36,36,37,78,79}},
        {23,"Jade Idol",6,17,"Large Gold",{37,37,36,80,81},150},
    },
    -- Single deposit that always rolls x1000 luck. Stable fossil ID 24.
    jackpot={24,"Jackpot",6,17,"Large Gold",{37,80,81},400},
}
