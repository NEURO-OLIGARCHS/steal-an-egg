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
function C.sizesFor(id)
    return id and C.Rocks[id].sizes or C.EggSizes
end
function C.eggHP(id,eggSize)
    return N.scale(C.Rocks[id][3],C.sizesFor(id)[eggSize or 2][5],100)
end
function C.eggPool(id,size)
    local rock=C.Rocks[id]
    return size==3 and rock.largePool or rock[5]
end
-- Displayed egg rarity: the best tier a base roll reaches at least 1% of the time,
-- counting every higher tier. Remote jackpots stay out of the label.
C.EggTierFloor=1
local eggTiers={}
function C.eggTier(id,size)
    local pool=C.eggPool(id,size)
    if eggTiers[pool] then return eggTiers[pool] end
    local weights=C.PoolWeights[pool]
    local tiers,total={},0
    for _,animal in pool do
        local w=weights and weights[animal] or 1
        local tier=C.Animals[animal][4]
        tiers[tier]=(tiers[tier] or 0)+w
        total+=w
    end
    local reach=0
    for tier=#C.Tiers,1,-1 do
        reach+=tiers[tier] or 0
        if reach*100/total>=C.EggTierFloor-1e-6 then
            eggTiers[pool]=tier
            return tier
        end
    end
    error("Empty egg pool "..id)
end
-- Drills share a tier in pairs through Mythical, then climb one tier each.
function C.drillTier(level)
    return math.min(#C.Tiers,level<=12 and math.ceil(level/2) or level-6)
end
-- World pets are drawn this much taller (approved 2026-12-19); ranch spacing follows it.
C.PetScale=1.5
local total=0
for _,egg in C.EggSizes do total+=egg[2] end
assert(total==100,"Invalid egg weights")
function C.eggSize(n,id)
    for i,egg in C.sizesFor(id) do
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
C.Tiers={"Common","Uncommon","Rare","Epic","Legendary","Mythical","Divine","Celestial",
    "Secret","Exotic","Singularity","Sakura","Ethereal","Absolute","Prismatic"}
C.Colors={"f4ffe4","82ff55","45dfff","b275ff","ffce35","ff579e","ff363e","7466ff",
    "cf43ff","ff8535","6946ff","ffa2d9","69ffef","ffedac","afffff"}
-- Retain the original physical scale for placement, height and reach.
function C.petGrade(rarity) return math.clamp(rarity,1,7) end
-- One coordinate system for terrain, triggers, spawns and projected routes.
function C.zoneDepth(i)
    return 182+22*(i-1)
end
function C.entry(i)
    return (i-1)*(C.zoneDepth(1)+C.zoneDepth(i-1))/2
end
C.RouteLength=C.entry(#C.Zones+1)
-- Four 106-stud terraces, each with a 64-stud ramp eased at both ends.
function C.floorY(z)
    local depth=math.clamp(-z-C.entry(12),0,C.zoneDepth(12))
    local d=depth%106
    local rise=math.min(d,8)*.5+math.clamp(d-8,0,48)+math.clamp(d-56,0,8)*.5
    return 12*(math.floor(depth/106)+rise/56)
end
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
    if zone==12 then return 12 end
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
-- The finder keeps a hatchling to themselves this long after it lands and unlocks.
C.FinderReserve=1.15
-- Remote budget per player. Mining has its own cooldown, so a held drill never starves other actions.
C.Requests={rate=24,burst=12}
-- The 7-day rewards window has no content yet. Its HUD button stays hidden until it does.
C.GiftEnabled=false
C.Lifetime=35
C.Respawn=15
C.Refill=32
C.Range=15
C.Tick=.16
C.Hatch=4
-- Counter milestones. Only natural spawns use the distribution below.
C.Luck={{1},{2},{4},{8},{16},{25},{50},{100},{250},{500}}
C.LuckBoost=.28
C.LuckNames={[8]="LUCKY!",[25]="SUPER LUCKY!",[50]="MEGA LUCK!",[100]="ULTRA LUCK!",[250]="INCREDIBLE!",[500]="JACKPOT!"}
C.MaxLuck=C.Luck[#C.Luck][1]
C.RarityExponent=.5
C.SizeExponent=1.15
C.MutationExponent=.9
C.MutationCap=.92
-- Steady-state estimate for one biome. Empty sites only refill after a break.
-- Use the same midpoint return trip and collection overhead as BalanceCheck.
C.Encounter={players=6,minutes25=3.5,minutes50=12.5,overhead=6}
function C.spawnRate(zone,hatch)
    zone=math.clamp(zone,1,#C.Zones)
    local z=C.Zones[zone]
    local rank=z.fossils[#z.fossils][4]
    local drill=C.Economy[rank].damage
    local mining=0
    for _,id in z.nodes do
        for size,shell in C.sizesFor(id) do
            local hits=math.ceil(N.ratio(C.eggHP(id,size),drill)-1e-5)
            mining+=math.max(0,hits-1)*C.Tick*shell[2]/100/#z.nodes
        end
    end
    local travel=2*(89+(C.entry(zone)+C.zoneDepth(zone)/2)/C.RouteScale)/C.walk(z.recommended,0)
    local cycle=travel+mining+(hatch or C.Hatch)+C.HatchLock+C.Encounter.overhead
    local supply=math.min(C.siteCount(zone)/C.Respawn,(C.Nodes-1)/C.Refill)
    return 60*math.min(supply,C.Encounter.players/cycle),cycle
end
local luckTables={}
function C.luckWeights(zone)
    zone=math.clamp(zone or 1,1,#C.Zones)
    if luckTables[zone] then return luckTables[zone] end
    -- Preserve the previous x2 and x4 cumulative odds at the start of the route.
    -- Anchor the upper tail to encounter times and reserve exactly 100 ppm at x500.
    local g=1+C.LuckBoost*(zone-1)/(zone+10)
    local perMinute=C.spawnRate(zone)
    local list={{1,ppm=1000000},{2,ppm=math.round(296975*g)},{4,ppm=math.round(106975*g*g)},
        {25,ppm=math.round(1e6/(perMinute*C.Encounter.minutes25))},
        {50,ppm=math.round(1e6/(perMinute*C.Encounter.minutes50))},{C.MaxLuck,ppm=100}}
    -- Monotone cubic interpolation in log(luck) vs -log(tail probability).
    -- Adjacent intervals share a tangent so density stays smooth at the joins.
    for i,row in list do
        local upper=list[i+1]
        row[2]=(row.ppm-(upper and upper.ppm or 0))/1e6
        assert(row[2]>0,"Overlapping luck targets in "..zone)
        if upper then
            row.upper=upper
            row.width=math.log(row.ppm/upper.ppm)
            row.rise=math.log(upper[1]/row[1])
            row.slope=row.rise/row.width
        end
    end
    for i,row in list do
        local before=i>1 and list[i-1].slope or row.slope
        local after=row.slope or before
        row.tangent=2*before*after/(before+after)
    end
    luckTables[zone]=list
    return list
end
-- Highest tier at or below the luck value, so fractional luck (x2.22) climbs to x2, not x4.
function C.luckStep(luck)
    local step=1
    for i,pair in C.Luck do if luck>=pair[1]-1e-6 then step=i end end
    return step
end
function C.luckAtFraction(row,u)
    local upper=row.upper
    if not upper then return C.MaxLuck end
    local t=-math.log(1-u*(1-upper.ppm/row.ppm))/row.width
    local y=row.rise*t*t*(3-2*t)+row.width*t*(1-t)*((1-t)*row.tangent-t*upper.tangent)
    -- Keep fractional rolls below the next threshold, including x499.99.
    return math.clamp(math.floor(row[1]*math.exp(y)*100)/100,row[1],(upper[1]*100-1)/100)
end
local luckSamples={}
function C.luckSamples(zone)
    zone=zone or 1
    if luckSamples[zone] then return luckSamples[zone] end
    local samples={}
    for _,row in C.luckWeights(zone) do
        if not row.upper then
            table.insert(samples,{C.MaxLuck,row[2]})
            continue
        end
        -- Log-spaced quadrature resolves the high tail without a large simulation.
        local count=math.ceil(row.width*16)
        local start=0
        for i=1,count do
            local finish=(1-math.exp(-row.width*i/count))/(1-row.upper.ppm/row.ppm)
            table.insert(samples,{C.luckAtFraction(row,(start+finish)/2),row[2]*(finish-start)})
            start=finish
        end
    end
    luckSamples[zone]=samples
    return samples
end
function C.luckMultiplier(luck)
    return luck%1==0 and string.format("%d",luck) or string.format("%.2f",luck)
end
-- Guardian difficulty ladder by biome (developer screenshot): emoji, English label, colour.
C.Difficulty={{"Easy","😄","5cf27a"},{"Normal","🙂","a8f04c"},{"Medium","😐","ffe14a"},{"Tricky","😬","ffc23a"},
    {"Hard","😤","ff9a3c"},{"Insane","😡","ff5a3c"},{"Extreme","🤬","ff3f6e"},{"Brutal","😈","d65cff"},
    {"Nightmare","👹","a35cff"},{"Deadly","💀","ff2f2f"},{"Impossible","☠️","ff1a8c"}}
function C.difficulty(zone) return C.Difficulty[math.clamp(zone,1,#C.Difficulty)] end
function C.reveal(a,luck)
    luck=luck or 1
    local rarity=C.Animals[a[1]][4]
    local step=math.log(luck)/math.log(2)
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
-- Discovery awards retain each biome's previous range (2x peak unless specified).
-- Base dollars/s are keyed by permanent ID.
local economy={
    jungle={cash=100,speed=10,peak=16,rates={[15]=3,[42]=5,[43]=15,[44]=47,[45]=2,[16]=150,[82]=3,[83]=5}},
    valley={cash=1500,speed=50,peak=32,rates={[17]=70,[46]=100,[47]=150,[48]=180,[49]=320,[18]=2500,[84]=150,[85]=895}},
    plush={cash=35000,speed=500,rates={[19]=1650,[50]=2100,[51]=2800,[52]=3600,[53]=8500,[20]=18500,[86]=1650,[87]=3600}},
    cursed={cash=250000,speed=70000,rates={[21]=14000,[38]=17000,[39]=21000,[40]=32500,[41]=38000,[22]=55000,[88]=14000,[89]=28000}},
    factory={cash=1200000,speed=3600000,rates={[23]=75000,[54]=85000,[55]=110000,[56]=160000,[57]=180000,[24]=260000,[90]=65000,[91]=140000}},
    celestial={cash=6000000,speed=90000000,rates={[25]=320000,[58]=400000,[59]=700000,[60]=520000,[61]=950000,[26]=1300000,[92]=320000,[93]=700000}},
    savanna={cash=30000000,speed=1600000000,rates={[28]=1600000,[62]=2000000,[63]=3500000,[64]=2600000,[65]=4800000,[29]=6500000,[94]=1600000,[95]=3500000}},
    frost={cash=150000000,speed=20000000000,rates={[30]=8000000,[66]=10000000,[67]=17500000,[68]=13000000,[69]=24000000,[31]=32500000,[96]=8000000,[97]=17500000}},
    marble={cash=750000000,speed=550000000000,rates={[32]=40000000,[70]=50000000,[71]=65000000,[72]=88000000,[73]=120000000,[33]=160000000,[98]=40000000,[99]=88000000}},
    neon={cash=3000000000,speed=20000000000000,rates={[34]=200000000,[74]=250000000,[75]=440000000,[76]=325000000,[77]=600000000,[35]=800000000,[100]=200000000,[101]=440000000}},
    vault={cash=15000000000,speed=100000000000000,peak=4,rates={[36]=1000000000,[78]=1250000000,[79]=6000000000,[80]=2200000000,[81]=3000000000,[37]=4000000000,[102]=1000000000,[103]=2200000000}},
}
-- Percent at 1x, keyed by fossil ID then species ID. Luck tilts these weights once.
local loot={
    [25]={[36]=63.775,[37]=1.25,[78]=17.225,[79]=.125,[102]=8.125,[80]=4.875,[81]=3,[103]=1.625},
    [1]={[15]=31,[82]=68,[42]=.4,[45]=.3,[83]=.2,[43]=.099,[16]=.0002,[44]=.0008},
    [2]={[15]=11,[16]=.07,[42]=52,[45]=10,[82]=1,[83]=6,[43]=19.65,[44]=.28},
    [3]={[16]=0.15,[15]=5,[43]=35,[44]=0.6,[42]=59.25},
    [4]={[17]=39.7,[46]=22,[84]=6,[47]=23,[48]=5,[49]=4.264,[85]=.032,[18]=.004},
    [5]={[17]=37,[18]=0.005,[47]=37,[48]=22.995,[49]=3},
    [6]={[17]=44.7,[46]=17,[47]=28,[48]=6,[49]=4.264,[85]=.032,[18]=.004},
    [7]={[19]=41.25,[50]=30,[51]=15,[86]=13.75},
    [8]={[20]=1,[19]=46.25,[52]=24,[53]=7,[51]=13.75,[87]=8},
    [9]={[21]=29,[22]=0.4,[38]=26,[39]=22,[40]=4,[41]=1.6,[88]=9,[89]=8},
    [10]={[23]=28,[24]=0.25,[54]=16,[55]=12,[56]=3,[57]=0.75,[90]=34,[91]=6},
    [26]={[23]=28,[24]=0.25,[54]=16,[55]=12,[56]=3,[57]=0.75,[90]=34,[91]=6},
    [11]={[25]=37.5,[58]=32,[60]=18,[92]=12.5},
    [12]={[26]=0.6,[25]=82,[59]=10.8,[61]=3,[93]=3.6},
    [14]={[28]=37.5,[29]=0.01,[62]=32,[64]=17.99,[94]=12.5},
    [15]={[29]=0.6,[28]=82,[63]=10.8,[65]=3,[95]=3.6},
    [16]={[30]=37.5,[31]=0.01,[66]=32,[68]=17.99,[96]=12.5},
    [17]={[31]=0.6,[30]=82,[67]=10.8,[69]=3,[97]=3.6},
    [18]={[32]=37.5,[33]=0.01,[70]=32,[71]=17.99,[98]=12.5},
    [19]={[33]=0.6,[32]=82,[72]=10.8,[73]=3,[99]=3.6},
    [20]={[34]=37.5,[35]=0.05,[74]=32,[76]=17.95,[100]=12.5},
    [21]={[35]=1,[34]=76,[75]=7.5,[77]=3,[101]=2.5,[76]=10},
    [22]={[36]=48.75,[37]=0.5,[78]=34.45,[79]=0.05,[102]=16.25},
    [23]={[37]=2,[36]=78.8,[80]=9.75,[81]=6,[103]=3.25,[79]=0.2},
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
        if z.collection then
            assert(registered[id]==z.collection,"Unknown shared collection")
            continue
        end
        assert(not registered[id],"Species "..id.." already belongs to "..tostring(registered[id]))
        registered[id]=z.id
        local a=assert(C.Animals[id],"Missing animal in "..z.id)
        if tuning then a[3]=N.read(tuning.rates[id]) end
        assert(C.Tiers[a[4]] and C.Colors[a[4]],"Invalid rarity in "..z.id)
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
        local rock={f[2],f[3],hp,f[5],pool,f.tint or z.color,zone}
        C.Rocks[f[1]]=rock
        if not f.archived then
            table.insert(z.nodes,f[1])
            rock.sizes=z.eggSizes
            if z.normalHP then rock[3]=N.read(z.normalHP) end
        end
        if f.large then
            local large,total={},0
            assert(#f.large==#pool)
            for i,id in pool do
                assert(f.large[i]>0)
                large[id]=f.large[i]
                total+=f.large[i]
            end
            assert(math.abs(total-100)<1e-8,"Invalid Large pool "..f[1])
            rock.largePool=table.clone(pool)
            C.PoolWeights[rock.largePool]=large
        end
    end
    if z.collection then continue end
    -- Spread the original reward range over the local tiers, including new intermediate rarities.
    local base,top=#C.Tiers,1
    for _,id in z.animals do
        local tier=C.Animals[id][4]
        base,top=math.min(base,tier),math.max(top,tier)
    end
    local peak=tuning and tuning.peak or 2
    local cash=tuning and N.read(tuning.cash) or C.Economy[z.fossils[1][4]].income
    local speed=tuning and N.read(tuning.speed) or N.scale(z.recommended,1,100)
    for _,id in z.animals do
        local animal=C.Animals[id]
        local percent=math.round(100*peak^((animal[4]-base)/math.max(1,top-base)))
        table.insert(C.Rewards,{key=z.id.."_find"..id,zone=zone,ids={id},name=animal[2],
            cash=N.scale(cash,percent,100),speed=N.scale(speed,percent,100)})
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
    -- Cogpup was Epic. Keep it protected from bulk sale for returning players.
    return a[1]~=90 and not a[4] and a[2]==1 and C.sizeRank(a[3])<=1 and C.Animals[a[1]][4]<4 and (not a[5] or a[5]=="")
end
C.Bounce={kick=36,distance=9,cooldown=8,protection=5}
-- Developer request (video reference): a guardian catch launches the runner high and far back toward
-- the plaza. Horizontal and vertical launch speed scale with the zone's kick; flight lifts the
-- movement checks for its duration.
C.Fling={horizontal=2.3,lift=34,liftPerKick=.3,push=.38,flight=2.4,maxHeight=90,maxSpeed=240}
return C
