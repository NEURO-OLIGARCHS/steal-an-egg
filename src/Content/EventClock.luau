-- One shared timetable. Every server and client derives the same schedule from UTC, so the
-- plaza board, the HUD and the server never disagree and nothing has to be replicated.
-- Hour layout in minutes: main 0-2, 10-12, 20-22 ... | Void 6-9, 36-39 | Christmas 13-15, 33-35, 53-55.
local Clock={}
Clock.Warning=10
Clock.events={
    golden={name="Golden Rush",color="ffc72e",detail="x2 income • Golden stones"},
    titan={name="Titan Invasion",color="ff7a3d",detail="Titan stones hatch giants"},
    storm={name="Mutation Storm",color="b45cff",detail="Mutations are far more likely"},
    meteor={name="Meteor Shower",color="ff5a2e",detail="Meteor stones drop two animals"},
    hunt={name="Guardian Hunt",color="3fe08a",detail="5% to hatch a guardian"},
    void={name="Void Eclipse",color="8a4dff",detail="Void stones • Void animals"},
    christmas={name="Christmas Rush",color="ff4d5e",detail="Gift stones • 8 festive animals",season="christmas"},
}
Clock.main={"golden","titan","storm","meteor","hunt"}
-- Seasonal content. Turning a season off hides its events and decor. Earned rewards stay with players.
Clock.seasons={
    christmas={enabled=true,from=DateTime.fromUniversalTime(2026,12,1).UnixTimestamp,to=DateTime.fromUniversalTime(2027,1,15).UnixTimestamp},
}
function Clock.season(id,now)
    local s=Clock.seasons[id]
    now=now or workspace:GetServerTimeNow()
    return s~=nil and s.enabled and now>=s.from and now<s.to
end
local MAIN,ROUND=600,600*#Clock.main
-- Shuffle per round. The first event never repeats the last one of the previous round.
local orders={}
local function shuffled(round)
    local rng=Random.new(round*7919+17)
    local list=table.clone(Clock.main)
    for i=#list,2,-1 do
        local j=rng:NextInteger(1,i)
        list[i],list[j]=list[j],list[i]
    end
    return list
end
local function order(round)
    if orders[round] then return orders[round] end
    local list=shuffled(round)
    -- Compare with the finished previous round. Only its first two slots can ever be swapped.
    local before=shuffled(round-1)
    if list[1]==before[#before] then list[1],list[2]=list[2],list[1] end
    orders[round]=list
    return list
end
local HOUR=3600
local fixed={
    {id="void",at={6*60,36*60},length=180},
    {id="christmas",at={13*60,33*60,53*60},length=120},
}
-- Studio only: "id|start|end" on workspace forces one event for testing.
local studio=game:GetService("RunService"):IsStudio()
local function forced()
    local text=studio and workspace:GetAttribute("EventOverride")
    if not text then return end
    local id,from,to=text:match("^(%w+)|([%d%.]+)|([%d%.]+)$")
    if id and Clock.events[id] then return {id=id,starts=tonumber(from),ends=tonumber(to)} end
end
local function gather(from,to)
    local list={}
    for slot=math.floor(from/MAIN)-1,math.floor(to/MAIN) do
        local starts=slot*MAIN
        local round=math.floor(starts/ROUND)
        table.insert(list,{id=order(round)[slot%#Clock.main+1],starts=starts,ends=starts+120})
    end
    for hour=math.floor(from/HOUR)-1,math.floor(to/HOUR) do
        for _,row in fixed do
            for _,offset in row.at do
                local starts=hour*HOUR+offset
                local season=Clock.events[row.id].season
                if not season or Clock.season(season,starts) then
                    table.insert(list,{id=row.id,starts=starts,ends=starts+row.length})
                end
            end
        end
    end
    table.sort(list,function(a,b) return a.starts<b.starts end)
    -- Both grids start before the window and end after it. Cut them at the same moment.
    while #list>0 and list[#list].starts>to do table.remove(list) end
    return list
end
-- Active event {id,starts,ends} or nil.
function Clock.active(now)
    now=now or workspace:GetServerTimeNow()
    local test=forced()
    if test then return now<test.ends and now>=test.starts and test or nil end
    for _,e in gather(now-HOUR/2,now) do
        if now>=e.starts and now<e.ends then return e end
    end
    return nil
end
-- The next count events after now, in order.
function Clock.upcoming(now,count)
    now=now or workspace:GetServerTimeNow()
    local out={}
    local test=forced()
    if test and now<test.starts then table.insert(out,test) end
    for _,e in gather(now,now+HOUR*2) do
        if #out>=(count or 1) then break end
        if e.starts>now then table.insert(out,e) end
    end
    return out
end
-- What the HUD shows: the active or the nearest event, and its phase: "active", "soon" (last 10 s) or "next".
function Clock.focus(now)
    now=now or workspace:GetServerTimeNow()
    local e=Clock.active(now)
    if e then return e,"active",e.ends-now end
    e=Clock.upcoming(now,1)[1]
    if not e then return nil end
    return e,e.starts-now<=Clock.Warning and "soon" or "next",e.starts-now
end
return Clock
