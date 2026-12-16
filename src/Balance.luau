local N=require(script.Parent.Amount)
local C={}
local Content=script.Parent.Content
C.Zones={}
C.Biomes={}
C.Events=require(Content.Calendar)
-- Creature IDs are persistent. Giant remains readable for previously earned pets.
C.Sizes={{"Small",.8,90},{"Medium",1,100},{"Large",1.24,150},{"Giant",1.53,260}}
-- Egg name, spawn percent, physical scale, creature size percentages.
C.EggSizes={
    {"Small",25,.7,{85,14,1}},
    {"Normal",60,1,{65,30,5}},
    {"Large",15,1.5,{15,55,30}},
}
local total=0
for _,egg in C.EggSizes do
    total+=egg[2]
    local row=egg[4]
    assert(row[1]+row[2]+row[3]==100,"Invalid hatch size weights")
end
assert(total==100,"Invalid egg weights")
function C.eggSize(n)
    for i,egg in C.EggSizes do
        n-=egg[2]
        if n<=0 then return i end
    end
    error("Egg roll out of range")
end
for _,module in Content.Biomes:GetChildren() do
    if not module:IsA("ModuleScript") then continue end
    local zone=table.clone(require(module))
    assert(not C.Biomes[zone.id],"Duplicate biome "..zone.id)
    C.Biomes[zone.id]=zone
    if zone.enabled then table.insert(C.Zones,zone) end
end
table.sort(C.Zones,function(a,b) return a.order<b.order end)
C.Tiers={"Common","Uncommon","Rare","Epic","Legendary","Mythic"}
C.Colors={"f4ffe4","82ff55","45dfff","d488ff","ffce35","ff579e"}
C.Depth=168
C.Nodes=9
C.FossilSpacing=24
C.FirstDepth=50
C.SignRange=16
C.StartSpeed=18
C.SpeedSlope=7.5
C.SpeedCap=100
C.ChaseMusic={asset=9041995870,volume=.19,playback=1.09,duck=.23,fade=.32}
C.TrainSeconds=1
C.Grace=1.35
C.Reserve=4
C.Lifetime=35
C.Respawn=15
C.Refill=32
C.Range=15
C.Tick=.16
C.Hatch=4
C.Luck={{1,5900},{2,2280},{5,1300},{10,430},{25,80},{50,9},{100,1}}
C.RarityExponent=1.5
function C.reveal(a,luck)
    local rarity=C.Animals[a[1]][4]
    local power=math.clamp(math.max(rarity-1,(a[2]-1),a[3]==4 and 4 or a[3]==3 and 1 or 0,math.log(luck or 1,2)),0,5)
    local tint=a[2]>1 and C.Mutations[a[2]][3] or (rarity==1 and "ffbf52" or C.Colors[rarity])
    return C.Hatch+((luck or 1)>=25 and 1.85 or 0),power,tint
end
C.PenX={-46,46,-139,139}
C.Plaza={width=392,depth=280}
C.RanchBounds=Vector2.new(31.5,25)
C.BagLimit=48
C.Mutations={{"",1,"ffffff",0},{"Golden",2,"ffcc24",500},{"Crystal",3,"54faff",170},{"Sakura",4,"ff85b4",65},{"Rainbow",6,"ce6cff",15}}
C.Sounds={impact=9119319842,tap=9120917813,air=9113070119,wood=85627339784091,pluck=98343299757051,
    alert=9120040597,breakRock=102760501381978,whoosh=132163823091536,crack=9113959343,
    pop=9120917813,coin=85627339784091}
C.Runes = {
    {"Bedrock","Power",2,"+30% damage • Echo every 4th hit",30,3},
    {"Overdrive","Energy",3,"+20% drill rate",22,3},
    {"Tailwind","Speed",3,"+3 run speed",20,3},
    {"Harvest","CoinStack",2,"+35% income",30,4},
    {"Fault Line","Fire",4,"+15% critical hits",12,4},
    {"Prism","SuperLuck",5,"+8 pp mutation luck",8,3},
}
C.Echo={hits=4,bonus=35}
C.BaseOdds=0
for _,mutation in C.Mutations do C.BaseOdds+=mutation[4]/100 end
C.Milestones = {1,3,6,10,15,21,28,36}

-- Rates in basis points. A level uses its own phase for the transition into it.
C.Phases={
    {through=3,income=20000,damage=22500,hp=24000,gain=20000,time=14500},
    {through=6,income=24700,damage=24500,hp=26000,gain=22500,time=14200},
    {through=12,income=29000,damage=26000,hp=28200,gain=25000,time=13700},
    {through=17,income=31000,damage=27000,hp=29500,gain=31000,time=13200},
}
C.CostFactors={Drill=100,Mill=54,Ranch=72,Trail=46}
C.RanchSlots={3,4,5,6,8,10,12}
C.RanchLevels={1,2,3,5,7,9,11}
C.Economy={}
local income,damage,hp,gain,seconds="3","5","35","2","900"
local drillNames={"Bumble","Surge","Vortex","Solar","Pulsar","Fang","Blizzard","Nova","Tempest","Meteor","Quasar","Eclipse",
    "Mirage","Rime","Halo","Voltage","Midas"}
C.Drills={}
for level,name in drillNames do
    local phase
    for _,v in C.Phases do if level<=v.through then phase=v break end end
    if level>1 then
        income=N.scale(income,phase.income,10000)
        damage=N.scale(damage,phase.damage,10000)
        hp=N.scale(hp,phase.hp,10000)
        gain=N.scale(gain,phase.gain,10000)
        seconds=N.scale(seconds,phase.time,10000)
    end
    local slots=math.min(10,level)
    local price=N.scale(income,slots*tonumber(seconds),100)
    C.Economy[level]={income=income,hp=hp,gain=gain,damage=damage,price=price,slots=slots,seconds=tonumber(seconds)/100}
    C.Drills[level]={name,damage,level==1 and "0" or N.scale(C.Economy[level-1].price,C.CostFactors.Drill,100),
        ({"ffb420","15cfff","bc66ff","ff5546","ff4dab","61e55e","32c5fe","9b69f7","ffd05b","ff8146","fa57af","a1fff1",
        "ff9a3c","8ce9ff","fff0c2","39f7ff","ffcf3a"})[level]}
end
function C.cost(kind,level)
    if kind=="Drill" then return C.Drills[level][3] end
    local rank=level-1
    if kind=="Ranch" then rank=C.RanchLevels[level] end
    if kind=="Trail" then rank=level*2-1 end
    return N.scale(C.Economy[rank].price,C.CostFactors[kind],100)
end
function C.walk(speed,runes)
    local early=4*(1-6/tonumber(N.add(speed,"6")))
    return math.min(C.SpeedCap,C.StartSpeed+early+C.SpeedSlope*(N.log(N.add(speed,"2"))-math.log10(2))+3*runes)
end
function C.target(speed)
    for _,zone in C.Zones do
        local v=zone.recommended
        if N.less(speed,v) then return v end
    end
    return "1"..string.rep("0",#speed)
end
C.Trails={{"Breeze","TrailBlue",12,2,"45dfff"},{"Orchid","TrailPurple",25,3,"cc73ff"},{"Comet","TrailYellow",40,4,"ffe452"},
    {"Magma","TrailLava",60,5,"ff6839"},{"Aurora","TrailAurora",80,5,"40ffc5"},{"Prism","TrailRainbow",100,6,"ff5bb5"}}
function C.training(level,trail)
    local pct=trail>0 and C.Trails[trail][3] or 0
    return N.scale(C.Economy[level].gain,100+pct,100)
end
C.Animals={}
for id,entry in require(Content.Creatures) do
    local animal=table.clone(entry)
    animal[3]=C.Economy[entry[3]].income
    C.Animals[id]=animal
end
function C.rate(a)
    local income=N.scale(C.Animals[a[1]][3],C.Mutations[a[2]][2])
    return N.scale(income,C.Sizes[a[3] or 2][3],100)
end
C.Rocks={}
local registered={}
C.Rewards={}
for zone,z in C.Zones do
    assert(#z.animals>0 and #z.fossils>0,"Empty biome "..z.id)
    assert(zone==1 or C.Zones[zone-1].order~=z.order,"Duplicate biome order "..tostring(z.order))
    -- Retain the original escape margin at the recommended training level.
    local previous=18+5*math.log10((tonumber(z.recommended)+3)/3)
    local chaseBonus=C.walk(z.recommended,0)-previous
    z.accel*=(z.speed+chaseBonus)/z.speed
    z.speed+=chaseBonus
    z.nodes={}
    for _,id in z.animals do
        assert(not registered[id],"Species "..id.." already belongs to "..tostring(registered[id]))
        registered[id]=z.id
        local a=assert(C.Animals[id],"Missing animal in "..z.id)
        a[3]=N.scale(a[3],z.incomePercent,100)
    end
    for _,f in z.fossils do
        assert(not C.Rocks[f[1]],"Duplicate fossil "..f[1])
        for _,id in f[6] do assert(table.find(z.animals,id),"Invalid loot in "..z.id) end
        local hp=N.scale(C.Economy[f[4]].hp,z.hpPercent,100)
        -- Optional per-deposit toughness for a rare vein sharing its biome's rank.
        if f[7] then hp=N.scale(hp,f[7],100) end
        C.Rocks[f[1]]={f[2],f[3],hp,f[5],f[6],z.color,zone}
        table.insert(z.nodes,f[1])
    end
    local last=z.animals[#z.animals]
    local goal=(C.Zones[zone+1] or z).recommended
    local firstRank=z.fossils[1][4]
    local lastRank=z.fossils[#z.fossils][4]
    local function reward(key,name,ids,mult,any)
        local speed=N.scale(goal,key=="first" and 10 or key=="complete" and 25 or 15,100)
        if speed=="0" then speed="1" end
        local amount=N.scale(C.Animals[key=="complete" and last or ids[1]][3],mult)
        -- Tie milestones to the next useful purchase, including the last biome.
        if zone>1 or key~="first" then
            local rank=key=="first" and math.min(firstRank+1,lastRank) or key=="complete" and lastRank+1 or lastRank
            local pct=zone==1 and 100 or key=="first" and 30 or key=="complete" and 42 or 36
            local budget=N.scale(C.cost("Drill",math.min(rank,#C.Drills)),pct,100)
            if N.less(amount,budget) then amount=budget end
        end
        table.insert(C.Rewards,{key=z.id.."_"..key,zone=zone,ids=ids,name=name,cash=amount,speed=speed,any=any})
    end
    reward("first","First find",z.animals,5,true)
    reward("find"..last,C.Animals[last][2],{last},5)
    reward("complete","Complete set",z.animals,18)
end
local eventIds={}
for _,event in C.Events do
    assert(not eventIds[event.id],"Duplicate event "..event.id)
    eventIds[event.id]=true
    assert(event.interval>0 and event.duration>0 and #event.drops>0,"Invalid schedule or drops for "..event.id)
    for _,id in event.drops do assert(C.Animals[id],"Invalid event species "..tostring(id)) end
    if event.enabled then
        table.insert(C.Rewards,{key="event_"..event.id,zone=0,ids=event.drops,any=true,
            name=event.name,cash=N.scale(C.Animals[event.drops[1]][3],5)})
    end
    assert(not C.Rocks[event.fossil],"Duplicate event fossil")
    C.Rocks[event.fossil]={event.name,event.tier,C.Economy[event.rank].hp,event.mineral,event.drops,event.tint,event=event.id}
end
function C.eligible(reward,found)
    local count=0
    for _,id in reward.ids do if found[tostring(id)] then count+=1 end end
    return count>=(reward.any and 1 or #reward.ids)
end
function C.bulkSafe(a)
    return not a[4] and a[2]==1 and (a[3] or 2)<=2 and C.Animals[a[1]][4]<4 and (not a[5] or a[5]=="")
end
C.Bounce={kick=36,distance=9,cooldown=8,protection=5}
return C