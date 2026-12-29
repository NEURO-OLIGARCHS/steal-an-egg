-- Collection goals. The only reward is a title above the player's name.
-- Profiles store the title as the row number, so append new rows and never move or remove old ones.
-- feats: server counters {eggs,giants,extra,mutated,secrets,guardians,events,deepest,twins,power}.
-- data: Found (set of species IDs as strings) and Variants (set of "a<species>m<mutation>").
local Creatures=require(script.Parent.Creatures)
local A={}
-- Bonus species by ID range. The biome index never asks for them.
A.groups={christmas={104,111},void={112,115},guardian={116,127},secret={128,139},rift={148,152}}
local MEDUSA,VOID,CHRISTMAS=139,10,11
function A.group(id)
    for name,r in A.groups do if id>=r[1] and id<=r[2] then return name end end
end
-- IDs 1-14 are retired and 27 is reserved, so only live biome species count towards the full index.
local function ordinary(id) return id>=15 and id~=27 and Creatures[id]~=nil and not A.group(id) end
local everything=0
for id in Creatures do if ordinary(id) then everything+=1 end end
local function species(data,match)
    local n=0
    for key in data.Found do
        local id=tonumber(key)
        if id and Creatures[id] and match(id) then n+=1 end
    end
    return n
end
local function group(name)
    return function(_,data) return species(data,function(id) return A.group(id)==name end) end
end
local function mutations(data)
    local seen={}
    for key in data.Variants do
        local id=tonumber(key:match("m(%d+)$"))
        if id and id>1 then seen[id]=true end
    end
    return seen
end
local function mutation(id)
    return function(_,data) return mutations(data)[id] and 1 or 0 end
end
local function feat(key)
    return function(feats) return tonumber(feats[key]) or 0 end
end
-- The profile sets survive from before the counters, so they can only raise a counter.
local function either(a,b)
    return function(feats,data) return math.max(a(feats,data),b(feats,data)) end
end
local function any() return true end
-- Name, description, title, title colour, goal, current value.
A.list={
    {name="Field Notes",detail="Discover 10 species",title="Collector",color="9ff06a",goal=10,value=function(_,d) return species(d,any) end},
    {name="Growing Family",detail="Discover 30 species",title="Zookeeper",color="58dcff",goal=30,value=function(_,d) return species(d,any) end},
    {name="Living Atlas",detail="Discover every biome species",title="Living Atlas",color="ffe45c",goal=everything,value=function(_,d) return species(d,ordinary) end},
    {name="Full Spectrum Find",detail="Discover a Prismatic species",title="Prismatic Eye",color="b8fbff",goal=1,
        value=function(_,d) return species(d,function(id) return Creatures[id][4]==15 end) end},
    {name="Hidden Truth",detail="Rescue a Secret animal",title="Secret Keeper",color="ff5bdc",goal=1,value=either(feat("secrets"),group("secret"))},
    {name="Anomaly Archive",detail="Discover 6 Secret species",title="Anomaly Hunter",color="d76bff",goal=6,value=group("secret")},
    {name="Eyes Closed",detail="Rescue Medusa",title="Gorgon Tamer",color="6dffa8",goal=1,
        value=function(_,d) return d.Found[tostring(MEDUSA)] and 1 or 0 end},
    {name="Something Odd",detail="Rescue a mutated animal",title="Mutant",color="b6ff4d",goal=1,
        value=either(feat("mutated"),function(_,d) return next(mutations(d)) and 1 or 0 end)},
    {name="Gene Library",detail="Find all 8 natural mutations",title="Geneticist",color="7df7d0",goal=8,value=function(_,d)
        local n=0
        for id in mutations(d) do if id<VOID then n+=1 end end
        return n
    end},
    {name="Into the Void",detail="Find a Void mutation",title="Voidwalker",color="a66bff",goal=1,value=mutation(VOID)},
    {name="Festive Spirit",detail="Find a Christmas mutation",title="Merry Mutant",color="ff7580",goal=1,season="christmas",value=mutation(CHRISTMAS)},
    {name="Big Friend",detail="Rescue a giant animal",title="Giant Tamer",color="ffb04d",goal=1,value=feat("giants")},
    {name="Off the Scale",detail="Rescue an Extra Giant animal",title="Colossus",color="ff8a3c",goal=1,value=feat("extra")},
    {name="Titan Herd",detail="Rescue 10 giant animals",title="Titan Rancher",color="ff6a3a",goal=10,value=feat("giants")},
    {name="Out There",detail="Reach the 4th biome",title="Explorer",color="8fe0ff",goal=4,value=feat("deepest")},
    {name="Far Horizon",detail="Reach the 8th biome",title="Pathfinder",color="6fb8ff",goal=8,value=feat("deepest")},
    {name="Edge of the World",detail="Reach the 12th biome",title="Summit Legend",color="ff7a4a",goal=12,value=feat("deepest")},
    {name="Small but Fierce",detail="Rescue a collectible guardian",title="Guardian Friend",color="5df29b",goal=1,value=either(feat("guardians"),group("guardian"))},
    {name="Council of Twelve",detail="Discover all 12 collectible guardians",title="High Warden",color="ffd65a",goal=12,value=group("guardian")},
    {name="Party Time",detail="Join your first event",title="Party Starter",color="ff8fd0",goal=1,value=feat("events")},
    {name="Never Miss One",detail="Join 6 different events",title="Event Hero",color="ff9b52",goal=6,value=feat("events")},
    {name="Shell Breaker",detail="Crack 100 eggs",title="Egg Cracker",color="ffe9a8",goal=100,value=feat("eggs")},
    {name="Egg Machine",detail="Crack 2000 eggs",title="Shell Shocker",color="ffc72e",goal=2000,value=feat("eggs")},
    {name="Two of a Kind",detail="Crack 10 Meteor stones",title="Double Trouble",color="ff6a4a",goal=10,value=feat("twins")},
    {name="Overcharged",detail="Crack 5 scheduled ×50 or ×100 eggs",title="Powerhouse",color="5fffe1",goal=5,value=feat("power")},
    {name="Winter Wonderland",detail="Collect all 8 Christmas animals",title="Winter Legend",color="c9f1ff",goal=8,season="christmas",value=group("christmas")},
}
-- Current value (capped at the goal) and the goal.
function A.progress(index,feats,data)
    local row=A.list[index]
    return math.min(row.value(feats or {},data),row.goal),row.goal
end
function A.check(index,feats,data)
    if not A.list[index] then return false end
    local value,goal=A.progress(index,feats,data)
    return value>=goal
end
return A
