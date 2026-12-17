return {
    id="jungle", name="Primal Jungle", order=10, enabled=true, events=true,
    art="Tall Birch", color="ffb534", palette={"69d441","80df4c","884932","b26532","72df42","12dcca","ffb534"},
    lighting={tint="fff9ea", hour=14, density=.19},
    ambience=9114892930, soundPitch=1.01, theme="jungle", recommended="5",
    index={{100,10},{400,40},{1600,160}}, -- Cash and Speed for first, featured and complete.
    guardian="Crownfang", title="Crownfang", motion="stomp", height=14,
    speed=16.5, accel=15, reach=5.2, recovery=3.60, kick=47,
    incomePercent=100, hpPercent=100, animals={15,42,43,44,45,16},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species.
    fossils={
        {1,"Sunstone",1,1,"Small Iron",{15,15,15,15}},
        {2,"Fernheart",2,2,"Large Copper",{15,15,15,16,42,45}},
        {3,"Raptor",3,3,"Large Gold",{16,16,15,43,44,42}},
    },
}
