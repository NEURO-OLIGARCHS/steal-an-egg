return {
    id="factory", name="Monster Factory", order=50, enabled=true, events=true,
    art="Stall", color="48d2ff", palette={"676182","595977","393955","464160","ffc729","ff883d","48d2ff"},
    lighting={tint="ffe1bc", hour=17, density=.19},
    ambience=6151863159, soundPitch=0.93, theme="factory", recommended="5200000",
    index={{10000000,800000},{20000000,1600000},{80000000,6200000}}, -- Cash and Speed for first, featured and complete.
    guardian="Ticktock", title="Longspring", motion="clock", height=20,
    speed=36.4, accel=39, reach=6.2, recovery=2.72, kick=59,
    incomePercent=100, hpPercent=100, animals={23,54,55,56,57,24},
    -- Stable fossil ID, title, rarity, economy rank, mineral mesh, weighted species.
    fossils={
        {10,"Clockwork",5,10,"Large Copper",{23,23,23,24,54,55,56,57}},
    },
}
