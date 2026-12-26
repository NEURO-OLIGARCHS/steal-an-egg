-- One scheduled pair per server at minutes 26 and 56 UTC.
-- Fossil 13 and species 27 stay reserved for seasonal content.
local halfHour=30*60
return {
    {id="lucky50",name="×50 / ×100 Eggs",enabled=true,starts=0,ends=0,offset=26*60,
        interval=halfHour,duration=halfHour,eligible={},luck={50,100}},
}
