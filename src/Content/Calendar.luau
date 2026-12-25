-- Per-server lucky egg. Three equally likely tickets give the 2:1 split.
-- offset anchors it to minutes 26 and 56 of the hour, clear of every event in EventClock.
-- Fossil 13 and species 27 stay reserved for seasonal content.
local halfHour=30*60
return {
    {id="lucky50",name="×50 / ×100 Egg",enabled=true,starts=0,ends=0,offset=26*60,
        interval=halfHour,duration=halfHour,eligible={},luck={50,50,100},
        announcement="%s  •  A ×%d egg has spawned!"},
}
