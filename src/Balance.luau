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
C.SizeRoll={{2,84,0},{3,12,.2},{5,3,.4},{6,.8,.6},{4,.2,.85},{7,.07,.95},{8,.025,1.05}}
-- Developer request: big sizes (rank 2+) are rarer in early biomes. Their roll weight is scaled from
-- BigSizeScale[1] in biome 1 to BigSizeScale[2] in the last biome; Normal keeps its weight.
C.BigSizeScale={.25,1}
-- Minimum size rank by luck.
C.SizeFloor={{1000,5},{256,3}}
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
-- Geometric luck tiers with base weights (sum 100000). Every later biome tilts
-- the weights toward higher tiers by LuckBoost per tier step.
C.Luck={{1,25200},{2,26000},{4,20000},{8,13000},{16,7500},{32,4500},{64,2200},{128,1000},{256,400},{512,150},{1000,50}}
C.LuckBoost=.06
C.LuckNames={[8]="LUCKY!",[32]="SUPER LUCKY!",[128]="MEGA LUCK!",[512]="ULTRA LUCK!",[1000]="JACKPOT!"}
C.RarityExponent=1.5
local luckTables={}
function C.luckWeights(zone)
    zone=math.max(1,zone or 1)
    if luckTables[zone] then return luckTables[zone] end
    local g=1+C.LuckBoost*(zone-1)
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
function C.spreadLuck(rng,luck)
    if luck>=C.Luck[#C.Luck][1] then return luck end
    local u=luck<=1 and rng:NextNumber()*.5 or rng:NextNumber()-.5
    return math.max(1,math.floor(luck*2^u*100+.5)/100)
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
C.Mutations={{"",100,"ffffff",0,0,0},{"Golden",200,"ffcc24",500,0,1},{"Crystal",300,"54faff",170,.24,3},
    {"Sakura",400,"ff85b4",65,.48,5},{"Rainbow",600,"ce6cff",15,.72,7},{"Frozen",250,"9fe8ff",300,.12,2},
    {"Infernal",350,"ff6a1f",110,.36,4},{"Shadow",500,"8a4dff",35,.6,6},{"Celestial",800,"fff0a0",5,.84,8}}
-- Minimum mutation rank by luck. Luck at or above MutationSure always mutates.
C.MutationFloor={{1000,7},{512,5},{128,3}}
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
C.BaseOdds=6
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
    local income=N.scale(C.Animals[a[1]][3],C.Mutations[a[2]][2],100)
    return N.scale(income,C.Sizes[a[3] or 2][3],100)
end
C.Rocks={}
local registered={}
C.Rewards={}
for zone,z in C.Zones do
    assert(#z.animals>0 and #z.fossils>0,"Empty biome "..z.id)
    assert(zone==1 or C.Zones[zone-1].order~=z.order,"Duplicate biome order "..tostring(z.order))
    -- A player at the recommended speed is C.Chase.margin faster than the guardian.
    local chase=C.walk(z.recommended,0)/C.Chase.margin
    z.accel*=chase/z.speed
    z.speed=chase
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