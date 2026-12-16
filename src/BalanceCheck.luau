-- Studio Edit diagnostic. No writes or player data access.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local N=require(R.Amount)
local P=require(game.ServerScriptService.Profiles)
local legacy=P.migrate({Version=1,Cash=1534,Speed=21,Tier=3,Runes={0,0,0,0,0,0},Found={["1"]=true},Animals=table.create(7,{1,2})})
assert(legacy.Cash=="1534" and legacy.Speed=="21" and #legacy.Animals==7 and C.RanchSlots[legacy.Ranch]>=7)
local big="1"..string.rep("0",400)
assert(N.sub(N.add(big,"1"),big)=="1")
assert(N.scale(N.scale(big,1234567),1,1234567)==big)
assert(N.sub(big,"1")==string.rep("9",400))
assert(C.walk(big,0)==C.SpeedCap)
local roll=require(game.ServerScriptService.HatchRoll)
local base=0
for _,tier in C.Luck do base+=tier[2] end
assert(base==100000 and roll.odds(.075,1)==.075,"Luck base weights must sum to 100000")
local previous
for zone=1,#C.Zones do
    local sum=0
    for i,row in C.luckWeights(zone) do
        sum+=row[2]
        assert(row[1]==C.Luck[i][1])
    end
    assert(math.abs(sum-1)<1e-9,"Luck weights must sum to one")
    local top=C.luckWeights(zone)[#C.Luck][2]
    if previous then assert(top>previous) end
    previous=top
end
assert(roll.tier(0,1)==1 and roll.tier(.999999999,1)==1000)
do
    local check=Random.new(91)
    for _,tier in C.Luck do
        for _=1,40 do
            local size=roll.size(check,tier[1],2)
            local mutation=roll.mutation(check,tier[1],0,false)
            assert(C.Sizes[size] and size~=1 and C.Mutations[mutation])
            if tier[1]>=1000 then assert(C.sizeRank(size)>=4 and C.Mutations[mutation][6]>=7) end
            if tier[1]>=C.MutationSure then assert(mutation>1) end
        end
    end
end
local eggCounts={0,0,0}
for n=1,100 do
    local i=C.eggSize(n)
    eggCounts[i]+=1
end
for i,egg in C.EggSizes do assert(eggCounts[i]==egg[2]) end
local rng=Random.new(3547)
for _,rock in C.Rocks do
    for _,tier in C.Luck do
        assert(table.find(rock[5],roll.species(rng,rock[5],tier[1])))
    end
    local sum,seen=0,{}
    for _,id in rock[5] do
        if seen[id] then continue end
        local chance=roll.speciesChance(rock[5],id,rock[7])
        assert(chance>0 and chance<=1)
        sum+=chance
        seen[id]=true
    end
    assert(math.abs(sum-1)<1e-10,"Species chances must sum to one per egg")
end
for i,z in C.Zones do
    assert(#z.animals>=6)
    for _,id in z.animals do
        local available=false
        for _,rock in z.nodes do
            if table.find(C.Rocks[rock][5],id) then available=true break end
        end
        assert(available,"Unobtainable species "..id.." in "..z.id)
    end
    assert(C.walk(z.recommended,0)>z.speed)
    local first=(i-1)*3+1
    assert(N.less(C.Rewards[first].cash,C.Rewards[first+1].cash))
    assert(N.less(C.Rewards[first+1].cash,C.Rewards[first+2].cash))
end
local style=require(R.RanchStyle)
local a={C.Zones[1].animals[1],1,2,false,"",0,0}
local hatch=roll.draw(rng,C.Zones[1].nodes[2],0,2)
local roundtrip=game.HttpService:JSONDecode(game.HttpService:JSONEncode(hatch))
assert(roundtrip[6]==false and roundtrip[7]==false and roundtrip[8]==hatch[8])
assert(math.abs(hatch[8]-roll.speciesChance(C.Rocks[C.Zones[1].nodes[2]][5],hatch[1],1))<1e-10)
assert(not style.fits({a},1,1,nil,a) and style.fits({a},8,0,nil,a))
assert(not style.fits({},C.RanchBounds.X,0,nil,a))
-- Fossil IDs are persistent and no longer match drill ranks after the event fossil (13).
-- Use each rank's first regular deposit for the route.
local byRank={}
for _,z in C.Zones do
    for _,f in z.fossils do byRank[f[4]]=byRank[f[4]] or C.Rocks[f[1]] end
end
for rank=1,#C.Drills do assert(byRank[rank],"No deposit for rank "..rank) end
local result={}
local standard,boosted,mixed=0,0,0
for i=1,#C.Drills-1 do
    local level=C.Economy[i]
    local cost=C.cost("Drill",i+1)
    local income=N.scale(level.income,level.slots)
    local seconds=math.ceil(N.ratio(cost,income)-.00001)
    local blended=math.ceil(N.ratio(cost,N.scale(income,65,100))-.00001)
    local bonus=math.ceil(N.ratio(cost,N.scale(income,24,10))-.00001)
    table.insert(result,{i,cost,seconds,blended,bonus,math.ceil(N.ratio(byRank[i][3],level.damage)-.00001)})
    standard+=seconds boosted+=bonus mixed+=blended
end
-- Repeatable route, including travel, drilling, training and the cost of replacing residents.
-- One successful return per cycle. The optimistic route mines two ranks ahead.
local function route(offset,boost)
    local cash,elapsed="0",0
    local level,ranch,mill,trail=1,1,1,0
    local speed="0"
    local pets,history,claimed,found={},{},{},{}
    local function rate()
        local total="0"
        for _,value in pets do total=N.add(total,value) end
        return N.scale(total,boost,100)
    end
    local function advance(seconds)
        elapsed+=seconds
        cash=N.add(cash,N.scale(rate(),seconds))
    end
    local function buy(kind,n)
        local price=C.cost(kind,n)
        if N.less(cash,price) then
            local waitTime=math.ceil(N.ratio(N.sub(price,cash),rate())-1e-6)
            advance(waitTime)
        end
        cash=N.sub(cash,price)
    end
    local trips=0
    while level<#C.Drills do
        local start=elapsed
        local rank=math.min(#C.Drills,level+offset)
        local rock=byRank[rank]
        local zone=rock[7]
        local target=tostring(C.Zones[zone].recommended)
        if N.less(speed,target) then
            local gain=C.training(mill,trail)
            local ticks=math.ceil(N.ratio(N.sub(target,speed),gain)-1e-6)
            advance(ticks)
            speed=N.add(speed,N.scale(gain,ticks))
        end
        local hits=math.ceil(N.ratio(rock[3],C.Drills[level][2])-.00001)
        local travel=2*(89+(zone-1)*C.Depth+(rank==1 and C.FirstDepth+6 or C.Depth/2))/C.walk(speed,0)
        local id=rock[5][1]
        local cycle=math.ceil(travel+(hits-1)*C.Tick+C.reveal({id,1,2})+2)
        assert(table.find(rock[5],id))
        local value=C.Animals[id][3]
        local price=C.cost("Drill",level+1)
        repeat
            advance(cycle)
            trips+=1
            if #pets<C.RanchSlots[ranch] then table.insert(pets,value)
            elseif N.less(pets[1],value) then pets[1]=value end
            table.sort(pets,N.less)
            found[tostring(id)]=true
            for i,reward in C.Rewards do
                if not claimed[i] and C.eligible(reward,found) then
                    claimed[i]=true
                    cash=N.add(cash,reward.cash)
                    speed=N.add(speed,reward.speed or "0")
                end
            end
        until #pets==C.RanchSlots[ranch] and pets[1]==value or not N.less(N.add(cash,N.scale(rate(),cycle)),price)
        buy("Drill",level+1)
        table.insert(history,{level+1,elapsed,elapsed-start,trips})
        level+=1
        if level>=#C.Drills then break end
        if mill<level then mill+=1 buy("Mill",mill) end
        if trail<2 and level>=2*(trail+1) then trail+=1 buy("Trail",trail) end
        if C.RanchLevels[ranch+1] and level>C.RanchLevels[ranch+1] then ranch+=1 buy("Ranch",ranch) end
    end
    return history
end
local normal,fast=route(0,100),route(2,240)
for i=2,#result do assert(result[i][3]>result[i-1][3],"Non-increasing target") end
assert(fast[#fast][2]>300 and boosted>300,"Optimistic progression too fast")
local test=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(legacy)))
test.Cash=big
test.Claims.r1=true
local saved=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(test)))
assert(saved.Claims.r1 and saved.Cash==big and N.less(N.sub(big,"1"),saved.Cash))
return game.HttpService:JSONEncode({drills=result,baseline=standard,mixed=mixed,boosted=boosted,normal=normal,fast=fast})
