return {
    id="jungle", name="Primal Jungle", order=10, enabled=true, events=true,
    art="Tall Birch", color="ffb534", palette={"69d441","80df4c","884932","b26532","72df42","12dcca","ffb534"},
    lighting={tint="fff9ea", hour=14, density=.19},
    ambience=9114892930, soundPitch=1.01, theme="jungle", recommended="5",
    guardian="Crowntyrant", title="Crownfang", motion="stomp", height=14, patrol="lanes",
    speed=16.5, accel=15, reach=5.2, recovery=3.60, kick=47,
    incomePercent=100, hpPercent=100, animals={82,15,45,42,83,43,44,16},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance).
    eggSizes={{"Small",0,.7,.5,60},{"Normal",85,1,.75,100},{"Large",15,1.5,2,156}},
    fossils={
        {1,"Ancient Jungle",1,1,"Small Iron",{15,82,42,45,83,43,16,44},large={26,26,19,10,17,1.94,.015,.045},tint="54ff6a"},
        {2,"Fernheart",2,2,"Large Copper",{15,16,42,45,82,83,43,44},214,large={4,.25,22,3,3,21,46,.75}},
        {3,"Raptor",3,3,"Large Gold",{16,15,43,44,42},archived=true},
    },
}
