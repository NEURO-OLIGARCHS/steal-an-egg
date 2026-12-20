local N=require(script.Parent.Amount)
local C={}
local Content=script.Parent.Content
C.Zones={}
C.Biomes={}
C.Events=require(Content.Calendar)
-- Creature size IDs are persistent: name, model scale, income percent, display rank.
-- Small (1) is legacy and no longer rolled. Rank orders sizes from Normal to Giant.
C.Sizes={{"Small",.8,90,0},{"Normal",1,100,1},{"Big",1.6,153,2},{"Giant",9.5,414,5},{"Large",2.6,197,3},{"Huge",4.8,270,4},
    {"Titanic",12,414,6},{"Extra Giant",15,414,7}}
-- Ranch footprint grows slower than the model so huge pets can tower over the fence.
function C.footprint(id) return math.min(5,1+(C.Sizes[id or 2][2]-1)*.42) end
-- Extra pickup reach for big pets: their bodies keep players away from the centre.
function C.reach(id) return (C.footprint(id)-1)*2.8+(C.Sizes[id or 2][2]-1)*.35 end
-- Carried pets stay readable above the player.
function C.carryScale(id) return math.min(C.Sizes[id or 2][2],2.2) end
-- Size ID, base weight, luck exponent. Luck tilts the roll toward larger sizes.
C.SizeRoll={{2,84,0},{3,12,.38},{5,3,.65},{6,.8,.9},{4,.2,1.15},{7,.07,1.28},{8,.025,1.42}}
C.BigSizeScale={.25,1}
-- Egg name, spawn percent, physical scale, size-roll luck factor.
-- Name, weight, visual scale, luck multiplier, HP percent. Big eggs take longer for
-- more luck; the weighted mean HP stays near 105% so drilling is not slower overall.
C.EggSizes={
    {"Small",25,.7,.5,60},
    {"Normal",60,1,1,100},
    {"Large",15,1.5,2.5,200},
}
function C.eggHP(rock,eggSize) return N.scale(C.Rocks[rock][3],C.EggSizes[eggSize or 2][5],100) end
-- World pets are drawn this much taller (approved 2026-12-19); ranch spacing follows it.
C.PetScale=1.5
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
C.Tiers={"Common","Uncommon","Rare","Epic","Legendary","Mythic","Secret"}
C.Colors={"f4ffe4","82ff55","45dfff","d488ff","ffce35","ff579e","ff415b"}
-- One coordinate system for terrain, triggers, spawns and projected routes.
function C.zoneDepth(i)
    return 182+22*(i-1)
end
function C.entry(i)
    return (i-1)*(C.zoneDepth(1)+C.zoneDepth(i-1))/2
end
C.RouteLength=C.entry(#C.Zones+1)
function C.zoneAt(z)
    for i=2,#C.Zones do
        if -z<C.entry(i) then return i-1 end
    end
    return #C.Zones
end
-- World distance per original route stud. Plaza and training keep base WalkSpeed.
C.RouteScale=220/168
C.Nodes=9
function C.siteCount(zone)
    return math.max(C.Nodes,math.round(C.zoneDepth(zone)*C.Nodes/220))
end
C.FossilSpacing=24
C.FirstDepth=50*C.RouteScale
C.SignRange=16
C.StartSpeed=18
C.SpeedSlope=7.5
C.SpeedCap=132
-- One background track for the whole map ("Marimba Sunshine", Creator Store, DistrokidOfficial).
-- Alternatives verified to load: 97559387448648 Azure Island, 112135643561867 Calmed Down Mind Adventuring.
C.Music={asset=86098854099019,volume=.12}
C.ChaseMusic={asset=9041995870,volume=.19,playback=1.09,duck=.23,fade=.32}
C.TrainSeconds=1
-- Playtest stage 6: optional active training bonus. Clicks or taps on the belt fill a charge (server
-- caps the accepted rate), the charge leaks when idle, and a full charge doubles training for a while.
C.Boost={need=40,duration=10,mult=2,maxRate=8,leak=3}
-- Pickup protection: a carried pet cannot be knocked loose for this long.
C.Grace=3
-- Pursuit tuning. Rubber band: beyond near studs the guardian gains pull*v per
-- stud up to cap*v, so a slower player cannot farm a head start; a faster one
-- still escapes. A caught pet goes back beside the guard post, locked for
-- catchLock, and the guardian returns home at returnBoost after a short stun.
-- While the pickup protection lasts the guardian shadows at reach+shadow studs.
-- A fresh hatchling hops, hovers and lands; it cannot be picked up meanwhile.
C.HatchLock=1.75
C.Chase={margin=1.05,near=14,pull=.012,cap=.3,lead=.25,shadow=3,catchLock=3,stun=.6,returnBoost=2.2}
-- Playtest stage 5: first-session guide. New profiles start at step 1; older profiles skip the guide.
-- Steps advance on the server from real actions (see Ranch tutorial()).
C.Tutorial={firstChase=.8,intro=7,steps={
    {"Find","Cross the red line and find an egg"},
    {"Crack","Hold your drill on the egg to crack it"},
    {"Pick","Pick up the pet that hatched"},
    {"Run","RUN! Cross the red line before the guardian catches you"},
    {"Place","Take it home and place it on your ranch"},
    {"Train","Run on the treadmill: Speed lets you outrun stronger guardians"},
    {"Drill","Buy the Surge drill in the Drill Shop: stronger drills crack rarer eggs"},
    {"Explore","Trails boost training. Index tracks every pet you find"},
}}
C.Reserve=4
C.Lifetime=35
C.Respawn=15
C.Refill=32
C.Range=15
C.Tick=.16
C.Hatch=4
-- Regular eggs only. Parts per million at spawn, with a saturating tier tilt.
C.Luck={{1,568025},{2,270000},{4,110000},{8,36000},{16,10500},{32,2600},{64,1050},{128,700},{256,475},{512,350},{1000,300}}
C.LuckBoost=.28
C.LuckNames={[8]="LUCKY!",[32]="SUPER LUCKY!",[128]="MEGA LUCK!",[512]="ULTRA LUCK!",[1000]="JACKPOT!"}
C.MaxLuck=C.Luck[#C.Luck][1]
C.RarityExponent=.62
C.SizeExponent=1.15
C.MutationExponent=.9
C.MutationCap=.92
C.MaxLuckSizeRank=4
C.MaxLuckMutationRank=6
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
-- Highest tier at or below the luck value, so fractional luck (x2.22) climbs to x2, not x4.
function C.luckStep(luck)
    local step=1
    for i,pair in C.Luck do if luck>=pair[1]-1e-6 then step=i end end
    return step
end
-- Developer request: fractional egg luck. A rolled tier is spread log-symmetrically inside its band
-- (x1 only upward), so x1.5 rolls slightly better than x1.4 through the same continuous loot formula.
function C.luckAtFraction(luck,u)
    if luck>=C.MaxLuck then return luck end
    local power=luck==1 and u*.5 or u-.5
    return math.max(1,math.floor(luck*2^power*100+.5)/100)
end
local luckSamples={}
function C.luckSamples(zone)
    zone=zone or 1
    if luckSamples[zone] then return luckSamples[zone] end
    local samples={}
    for _,pair in C.luckWeights(zone) do
        local count=pair[1]==C.MaxLuck and 1 or 16
        for i=1,count do
            table.insert(samples,{C.luckAtFraction(pair[1],(i-.5)/count),pair[2]/count})
        end
    end
    luckSamples[zone]=samples
    return samples
end
function C.spreadLuck(rng,luck)
    if luck>=C.MaxLuck then return luck end
    local u=rng:NextNumber()
    return C.luckAtFraction(luck,u)
end
function C.luckText(luck)
    return luck%1==0 and string.format("×%d LUCK",luck) or string.format("×%.2f LUCK",luck)
end
-- Guardian difficulty ladder by biome (developer screenshot): emoji, English label, colour.
C.Difficulty={{"Easy","😄","5cf27a"},{"Normal","🙂","a8f04c"},{"Medium","😐","ffe14a"},{"Tricky","😬","ffc23a"},
    {"Hard","😣","ff9a3c"},{"Insane","😡","ff5a3c"},{"Extreme","🤬","ff3f6e"},{"Brutal","😈","d65cff"},
    {"Nightmare","👹","a35cff"},{"Deadly","💀","ff2f2f"},{"Impossible","☠️","ff1a8c"}}
function C.difficulty(zone) return C.Difficulty[math.clamp(zone,1,#C.Difficulty)] end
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
C.Mutations={{"",100,"ffffff",0,0,0},{"Golden",250,"ffcc24",500,0,1},{"Crystal",180,"54faff",170,.34,3},
    {"Sakura",230,"ff85b4",65,.68,5},{"Rainbow",350,"ce6cff",15,1.02,7},{"Frozen",120,"9fe8ff",300,.17,2},
    {"Infernal",210,"ff6a1f",110,.51,4},{"Shadow",300,"8a4dff",35,.85,6},{"Celestial",400,"fff0a0",5,1.19,8}}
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

-- Drill order: legacy base rate, damage, HP, belt gain per tick, next drill price, mill price.
local ranks={
    {3,5,25,2,100,0},
    {5,12,72,5,250,2500},
    {15,30,180,12,850,95000},
    {70,75,375,60,6500,550000},
    {150,200,1000,400,24000,2000000},
    {240,500,2500,1250,110000,15000000},
    {1650,1200,6000,4000,700000,80000000},
    {3600,2800,14000,10000,5500000,180000000},
    {14000,10000,50000,25000,50000000,450000000},
    {65000,50000,300000,50000,210000000,900000000},
    {320000,250000,1500000,100000,600000000,2500000000},
    {700000,2000000,12000000,400000,2000000000,5500000000},
    {1600000,10000000,60000000,1500000,16500000000,15000000000},
    {8000000,50000000,300000000,8000000,85000000000,29000000000},
    {40000000,250000000,1500000000,36000000,450000000000,60000000000},
    {200000000,1250000000,7500000000,200000000,2350000000000,250000000000},
    {1000000000,6250000000,37500000000,1200000000,12000000000000,900000000000},
}
-- First discovery award at the lowest local rarity, and base dollars/s by permanent ID.
local economy={
    jungle={cash=100,speed=10,rates={[15]=3,[42]=5,[43]=15,[44]=5,[45]=2,[16]=150,[82]=3,[83]=5}},
    valley={cash=1500,speed=50,rates={[17]=70,[46]=100,[47]=150,[48]=180,[49]=320,[18]=2500,[84]=150,[85]=320}},
    plush={cash=35000,speed=500,rates={[19]=1650,[50]=2100,[51]=2800,[52]=3600,[53]=8500,[20]=18500,[86]=1650,[87]=3600}},
    cursed={cash=250000,speed=70000,rates={[21]=14000,[38]=17000,[39]=21000,[40]=28000,[41]=38000,[22]=55000,[88]=14000,[89]=28000}},
    factory={cash=1200000,speed=3600000,rates={[23]=65000,[54]=85000,[55]=110000,[56]=140000,[57]=180000,[24]=260000,[90]=65000,[91]=140000}},
    celestial={cash=6000000,speed=90000000,rates={[25]=320000,[58]=400000,[59]=700000,[60]=520000,[61]=950000,[26]=1300000,[92]=320000,[93]=700000}},
    savanna={cash=30000000,speed=1600000000,rates={[28]=1600000,[62]=2000000,[63]=3500000,[64]=2600000,[65]=4800000,[29]=6500000,[94]=1600000,[95]=3500000}},
    frost={cash=150000000,speed=20000000000,rates={[30]=8000000,[66]=10000000,[67]=17500000,[68]=13000000,[69]=24000000,[31]=32500000,[96]=8000000,[97]=17500000}},
    marble={cash=750000000,speed=550000000000,rates={[32]=40000000,[70]=50000000,[71]=65000000,[72]=88000000,[73]=120000000,[33]=160000000,[98]=40000000,[99]=88000000}},
    neon={cash=3000000000,speed=20000000000000,rates={[34]=200000000,[74]=250000000,[75]=440000000,[76]=325000000,[77]=600000000,[35]=800000000,[100]=200000000,[101]=440000000}},
    vault={cash=15000000000,speed=100000000000000,rates={[36]=1000000000,[78]=1250000000,[79]=6000000000,[80]=2200000000,[81]=3000000000,[37]=4000000000,[102]=1000000000,[103]=2200000000}},
}
local rarityOverrides={[16]=5,[17]=1,[46]=1,[47]=2,[18]=6,[79]=7}
-- Percent at 1x, keyed by fossil ID then species ID. Luck tilts these weights once.
local loot={
    [1]={[15]=25,[82]=75},
    [2]={[15]=30,[16]=0.03,[42]=26.25,[45]=24.97,[82]=10,[83]=8.75},
    [3]={[16]=0.06,[15]=5,[43]=35,[44]=29.94,[42]=30},
    [4]={[17]=48.4,[46]=45,[84]=6.6},
    [5]={[17]=37,[18]=0.01,[47]=37,[48]=25.99},
    [6]={[18]=0.015,[17]=19.985,[47]=55,[49]=18.75,[85]=6.25},
    [7]={[19]=41.25,[50]=30,[51]=15,[86]=13.75},
    [8]={[20]=3,[19]=41.25,[52]=24,[53]=10,[51]=13.75,[87]=8},
    [9]={[21]=28.5,[22]=2,[38]=26,[39]=22,[40]=6,[41]=4,[88]=9.5,[89]=2},
    [10]={[23]=28.5,[24]=2,[54]=26,[55]=22,[56]=6,[57]=4,[90]=9.5,[91]=2},
    [11]={[25]=37.5,[58]=32,[60]=18,[92]=12.5},
    [12]={[26]=3,[25]=78,[59]=9.75,[61]=6,[93]=3.25},
    [14]={[28]=37.5,[29]=1,[62]=32,[64]=17,[94]=12.5},
    [15]={[29]=3,[28]=78,[63]=9.75,[65]=6,[95]=3.25},
    [16]={[30]=37.5,[31]=1,[66]=32,[68]=17,[96]=12.5},
    [17]={[31]=3,[30]=78,[67]=9.75,[69]=6,[97]=3.25},
    [18]={[32]=37.5,[33]=1,[70]=32,[71]=17,[98]=12.5},
    [19]={[33]=3,[32]=78,[72]=9.75,[73]=6,[99]=3.25},
    [20]={[34]=37.5,[35]=1,[74]=32,[76]=17,[100]=12.5},
    [21]={[35]=3,[34]=78,[75]=9.75,[77]=6,[101]=3.25},
    [22]={[36]=48.75,[37]=1,[78]=33.98,[79]=0.02,[102]=16.25},
    [23]={[37]=3,[36]=78,[80]=9.75,[81]=6,[103]=3.25},
}
C.PoolWeights={}
C.Expansion={income=26000,damage=28000,gain=16000}
C.RanchSlots={3,4,5,6,8,10,12}
local ranchCosts={"0","250","30000","1500000","14000000","75000000","550000000"}
local trailCosts={"100","6500","700000","13000000","120000000","1200000000"}
C.Economy={}
function C.nextRecommendation(previous)
    return N.scale(previous,C.Expansion.gain,10000)
end
function C.economyLevel(level,previous)
    local row=ranks[level]
    if row then
        return {income=N.read(row[1]),damage=N.read(row[2]),hp=N.read(row[3]),
            gain=N.read(row[4]),price=N.read(row[5]),mill=N.read(row[6])}
    end
    local nextLevel={}
    for _,key in {"income","damage","hp","gain","price","mill"} do
        local factor=key=="hp" and C.Expansion.damage or C.Expansion[key] or C.Expansion.income
        nextLevel[key]=N.scale(previous[key],factor,10000)
    end
    return nextLevel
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
    -- The starter guardian retains its main-branch chase speed at zero Speed.
    if zone==1 then return C.StartSpeed/C.Chase.margin end
    return C.walk(target,0)/C.Chase.margin
end
function C.target(speed)
    for _,zone in C.Zones do
        local v=zone.recommended
        if N.less(speed,v) then return v end
    end
    return "1"..string.rep("0",#speed)
end
C.Trails={{"Breeze","TrailBlue",2,2,"45dfff"},{"Orchid","TrailPurple",15,3,"cc73ff"},{"Comet","TrailYellow",40,4,"ffe452"},
    {"Magma","TrailLava",125,5,"ff6839"},{"Aurora","TrailAurora",300,5,"40ffc5"},{"Prism","TrailRainbow",1500,6,"ff5bb5"}}
function C.training(level,trail)
    return N.scale(C.Economy[level].gain,trail>0 and C.Trails[trail][3] or 1)
end
C.Animals={}
for id,entry in require(Content.Creatures) do
    local animal=table.clone(entry)
    animal[3]=C.Economy[entry[3]].income
    C.Animals[id]=animal
end
function C.rate(a)
    local percent=C.Mutations[a[2]][2]*C.Sizes[a[3] or 2][3]
    return N.scale(C.Animals[a[1]][3],percent,10000)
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
    local tuning=economy[z.id]
    for _,id in z.animals do
        assert(not registered[id],"Species "..id.." already belongs to "..tostring(registered[id]))
        registered[id]=z.id
        local a=assert(C.Animals[id],"Missing animal in "..z.id)
        if tuning then a[3]=N.read(tuning.rates[id]) end
        a[4]=rarityOverrides[id] or a[4]
    end
    for _,f in z.fossils do
        assert(not C.Rocks[f[1]],"Duplicate fossil "..f[1])
        for _,id in f[6] do assert(table.find(z.animals,id),"Invalid loot in "..z.id) end
        local hp=N.scale(C.Economy[f[4]].hp,z.hpPercent,100)
        -- Optional per-deposit toughness for a rare vein sharing its biome's rank.
        if f[7] then hp=N.scale(hp,f[7],100) end
        local pool=f[6]
        local weights=loot[f[1]]
        if weights then
            local total=0
            for _,id in f[6] do
                assert(weights[id]>0)
                total+=weights[id]
            end
            assert(math.abs(total-100)<1e-8,"Invalid pool "..f[1])
            C.PoolWeights[pool]=weights
        end
        C.Rocks[f[1]]={f[2],f[3],hp,f[5],pool,z.color,zone}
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
    local base=C.Animals[z.animals[1]][4]
    for _,id in z.animals do
        local animal=C.Animals[id]
        local factor=2^math.max(0,animal[4]-base)
        local cash=tuning and N.read(tuning.cash) or C.Economy[z.fossils[1][4]].income
        local speed=tuning and N.read(tuning.speed) or N.scale(z.recommended,1,100)
        table.insert(C.Rewards,{key=z.id.."_find"..id,zone=zone,ids={id},name=animal[2],
            cash=N.scale(cash,factor),speed=N.scale(speed,factor)})
    end
end
local eventIds={}
for _,event in C.Events do
    assert(not eventIds[event.id],"Duplicate event "..event.id)
    eventIds[event.id]=true
    assert(event.interval>0 and event.duration>0,"Invalid schedule for "..event.id)
    -- Luck events (x50 Egg) spawn a regular biome egg with fixed luck, so they need no fossil or drops.
    if event.luck then continue end
    assert(#event.drops>0,"Invalid drops for "..event.id)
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
-- Developer request (video reference): a guardian catch launches the runner high and far back toward
-- the plaza. Horizontal and vertical launch speed scale with the zone's kick; flight lifts the
-- movement checks for its duration.
C.Fling={horizontal=2.3,lift=34,liftPerKick=.3,push=.38,flight=2.4,maxHeight=90,maxSpeed=240}
return C
