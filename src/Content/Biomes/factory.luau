return {
    id="factory", name="Monster Factory", order=50, enabled=true, events=true,
    art="Stall", color="48d2ff", palette={"676182","595977","393955","464160","ffc729","ff883d","48d2ff"},
    lighting={tint="ffe1bc", hour=17, density=.19},
    ambience=6151863159, soundPitch=0.93, theme="factory", recommended="5000000",
    guardian="Longspring", title="Longspring", motion="clock", height=20, patrol="lanes",
    speed=36.4, accel=39, reach=6.2, recovery=2.72, kick=59,
    incomePercent=100, hpPercent=100, animals={90,23,54,55,91,56,57,24},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, species IDs (weights in Balance).
    -- Monster Vat mirrors Clockwork. Clockwork stays last because events use the final deposit.
    fossils={
        {26,"Monster Vat",5,10,"Large Copper",{23,24,54,55,56,57,90,91}},
        {10,"Clockwork",5,10,"Large Copper",{23,24,54,55,56,57,90,91}},
    },
}
