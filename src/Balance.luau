local N=require(script.Parent.Amount)
local C={}
local Content=script.Parent.Content
C.Zones={}
C.Biomes={}
C.Events=require(Content.Calendar)
-- Creature size IDs are persistent: name, model scale, income percent, display rank.
-- Small (1) is legacy and no longer rolled. Rank orders sizes from Normal to Giant.
C.Sizes={{"Small",.8,90,0},{"Normal",1,100,1},{"Big",1.6,150,2},{"Giant",9.5,450,5},{"Large",2.6,200,3},{"Huge",4.8,300,4},
    {"Titanic",12,600,6},{"Extra Giant",15,800,7}}
-- Ranch footprint grows slower than the model so huge pets can tower over the fence.
function C.footprint(id) return math.min(5,1+(C.Sizes[id or 2][2]-1)*.42) end
-- Extra pickup reach for big pets: their bodies keep players away from the centre.
function C.reach(id) return (C.footprint(id)-1)*2.8+(C.Sizes[id or 2][2]-1)*.35 end
-- Carried pets stay readable above the player.
function C.carryScale(id) return math.min(C.Sizes[id or 2][2],2.2) end
-- Size ID, base weight, luck exponent. Luck tilts the roll toward larger sizes.
C.SizeRoll={{2,84,0},{3,12,.38},{5,3,.65},{6,.8,.9},{4,.2,1.15},{7,.07,1.28},{8,.025,1.42}}
-- Minimum size rank by luck.
C.SizeFloor={{1000,7},{512,4},{128,3},{32,2}}
-- Egg name, spawn percent, physical scale, size-roll luck factor.
C.EggSizes={
    {"Small",25,.7,.5},
    {"Normal",60,1,1},
    {"Large",15,1.5,2.5},
}
local total=0
for _,egg in C.EggSizes do total+=egg[2] end
assert(total==100,"Invalid egg weights")
function C.eggSize(n)
    for i,egg in C.EggSizes do
        n-=egg[2]
        if n<=0 then return i end
    end
    error("Egg roll out of range")
end
function C.sizeRank(id) return C.Sizes[id or 2][4] end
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
C.StartSpeed=18
C.SpeedSlope=7.5
C.SpeedCap=132
C.ChaseMusic={asset=9041995870,volume=.19,playback=1.09,duck=.23,fade=.32}
C.TrainSeconds=1
C.Grace=1.35
C.Reserve=4
C.Lifetime=45
C.Respawn=15
C.Refill=32
C.Range=15
C.Tick=.16
C.Hatch=4
-- Regular eggs only. Parts per million at spawn, with a saturating tier tilt.
C.Luck={{1,568025},{2,270000},{4,110000},{8,36000},{16,10500},{32,2600},{64,1050},{128,700},{256,475},{512,350},{1000,300}}
C.LuckBoost=.28
C.LuckNames={[8]="LUCKY!",[32]="SUPER LUCKY!",[128]="MEGA LUCK!",[512]="ULTRA LUCK!",[1000]="JACKPOT!"}
C.RarityExponent=.58
local luckTables={}
function C.luckWeights(zone)
    zone=math.max(1,zone or 1)
    if luckTables[zone] then return luckTables[zone] end
    local g=1+C.LuckBoost*(zone-1)/(zone+10)
    local list,total={},0
    for i,pair in C.Luck do
        local w=pair[2]*g^(i-1)
        total+=w
        list[i]={pair[1],w}
    end
    for _,row in list do row[2]/=total end
    luckTables[zone]=list
    return list
end
function C.luckStep(luck)
    for i,pair in C.Luck do if luck<=pair[1] then return i end end
    return #C.Luck
end
function C.reveal(a,luck)
    luck=luck or 1
    local rarity=C.Animals[a[1]][4]
    local step=C.luckStep(luck)-1
    local power=math.clamp(math.max(rarity-1,C.Mutations[a[2]][6]*.6,C.sizeRank(a[3])-1,step*.5),0,5)
    local tint=a[2]>1 and C.Mutations[a[2]][3] or (rarity==1 and "ffbf52" or C.Colors[rarity])
    return C.Hatch+math.max(0,step-3)*.42,power,tint
end
C.PenX={-118,0,118}
C.Plaza={width=392,depth=280}
C.RanchBounds=Vector2.new(31.5,25)
C.BagLimit=48
-- Mutation IDs are persistent: name, income percent, tint, base weight, luck exponent, rank.
C.Mutations={{"",100,"ffffff",0,0,0},{"Golden",200,"ffcc24",500,0,1},{"Crystal",300,"54faff",170,.34,3},
    {"Sakura",400,"ff85b4",65,.68,5},{"Rainbow",600,"ce6cff",15,1.02,7},{"Frozen",250,"9fe8ff",300,.17,2},
    {"Infernal",350,"ff6a1f",110,.51,4},{"Shadow",500,"8a4dff",35,.85,6},{"Celestial",800,"fff0a0",5,1.19,8}}
-- Minimum mutation rank by luck. Luck at or above MutationSure always mutates.
C.MutationFloor={{1000,8},{512,5},{128,3}}
C.MutationSure=64
C.Sounds={impact=9119319842,tap=9120917813,air=9113070119,wood=85627339784091,pluck=98343299757051,
    alert=9120040597,breakRock=102760501381978,whoosh=132163823091536,crack=9113959343,
    pop=9120917813,coin=85627339784091,
    -- Hatch casino layer (Pro Sound Effects / APM, Roblox licensed library).
    slotTick=9119220620,slotRun=9119222953,slotJackpot=9119220836,win=1846251193,riser=1837834264,
    crack2=9113959332,coinRain=9119218533,swoosh=9119467870}
C.Runes = {
    {"Bedrock","Power",2,"+30% damage • Echo every 4th hit",30,3},
    {"Overdrive","Energy",3,"+20% drill rate",22,3},
    {"Tailwind","Speed",3,"+3 run speed",20,3},
    {"Harvest","CoinStack",2,"+35% income",30,4},
    {"Fault Line","Fire",4,"+15% critical hits",12,4},
    {"Prism","SuperLuck",5,"+8 pp mutation luck",8,3},
}
C.Echo={hits=4,bonus=35}
-- Base mutation chance in percent before luck and Prism.
C.BaseOdds=4
C.Milestones = {1,3,6,10,15,21,28,36}

-- Rank anchors in current drill order. Income, damage, HP, treadmill gain,
-- target seconds for the next drill and cost to buy this treadmill level.
local ranks={
    {3,5,25,2,33.34,0},
    {6,12,75,30,50,600},
    {15,25,180,600,65,200000},
    {24,55,400,36000,75,60000000},
    {75,130,1000,600000,95,14000000000},
    {220,320,2500,9000000,120,300000000000},
    {600,600,6000,120000000,165,3000000000000},
    {2500,1300,14000,3000000000,240,25000000000000},
    {6000,5000,50000,30000000000,480,200000000000000},
    {500000,60600,1000000,100000000000,1400,900000000000000},
    {3000000,450000,10000000,140000000000,2400,1600000000000000},
    {12000000,1250000,20000000,180000000000,3500,2400000000000000},
    {55000000,10000000,250000000,210000000000,5500,3200000000000000},
    {300000000,100000000,3000000000,240000000000,8900,4100000000000000},
    {1600000000,1400000000,42000000000,270000000000,13800,5200000000000000},
    {8000000000,25000000000,800000000000,300000000000,22000,6400000000000000},
    {45000000000,700000000000,24000000000000,340000000000,27000,7800000000000000},
}
-- After the authored ranks, scale HP with damage and Speed goals with
-- training gains. Bound the time component independently of currency.
C.Expansion={income=26000,damage=28000,gain=16000,time=10300,maxSeconds=36000}
C.RanchSlots={3,4,5,6,8,10,12}
local ranchCosts={"0","1500","60000","2000000","120000000","14000000000","3000000000000"}
local trailCosts={"250","25000","2500000","500000000","80000000000","4000000000000"}
C.Economy={}
function C.nextRecommendation(previous)
    return N.scale(previous,C.Expansion.gain,10000)
end
function C.economyLevel(level,previous)
    local income,damage,hp,gain,seconds,mill
    local anchor=ranks[level]
    if anchor then
        income,damage,hp=N.read(anchor[1]),N.read(anchor[2]),N.read(anchor[3])
        gain,seconds,mill=N.read(anchor[4]),N.read(math.round(anchor[5]*100)),N.read(anchor[6])
    else
        local phase=C.Expansion
        income=N.scale(previous.income,phase.income,10000)
        damage=N.scale(previous.damage,phase.damage,10000)
        hp=N.scale(previous.hp,phase.damage,10000)
        gain=N.scale(previous.gain,phase.gain,10000)
        seconds=N.scale(previous.centiseconds,phase.time,10000)
        local limit=N.read(phase.maxSeconds*100)
        if N.less(limit,seconds) then seconds=limit end
        mill=N.scale(previous.mill,phase.income,10000)
    end
    local slots=math.min(10,level)
    local rate=N.scale(income,slots)
    local product="0"
    for i=1,#seconds do
        product=N.add(N.scale(product,10),N.scale(rate,seconds:byte(i)-48))
    end
    return {income=income,hp=hp,gain=gain,damage=damage,mill=mill,price=N.scale(product,1,100),
        slots=slots,centiseconds=seconds,seconds=tonumber(seconds)/100}
end
local drillNames={"Bumble","Surge","Vortex","Solar","Pulsar","Fang","Blizzard","Nova","Tempest","Meteor","Quasar","Eclipse",
    "Mirage","Rime","Halo","Voltage","Midas"}
C.Drills={}
for level,name in drillNames do
    local row=C.economyLevel(level,C.Economy[level-1])
    C.Economy[level]=row
    C.Drills[level]={name,row.damage,level==1 and "0" or C.Economy[level-1].price,
        ({"ffb420","15cfff","bc66ff","ff5546","ff4dab","61e55e","32c5fe","9b69f7","ffd05b","ff8146","fa57af","a1fff1",
        "ff9a3c","8ce9ff","fff0c2","39f7ff","ffcf3a"})[level]}
end
function C.cost(kind,level)
    if kind=="Drill" then return C.Drills[level][3] end
    if kind=="Mill" then return C.Economy[level].mill end
    if kind=="Ranch" then return ranchCosts[level] end
    if kind=="Trail" then return trailCosts[level] end
    error("Unknown upgrade "..kind)
end
function C.walk(speed,runes)
    local early=4*(1-6/tonumber(N.add(speed,"6")))
    local decades=N.log(N.add(speed,"2"))-math.log10(2)
    return math.min(C.SpeedCap,C.StartSpeed+early+C.SpeedSlope*math.min(7,decades)+3*math.max(0,decades-7)+3*runes)
end
function C.guardSpeed(zone,target)
    -- Starter trips must also work before the first treadmill visit.
    if zone==1 then return C.StartSpeed-1.5 end
    return C.walk(target,0)-math.max(1.5,3.5-.15*(zone-2))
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
    local income=N.scale(C.Animals[a[1]][3],C.Mutations[a[2]][2],100)
    return N.scale(income,C.Sizes[a[3] or 2][3],100)
end
C.Rocks={}
local registered={}
C.Rewards={}
for zone,z in C.Zones do
    assert(#z.animals>0 and #z.fossils>0,"Empty biome "..z.id)
    assert(zone==1 or C.Zones[zone-1].order~=z.order,"Duplicate biome order "..tostring(z.order))
    if not z.recommended then z.recommended=C.nextRecommendation(C.Zones[zone-1].recommended) end
    local chase=C.guardSpeed(zone,z.recommended)
    z.accel*=chase/z.speed
    z.speed=chase
    z.nodes={}
    for _,id in z.animals do
        assert(not registered[id],"Species "..id.." already belongs to "..tostring(registered[id]))
        registered[id]=z.id
        local a=assert(C.Animals[id],"Missing animal in "..z.id)
        a[3]=N.scale(a[3],z.incomePercent,100)
        -- Same-rank higher rarities should still improve a ranch.
        if zone>=4 and a[4]>C.Animals[z.animals[1]][4] then
            a[3]=N.scale(a[3],zone==4 and 400 or 150,100)
        end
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
    -- One guaranteed maximum-luck egg per world, kept out of the normal node rotation.
    local j=z.jackpot
    if j then
        assert(not C.Rocks[j[1]],"Duplicate fossil "..j[1])
        for _,id in j[6] do assert(table.find(z.animals,id),"Invalid jackpot loot in "..z.id) end
        local hp=N.scale(N.scale(C.Economy[j[4]].hp,z.hpPercent,100),j[7] or 100,100)
        C.Rocks[j[1]]={j[2],j[3],hp,j[5],j[6],"ff4fd8",zone,jackpot=true}
        z.jackpotId=j[1]
    end
    local last=z.animals[#z.animals]
    local function reward(key,name,ids,tier,any)
        local values=z.index and z.index[tier]
        if not values then
            local level=C.Economy[z.fossils[1][4]]
            local pct=({1,3,6})[tier]
            values={N.scale(level.price,pct,100),N.scale(z.recommended,pct,100)}
        end
        table.insert(C.Rewards,{key=z.id.."_"..key,zone=zone,ids=ids,name=name,
            cash=N.read(values[1]),speed=N.read(values[2]),any=any})
    end
    reward("first","First find",z.animals,1,true)
    reward("find"..last,C.Animals[last][2],{last},2)
    reward("complete","Complete set",z.animals,3)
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
    return not a[4] and a[2]==1 and C.sizeRank(a[3])<=1 and C.Animals[a[1]][4]<4 and (not a[5] or a[5]=="")
end
C.Bounce={kick=36,distance=9,cooldown=8,protection=5}
return C
