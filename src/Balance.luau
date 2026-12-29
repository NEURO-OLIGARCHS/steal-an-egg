local N=require(script.Parent.Amount)
local C={}
local Content=script.Parent.Content
C.Zones={}
C.Biomes={}
C.Events=require(Content.Calendar)
-- Creature size IDs are persistent: name, model scale, income percent, display rank.
-- Small (1) is legacy and no longer rolled. Rank orders sizes from Normal to Giant.
C.Sizes={{"Small",.8,90,0},{"Normal",1,100,1},{"Big",1.6,153,2},{"Giant",2.8,414,5},{"Large",2,197,3},{"Huge",2.4,270,4},
    {"Titanic",3.2,414,6},{"Extra Giant",3.7,414,7}}
-- Ranch footprint grows slower than the model so huge pets can tower over the fence.
-- Secret animals are twice as tall. Their larger sizes grow slower, so an Extra Giant Secret
-- ends up only slightly above any other Extra Giant.
C.SecretScale=2
function C.scale(id,species)
    local k=C.Sizes[id or 2][2]
    local animal=species and C.Animals[species]
    if animal and animal[4]==C.SecretTier then return C.SecretScale*(1+(k-1)*.35) end
    return k
end
function C.footprint(id,species) return math.min(5,1+(C.scale(id,species)-1)*.42) end
-- Extra pickup reach for big pets: their bodies keep players away from the centre.
function C.reach(id,species) return (C.footprint(id,species)-1)*2.8+(C.scale(id,species)-1)*.35 end
-- Carried pets stay readable above the player.
function C.carryScale(id,species) return math.min(C.scale(id,species),2.2) end
-- Size ID, base weight, luck exponent. Luck tilts the roll toward larger sizes.
C.SizeRoll={{2,84,0},{3,12,.38},{5,3,.65},{6,.8,.9},{4,.2,1.15},{7,.07,1.28},{8,.025,1.42}}
C.BigSizeScale={.25,1}
-- Egg name, spawn percent, physical scale, size-roll luck factor.
-- Name, weight, visual scale, luck multiplier, HP percent. Small eggs no longer spawn. Their
-- row keeps the saved size IDs. Normal eggs took over their share and stay a little quicker.
C.EggSizes={
    {"Small",0,.7,.5,60},
    {"Normal",85,1,.9,90},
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
-- Tiers 16 to 18 are bonus classes. Their income follows the biome, never this ladder.
C.Tiers={"Common","Uncommon","Rare","Epic","Legendary","Mythical","Divine","Celestial",
    "Astral","Exotic","Singularity","Sakura","Ethereal","Absolute","Prismatic","Event","Guardian","Secret"}
C.Colors={"f4ffe4","82ff55","45dfff","b275ff","ffce35","ff579e","ff363e","7466ff",
    "cf43ff","ff8535","6946ff","ffa2d9","69ffef","ffedac","afffff","ff5b6e","3fe08a","ff2bd0"}
C.EventTier,C.GuardianTier,C.SecretTier=16,17,18
C.Rift=require(Content.Rift)
C.Tiers[C.Rift.tier]="RIFT EXCLUSIVE"
C.Colors[C.Rift.tier]="ce86ff"
function C.highest(speed)
    for i=#C.Zones,2,-1 do
        if not N.less(speed,C.Zones[i].recommended) then return i end
    end
    return 1
end
-- Retain the original physical scale for placement, height and reach.
function C.petGrade(rarity) return math.clamp(rarity,1,7) end
-- One coordinate system for terrain, triggers, spawns and projected routes.
local depths={182,204,244,290,338,388,438,490,542,594,646,704}
local entries={0}
for i,d in depths do entries[i+1]=entries[i]+d end
-- BalanceCheck also projects hypothetical biomes past the live route.
local growth=depths[#depths]-depths[#depths-1]
function C.zoneDepth(i)
    return depths[i] or depths[#depths]+growth*(i-#depths)
end
function C.entry(i)
    if entries[i] then return entries[i] end
    local extra=i-#entries
    return entries[#entries]+extra*(C.zoneDepth(#entries)+C.zoneDepth(i-1))/2
end
C.RouteLength=C.entry(#C.Zones+1)
C.Terrace=depths[12]/4
-- Keep the eased 64-stud ramps and extend the flat landings.
function C.floorY(z)
    local depth=math.clamp(-z-C.entry(12),0,C.zoneDepth(12))
    local d=depth%C.Terrace
    local rise=math.min(d,8)*.5+math.clamp(d-8,0,48)+math.clamp(d-56,0,8)*.5
    return 12*(math.floor(depth/C.Terrace)+rise/56)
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
    return math.max(C.Nodes,math.round(C.zoneDepth(zone)/23))
end
C.FossilSpacing=24
C.FirstDepth=50*C.RouteScale
C.SignRange=16
C.StartSpeed=18
-- Course units before the longitudinal scale. The live cap matches F4 at 200.
C.SpeedCap=200*1.97
C.MaxSpeedTarget="200000000000000000"
C.MaxEggHP="780000000000000"
-- One background track for the whole map ("Marimba Sunshine", Creator Store, DistrokidOfficial).
-- Alternatives verified to load: 97559387448648 Azure Island, 112135643561867 Calmed Down Mind Adventuring.
C.Music={asset=86098854099019,volume=.12}
C.ChaseMusic={asset=9041995870,volume=.19,playback=1.09,duck=.23,fade=.32}
C.TrainSeconds=1
-- Pickup protection: a carried pet cannot be knocked loose for this long.
C.Grace=3
-- Pursuit tuning. Rubber band: beyond near studs the guardian gains pull*v per
-- stud up to cap*v, so a slower player cannot farm a head start; a faster one
-- still escapes. A caught pet goes back beside the guard post, locked for
-- catchLock, and the guardian returns home at returnBoost after a short stun.
-- While the pickup protection lasts the guardian shadows at reach+shadow studs.
-- A fresh hatchling hops, hovers and lands; it cannot be picked up meanwhile.
C.HatchLock=1.75
C.Chase={margin=1.05,near=14,sampleWindow=.135,pull=.012,cap=.3,lead=.25,shadow=3,catchLock=3,stun=.6,returnBoost=2.2,
    base=.96,drive=.22,curve=.7,starter=.94,guard=11,ring=17}
-- Pursuit of a slower runner. lack is 0 at the recommended speed and 1 at the previous biome's.
-- A runner just short of the target can still slip away from a good start. A slow one is run down.
function C.chaseTop(zone,walk)
    local need=C.walk(C.Zones[zone].recommended,0)
    local before=zone>1 and C.walk(C.Zones[zone-1].recommended,0) or C.StartSpeed
    local lack=math.clamp((need-walk)/math.max(1,need-before),0,1)
    if lack==0 then return 0 end
    return walk*(C.Chase.base+C.Chase.drive*lack^C.Chase.curve)*(zone==1 and C.Chase.starter or 1)
end
-- Picking a dropped animal up again never renews the full protection.
C.Regrace=1
C.DropDelay=3
-- First-session guide. New profiles start at step 1 beside the first biome, without a treadmill.
-- Steps advance on the server from real actions (see Ranch tutorial()).
-- Until the first rescue the guardian is slower and pickup protection covers a direct run home.
C.Tutorial={firstChase=.8,grace=5,steps={
    {"Crack","Drill it!"},
    {"Pick","Grab it!"},
    {"Run","RUN!"},
    {"Place","Place it!"},
    {"Earn","Collect cash"},
    {"Mill","Buy treadmill"},
    {"Train","Run!"},
    {"Drill","Upgrade drill"},
    {"Trail","Visit Trail Shop"},
}}
-- Price of the first treadmill. Profiles from before keep the one they have.
C.MillUnlock="25"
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
C.Encounter={players=6,minutes25=3.5,minutes50=62.5,overhead=6}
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
    local travel=C.roundTrip(z.recommended,C.entry(zone)+C.zoneDepth(zone)/2)
    local cycle=travel+mining+(hatch or C.Hatch)+C.HatchLock+C.Encounter.overhead
    local supply=math.min(C.siteCount(zone)/C.Respawn,(C.Nodes-1)/C.Refill)
    return 60*math.min(supply,C.Encounter.players/cycle),cycle
end
local luckTables={}
function C.luckWeights(zone)
    zone=math.clamp(zone or 1,1,#C.Zones)
    if luckTables[zone] then return luckTables[zone] end
    -- Preserve the previous x2 and x4 cumulative odds at the start of the route.
    -- Natural high-luck eggs are separate from the scheduled pair.
    local g=1+C.LuckBoost*(zone-1)/(zone+10)
    local perMinute=C.spawnRate(zone)
    local list={{1,ppm=1000000},{2,ppm=math.round(296975*g)},{4,ppm=math.round(106975*g*g)},
        {25,ppm=math.round(1e6/(perMinute*C.Encounter.minutes25))},
        {50,ppm=math.round(1e6/(perMinute*C.Encounter.minutes50))},{C.MaxLuck,ppm=20}}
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
    {"Infernal",210,"ff6a1f",110,.51,4},{"Shadow",300,"8a4dff",35,.85,6},{"Celestial",400,"fff0a0",5,1.19,8},
    -- Event only. A zero weight keeps them out of ordinary rolls.
    {"Void",450,"8a2bff",0,0,9},{"Christmas",380,"ff4d5e",0,0,8}}
C.Mutations[C.Rift.mutation]={"Rift",250,"b863ff",0,0,9}
C.RiftPool,C.RiftTickets=C.Rift.catalog(C.Mutations)
C.Sounds={impact=9119319842,tap=9120917813,air=9113070119,wood=85627339784091,pluck=98343299757051,
    alert=9120040597,breakRock=102760501381978,whoosh=132163823091536,crack=9113959343,
    pop=9120917813,coin=85627339784091,
    -- Hatch casino layer (Pro Sound Effects / APM, Roblox licensed library).
    slotTick=9119220620,slotRun=9119222953,slotJackpot=9119220836,win=1846251193,riser=1837834264,
    crack2=9113959332,coinRain=9119218533,swoosh=9119467870,
    -- Events (Pro Sound Effects / APM).
    boom=9120017068,rumble=9113221411,bells=9114826043,voidDrop=9048837163}
-- Base mutation chance before luck.
C.BaseOdds=4

-- Reference income, damage, HP, belt gain per tick, NEXT drill price, mill price.
local ranks={
    {3,5,25,2,75,0},
    {5,12,72,5,250,2500},
    {15,30,180,18,850,450000},
    {70,90,375,110,6500,14000000},
    {150,275,1000,600,45000,580000000},
    {240,900,2500,2300,185000,17000000000},
    {2000,3600,24000,10000,1400000,460000000000},
    {4000,16000,108000,24000,5500000,3000000000000},
    {44000,190000,1400000,50000,240000000,10000000000000},
    {1000000,2000000,16000000,105000,8000000000,65000000000000},
    {20000000,21000000,180000000,210000,260000000000,220000000000000},
    {400000000,230000000,2000000000,400000,7500000000000,"1300000000000000"},
    {7000000000,2400000000,22000000000,750000,180000000000000,"4500000000000000"},
    {110000000000,25000000000,240000000000,1400000,"4000000000000000","28000000000000000"},
    {1800000000000,270000000000,2700000000000,2500000,"90000000000000000","100000000000000000"},
    {26000000000000,2800000000000,30000000000000,4000000,"1800000000000000000","450000000000000000"},
    {350000000000000,26000000000000,390000000000000,7500000,"38000000000000000000","1600000000000000000"},
}
-- Discovery awards and normal resident income by permanent species ID.
local economy={
    jungle={cash=100,speed=10,peak=16,rates={[15]=3,[42]=5,[43]=15,[44]=47,[45]=2,[16]=150,[82]=3,[83]=5}},
    valley={cash=1500,speed=50,peak=32,rates={[17]=70,[46]=100,[47]=150,[48]=180,[49]=320,[18]=2500,[84]=150,[85]=895}},
    plush={cash=35000,speed=1500,rates={[19]=2000,[86]=2000,[50]=2600,[51]=3400,[52]=4500,[87]=4500,[53]=9000,[20]=20000}},
    cursed={cash=700000,speed=70000,rates={[21]=44000,[88]=44000,[38]=55000,[39]=71280,[89]=96800,[40]=96800,[41]=132000,[22]=198000}},
    factory={cash=16000000,speed=2500000,rates={[90]=1000000,[23]=1000000,[54]=1250000,[55]=1620000,[91]=2200000,[56]=2200000,[57]=3000000,[24]=4500000}},
    celestial={cash=320000000,speed=75000000,rates={[25]=20000000,[92]=20000000,[58]=25000000,[60]=32400000,[59]=44000000,[93]=44000000,[61]=60000000,[26]=90000000}},
    savanna={cash=6400000000,speed=2250000000,rates={[28]=400000000,[94]=400000000,[62]=500000000,[64]=648000000,[63]=880000000,[95]=880000000,[65]=1200000000,[29]=1800000000}},
    frost={cash=112000000000,speed=60000000000,rates={[30]=7000000000,[96]=7000000000,[66]=8750000000,[68]=11340000000,[67]=15400000000,[97]=15400000000,[69]=21000000000,[31]=31500000000}},
    marble={cash=1760000000000,speed=1500000000000,rates={[32]=110000000000,[98]=110000000000,[70]=137500000000,[71]=178200000000,[72]=242000000000,[99]=242000000000,[73]=330000000000,[33]=495000000000}},
    neon={cash=28000000000000,speed=30000000000000,rates={[34]=1800000000000,[100]=1800000000000,[74]=2250000000000,[76]=2916000000000,[75]=3960000000000,[101]=3960000000000,[77]=5400000000000,[35]=8100000000000}},
    volcano={cash="5250000000000000",speed="2000000000000000",peak=4,rates={[140]=350000000000000,[141]=400000000000000,[142]=500000000000000,[143]=820000000000000,[144]=960000000000000,[145]="1400000000000000",[146]="2000000000000000",[147]="3000000000000000"}},
    vault={cash=390000000000000,speed=500000000000000,peak=4,rates={[36]=26000000000000,[102]=28000000000000,[78]=33000000000000,[80]=48000000000000,[103]=58000000000000,[81]=80000000000000,[37]=110000000000000,[79]=165000000000000}},
}
-- Percent at 1x, keyed by fossil ID then species ID. Luck tilts these weights once.
local loot={
    [25]={[140]=30,[141]=30,[142]=29.1,[143]=4,[144]=4,[145]=1.5,[146]=1.25,[147]=.15},
    [1]={[15]=30,[82]=30,[45]=22,[42]=10,[83]=7.9,[43]=.099,[16]=.0002,[44]=.0008},
    [2]={[42]=29,[83]=29,[15]=9,[82]=7,[45]=6,[43]=19.65,[16]=.07,[44]=.28},
    [3]={[16]=0.15,[15]=5,[43]=35,[44]=0.6,[42]=59.25},
    [4]={[17]=29,[46]=27,[84]=16,[47]=18.7,[48]=5,[49]=4.264,[85]=.032,[18]=.004},
    [5]={[17]=37,[18]=0.005,[47]=37,[48]=22.995,[49]=3},
    [6]={[17]=31,[46]=30,[47]=28.7,[48]=6,[49]=4.264,[85]=.032,[18]=.004},
    [7]={[19]=28,[86]=27,[50]=28,[51]=17},
    [8]={[19]=18,[86]=18,[50]=12,[51]=14,[52]=20,[87]=10,[53]=7,[20]=1},
    [9]={[21]=19,[88]=19,[38]=24,[39]=22,[89]=10,[40]=4,[41]=1.6,[22]=.4},
    [10]={[90]=26,[23]=26,[54]=24,[55]=14,[91]=6,[56]=3,[57]=.75,[24]=.25},
    [26]={[90]=26,[23]=26,[54]=24,[55]=14,[91]=6,[56]=3,[57]=.75,[24]=.25},
    [11]={[25]=26,[92]=26,[58]=30,[60]=18},
    [12]={[25]=27,[92]=27,[58]=20,[60]=11.5,[59]=7,[93]=3.9,[61]=3,[26]=.6},
    [14]={[28]=26,[94]=26,[62]=30,[64]=17.99,[29]=.01},
    [15]={[28]=27,[94]=27,[62]=20,[64]=11.5,[63]=7,[95]=3.9,[65]=3,[29]=.6},
    [16]={[30]=26,[96]=26,[66]=30,[68]=17.99,[31]=.01},
    [17]={[30]=27,[96]=27,[66]=20,[68]=11.5,[67]=7,[97]=3.9,[69]=3,[31]=.6},
    [18]={[32]=26,[98]=26,[70]=30,[71]=17.99,[33]=.01},
    [19]={[32]=27,[98]=27,[70]=20,[71]=11.5,[72]=7,[99]=3.9,[73]=3,[33]=.6},
    [20]={[34]=26,[100]=26,[74]=30,[76]=17.95,[35]=.05},
    [21]={[34]=28,[100]=28,[74]=17,[76]=14,[75]=6,[101]=3,[77]=3,[35]=1},
    [22]={[36]=33,[102]=33,[78]=33.45,[37]=.5,[79]=.05},
    [23]={[36]=31,[102]=31,[78]=20,[80]=5.5,[103]=4.3,[81]=6,[37]=2,[79]=.2},
}
C.PoolWeights={}
C.Expansion={income=26000,damage=28000,gain=16000}
C.RanchSlots={3,4,5,6,8,10,12}
local ranchCosts={"0","250","85000","45000000","32000000000","28000000000000","18000000000000000"}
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
    if kind=="Mill" then return level==1 and C.MillUnlock or C.Economy[level].mill end
    if kind=="Ranch" then return ranchCosts[level] end
    if kind=="Trail" then return C.Trails[level][6] end
    error("Unknown upgrade "..kind)
end
-- Smooth log progression in course units, interpolated to the F4 ceiling.
local maxDecades=N.log(C.MaxSpeedTarget)-math.log10(2)
function C.walk(speed,runes)
    local early=4*(1-6/tonumber(N.add(speed,"6")))
    local t=math.min(1,(N.log(N.add(speed,"2"))-math.log10(2))/maxDecades)
    return math.min(C.SpeedCap,C.StartSpeed+early+(C.SpeedCap-C.StartSpeed-4)*t*(.36+.64*t)+3*runes)
end
function C.plaza(walk)
    local delta=walk-C.StartSpeed
    return C.StartSpeed+delta/(1+delta/92)
end
function C.roundTrip(speed,distance)
    local walk=C.walk(speed,0)
    return 2*(89/C.plaza(walk)+distance/(C.RouteScale*walk))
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
    if N.less(speed,C.MaxSpeedTarget) then return C.MaxSpeedTarget end
    return "1"..string.rep("0",#speed)
end
-- Shop order. Persistent ID 6 keeps its original x1,500 multiplier.
-- Name, saved ID, training multiplier, card tier, body, price, tail.
C.Trails={
    {"White Trail",1,2,1,"e4eeff","100","92a4d5"},
    {"Green Trail",2,15,2,"27fc69","32000","009842"},
    {"Blue Trail",3,40,3,"19baff","1800000","284bff"},
    {"Purple Trail",4,125,4,"ce52ff","72000000","6100da"},
    {"Gold Trail",5,300,5,"ffd321","1200000000","ff8200"},
    {"Red Trail",7,600,5,"ff303d","4000000000","b20024"},
    {"Rainbow Trail",6,1500,6,"ff536d","32000000000","755aff"},
    {"Laser Trail",8,3000,7,"ff1635","115000000000","410017"},
    {"Secret Trail",9,6000,7,"988cca","880000000000","14122d"},
    {"Cosmic Trail",10,15000,7,"7270ff","3000000000000","ef37ff"},
    {"Wind Trail",11,30000,18,"55caff","18000000000000","0662be"},
    {"Omega Trail",12,60000,11,"ff590e","70000000000000","481330"},
    {"Venom Trail",13,120000,10,"ce36ff","480000000000000","310348"},
    {"Toxic Trail",14,250000,10,"b6ff1a","1800000000000000","276504"},
    {"Ice Trail",15,500000,11,"58dfff","9000000000000000","4188ff"},
    {"Flower Trail",16,1000000,11,"ff72bc","38000000000000000","e22a73"},
    {"Ice Glass Trail",17,2000000,13,"83ecff","220000000000000000","ab81ff"},
    {"Aurora Trail",18,4000000,13,"35ffbc","920000000000000000","972eff"},
    {"Amber Trail",19,8000000,14,"ffa113","4000000000000000000","c13c08"},
    {"Meteor Trail",20,16000000,14,"ff5714","18000000000000000000","630c29"},
}
C.TrailRank={[0]=0}
for rank,item in C.Trails do C.TrailRank[item[2]]=rank end
function C.training(level,trail)
    if level<1 then return "0" end
    return N.scale(C.Economy[level].gain,trail>0 and C.Trails[trail][3] or 1)
end
C.Animals={}
for id,entry in require(Content.Creatures) do
    local animal=table.clone(entry)
    animal[3]=C.Economy[entry[3]].income
    C.Animals[id]=animal
end
-- Bonus species earn a share of the best ordinary animal of the biome where they hatched, in percent.
-- That biome is saved in slot 9, so an event animal always fits the progress it was found at.
C.Bonus={[104]=45,[105]=55,[106]=65,[107]=80,[108]=95,[109]=115,[110]=140,[111]=190,
    [112]=110,[113]=140,[114]=180,[115]=240}
for zone=1,12 do
    C.Bonus[115+zone]=120
    C.Bonus[127+zone]=300
end
C.Bonus[139]=450
for id,pet in C.Rift.pets do C.Bonus[id]=pet.share end
C.Peak={}
-- Event animals start from the middle ground between a biome's average and its best animal, so
-- they are a clear gain in every biome without skipping the first upgrades.
C.Anchor={}
-- Slot 9 is missing on older animals and on bare display rows. Those use the species' own biome.
function C.base(a)
    local share=C.Bonus[a[1]]
    if not share then return C.Animals[a[1]][3] end
    local zone=a[1]>=116 and a[1]<=127 and a[1]-115 or a[1]>=128 and a[1]<=139 and a[1]-127 or a[9] or 1
    -- Slot 9 is immutable. Slot 10 is recalculated only for the active dragon.
    if a[1]==C.Rift.dragon and a[10] then zone=math.max(zone,a[10]) end
    local from=C.Animals[a[1]][4]==C.EventTier and C.Anchor or C.Peak
    return N.scale(from[math.clamp(zone,1,#C.Zones)],share,100)
end
function C.rate(a)
    local percent=C.Mutations[a[2]][2]*C.Sizes[a[3] or 2][3]
    -- Round once per animal, after both modifiers, without converting large balances to floats.
    local weighted=N.scale(C.base(a),percent)
    return N.scale(N.add(weighted,"5000"),1,10000)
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
    local peak=C.Animals[z.animals[1]][3]
    for _,id in z.animals do if N.less(peak,C.Animals[id][3]) then peak=C.Animals[id][3] end end
    C.Peak[zone]=peak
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
for zone,z in C.Zones do
    local sum,weight=0,0
    for _,id in z.nodes do
        local pool=C.Rocks[id][5]
        for _,species in pool do
            local w=C.PoolWeights[pool] and C.PoolWeights[pool][species] or 1
            sum+=w*N.ratio(C.Animals[species][3],C.Peak[zone])
            weight+=w
        end
    end
    C.Anchor[zone]=N.scale(C.Peak[zone],math.round(1000*math.sqrt(sum/weight)),1000)
end
-- Animals of the bonus classes keep a representative income for cards without a biome.
for id in C.Bonus do C.Animals[id][3]=C.base({id,1,2}) end
-- Special stones. share: chance that a stone yields its exclusive species. mutation: chance of its own
-- mutation. live: stones of a biome converted at once, total: conversions per biome and event.
C.Special={
    golden={live=2,total=6,refill=9,mutated=.6,tilt=2.4},
    titan={live=3,total=8,refill=8,giant=.42},
    meteor={live=4,total=12,refill=11},
    void={live=4,total=16,refill=7,share=.3,mutation=.34,mutated=2,species={{112,54},{113,28},{114,13},{115,5}}},
    gift={live=4,total=14,refill=6,share=.65,mutation=.3,mutated=2,
        species={{104,25},{105,20},{106,16},{107,13},{108,10},{109,8},{110,5},{111,3}}},
    -- Natural spawn chance per refill, toughness in percent and the chance of the Secret animal.
    anomaly={spawn=.004,hp=250,share=.35,rarest=.15},
}
C.EventStone={golden="golden",titan="titan",meteor="meteor",void="void",christmas="gift"}
-- The giants a Titan stone favours: size ID and weight.
C.TitanSizes={{4,68},{7,14},{8,18}}
C.StormOdds=7
C.HuntChance=.05
C.GoldenIncome=2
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
-- Append only. Bonus pages are independent of normal biome completion.
local discoveryIds,topReward={},{}
for i,reward in C.Rewards do
    local zone=reward.zone
    if zone>0 and #reward.ids==1 then
        discoveryIds[reward.ids[1]]=i
        if not topReward[zone] or N.less(topReward[zone].cash,reward.cash) then topReward[zone]=reward end
    end
end
local function payout(reward,zone,factor)
    local base=topReward[zone] or topReward[1]
    reward.cash=N.scale(base.cash,factor)
    reward.speed=N.scale(base.speed,factor)
    return reward
end
local function bonus(id,page,zone,factor)
    local row={key="bonus_find_"..id,zone=page,ids={id},name=C.Animals[id][2],factor=factor}
    table.insert(C.Rewards,payout(row,zone,factor))
    discoveryIds[id]=#C.Rewards
end
for id=104,115 do bonus(id,"event",1,2) end
for zone=1,12 do bonus(115+zone,"guardian",zone,3) end
for zone=1,12 do bonus(127+zone,"secret",zone,zone==12 and 8 or 5) end

for id=C.Rift.first,C.Rift.dragon do
    local row={key="rift_find_"..id,zone="rift",ids={id},name=C.Animals[id][2],cash=C.Animals[id][3]}
    table.insert(C.Rewards,row)
    discoveryIds[id]=#C.Rewards
end

-- Never mutate the shared catalog with a player's first event biome.
function C.rewardFor(index,origins)
    local row=C.Rewards[index]
    if row and row.zone=="rift" and origins then
        local id=row.ids[1]
        local personal=table.clone(row)
        personal.cash=C.base({id,[9]=origins[tostring(id)]})
        return personal
    end
    if row and row.zone=="event" and origins then
        return payout(table.clone(row),origins[tostring(row.ids[1])],row.factor)
    end
    return row
end
function C.discovery(id,origins)
    local index=discoveryIds[id]
    if index then return C.rewardFor(index,origins),index end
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

-- Developer request (video reference): a guardian catch launches the runner high and far back toward
-- the plaza. Horizontal and vertical launch speed scale with the zone's kick; flight lifts the
-- movement checks for its duration.
C.Fling={horizontal=2.3,lift=34,liftPerKick=.3,push=.38,flight=2.4,maxHeight=90,maxSpeed=240}
return C
