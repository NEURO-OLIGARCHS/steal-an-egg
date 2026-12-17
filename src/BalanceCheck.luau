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
assert(base==1000000 and roll.odds(.075,1)==.075,"Luck base weights must sum to 1000000")
local previous
local horizon=math.max(50,#C.Zones)
for zone=1,horizon do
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
            local mutation=roll.mutation(check,tier[1],0)
            assert(C.Sizes[size] and size~=1 and C.Mutations[mutation])
            if tier[1]>=1000 then assert(size==8 and mutation==9) end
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
        local chance=roll.speciesChance(rock[5],id,rock[7],rock.jackpot)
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
local lawn={Position=Vector3.zero,Size=Vector3.new(66,.4,56)}
assert(style.point(lawn,33,28) and not style.point(lawn,33.01,28))
assert(not style.point(lawn,0/0,0) and not style.point(lawn,0,math.huge))
local edge=CFrame.lookAlong(Vector3.new(32.75,3,27.75),Vector3.new(1,0,1))
local edgeX,edgeZ,edgeValid=style.aim(lawn,{Position=edge.Position,CFrame=edge})
assert(edgeValid and edgeX==33 and edgeZ==28)
local outside=edge+Vector3.new(1,0,0)
local _,_,outsideValid=style.aim(lawn,{Position=outside.Position,CFrame=outside})
assert(not outsideValid)
local overlapping={table.clone(a),table.clone(a)}
assert(style.position({Lawn=lawn},overlapping,1)==style.position({Lawn=lawn},overlapping,2))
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
-- Successful returns with the actual drop and income functions. Buy the next
-- drill plus the planned support upgrades before entering the next rank.
local function purchases(level)
    local zone=byRank[level][7]
    local ranch,trail=1,0
    for _,rank in {4,7,9,11,12,14} do if level>=rank then ranch+=1 end end
    for _,rank in {3,6,9,11,13,15} do if level>=rank then trail+=1 end end
    -- Catch up the last optional mills over several expansion zones.
    local mill=zone>11 and math.min(level-1,10+2*(zone-11)) or math.max(1,zone-1)
    return mill,ranch,trail
end
local function route(seed,limit,boostedRunes)
    local dice=Random.new(seed)
    local cash,speed,income="0","0","0"
    local pets,history,claimed,found={},{},{},{}
    local elapsed,trips,waiting,training=0,0,0,0
    local harvest,prism=0,0
    local mill,ranch,trail=1,1,0
    local function advance(seconds)
        elapsed+=seconds
        cash=N.add(cash,N.scale(N.scale(income,100+35*harvest,100),seconds))
    end
    for level=1,#C.Drills-1 do
        local start=elapsed
        local rock=byRank[level]
        local zone=rock[7]
        local z=C.Zones[zone]
        if N.less(speed,z.recommended) then
            local gain=C.training(mill,trail)
            local ticks=math.ceil(N.ratio(N.sub(z.recommended,speed),gain)-1e-8)
            advance(ticks)
            training+=ticks
            speed=N.add(speed,N.scale(gain,ticks))
        end
        local price=C.cost("Drill",level+1)
        local m,r,t=purchases(level+1)
        for i=mill+1,m do price=N.add(price,C.cost("Mill",i)) end
        for i=ranch+1,r do price=N.add(price,C.cost("Ranch",i)) end
        for i=trail+1,t do price=N.add(price,C.cost("Trail",i)) end
        local sites={}
        for _,f in z.fossils do if f[4]==level then table.insert(sites,f[1]) end end
        local outings=0
        repeat
            local id=sites[1+outings%#sites]
            local pet,luck=roll.draw(dice,id,prism,C.eggSize(dice:NextInteger(1,100)))
            local hits=math.ceil(N.ratio(C.Rocks[id][3],C.Drills[level][2])-1e-5)
            local travel=2*(89+(zone-1)*C.Depth+(level==1 and C.FirstDepth+6 or C.Depth/2))/C.walk(speed,0)
            advance(math.ceil(travel+(hits-1)*C.Tick+C.reveal(pet,luck)+6))
            trips+=1
            if boostedRunes then
                -- Favorable offers at the actual rescue milestones.
                if trips==3 or trips==10 or trips==21 then harvest+=1 end
                if trips==6 or trips==15 or trips==28 then prism+=1 end
            end
            outings+=1
            local value=C.rate(pet)
            local sold
            if #pets<C.RanchSlots[ranch] or N.less(pets[1],value) then
                if #pets==C.RanchSlots[ranch] then
                    sold=table.remove(pets,1)
                    income=N.sub(income,sold)
                end
                table.insert(pets,value)
                table.sort(pets,N.less)
                income=N.add(income,value)
            else sold=value end
            if sold then cash=N.add(cash,N.scale(sold,3)) end
            if not found[tostring(pet[1])] then
                found[tostring(pet[1])]=true
                for _,reward in C.Rewards do
                    if reward.zone==zone and not claimed[reward.key] and C.eligible(reward,found) then
                        claimed[reward.key]=true
                        cash=N.add(cash,reward.cash)
                        speed=N.add(speed,reward.speed)
                    end
                end
            end
            assert(outings<5000,"Unreachable upgrade at rank "..level)
        until outings>=limit or not N.less(cash,price)
        if N.less(cash,price) then
            local seconds=math.ceil(N.ratio(N.sub(price,cash),income))
            waiting+=seconds
            advance(seconds)
        end
        cash=N.sub(cash,price)
        mill,ranch,trail=m,r,t
        table.insert(history,{level+1,elapsed,elapsed-start,trips})
    end
    local target=C.Zones[#C.Zones].recommended
    if N.less(speed,target) then
        local ticks=math.ceil(N.ratio(N.sub(target,speed),C.training(mill,trail)))
        training+=ticks
        advance(ticks)
    end
    return {history=history,seconds=elapsed,waiting=waiting,training=training,trips=trips}
end
local active,passive=route(3547,math.huge),route(3547,6)
local function median(values)
    table.sort(values)
    return (values[8]+values[9])/2
end
local full,idle,runes={},{},{}
for i=1,16 do
    full[i]=route(3546+i,math.huge).seconds
    idle[i]=route(3546+i,6).seconds
    runes[i]=route(3546+i,math.huge,true).seconds
    task.wait()
end
local medians={active=median(full),passive=median(idle),favorable=median(runes)}
assert(medians.active<medians.passive and medians.favorable<medians.active)
for i=2,#result do
    local expected=math.min(C.Expansion.maxSeconds,result[i-1][3]+1)
    assert(result[i][3]>=expected,"Savings target decreased or stalled before the cap")
end
assert(active.seconds>300 and boosted>300,"Optimistic progression too fast")
local test=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(legacy)))
test.Cash=big
test.Claims.r1=true
local saved=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(test)))
assert(saved.Claims.r1 and saved.Cash==big and N.less(N.sub(big,"1"),saved.Cash))
-- Enumerate species, mutation and size conditional on the SAME luck draw.
-- Average the three shell sizes by their production spawn weights.
local function odds(pool,featured,zone,prism)
    local result={mutated=0,giant=0,combined=0,featured=0,combo=0,extreme=0,high=0,top=0,hatch=0}
    for _,pair in C.luckWeights(zone) do
        local luck,w=pair[1],pair[2]
        local sizes={}
        for egg,config in C.EggSizes do
            for id,p in roll.size(nil,luck,egg) do
                sizes[id]=(sizes[id] or 0)+p*config[2]/100
            end
        end
        local seen,total={},0
        for _,id in pool do
            if seen[id] then continue end
            seen[id]=true
            local species=roll.speciesAtLuck(pool,id,luck)
            local mutations=roll.mutation(nil,luck,prism)
            for mutation,pm in mutations do
                for size,ps in sizes do
                    local p=species*pm*ps
                    total+=p
                    p*=w
                    result.combined+=p*C.Mutations[mutation][2]*C.Sizes[size][3]/10000
                    if mutation~=1 then result.mutated+=p end
                    if C.sizeRank(size)>=5 then result.giant+=p end
                    if id==featured then
                        result.featured+=p
                        if mutation~=1 and C.sizeRank(size)>=2 then result.combo+=p end
                        if mutation==9 and size==8 then result.extreme+=p end
                    end
                end
            end
        end
        assert(math.abs(total-1)<1e-10)
        if luck>=64 then result.high+=w end
        if luck==1000 then result.top=w end
        result.hatch+=w*C.reveal(a,luck)
    end
    assert(math.abs(result.featured-roll.speciesChance(pool,featured,zone))<1e-10)
    return result
end
local dice=Random.new(3547)
-- Check the analytic marginals against actual joint rolls. Very rare tails
-- are validated by enumeration and forced tiers, not by a small sample.
for _,z in C.Zones do
    local featured=z.animals[#z.animals]
    for _,id in z.nodes do
        local pool=C.Rocks[id][5]
        local target=odds(pool,featured,C.Rocks[id][7],0)
        local hits,count=0,2048
        for n=1,count do
            local pet=roll.draw(dice,id,0,C.eggSize(dice:NextInteger(1,100)))
            if pet[1]==featured and pet[2]~=1 and C.sizeRank(pet[3])>=2 then hits+=1 end
        end
        local expected=count*target.combo
        assert(math.abs(hits-expected)<6*math.sqrt(expected*(1-target.combo))+1)
    end
    if z.jackpotId then
        local pet,luck=roll.draw(dice,z.jackpotId,0,3)
        assert(luck==1000 and pet[2]==9 and pet[3]==8 and pet[8]>0)
    end
    local regular=z.nodes[#z.nodes]
    local forced={NextNumber=function() return .999999999 end}
    local pet,luck=roll.draw(forced,regular,0,1)
    local pool=C.Rocks[regular][5]
    for _,id in pool do assert(C.Animals[pet[1]][4]>=C.Animals[id][4]) end
    assert(luck==1000 and pet[2]==9 and pet[3]==8 and C.rate(pet)==N.scale(C.rate({pet[1],1,2}),64))
    task.wait()
end
local projection={zones={},players=6,sites=horizon*C.Nodes,residents=0}
-- Six independent full profiles. Exercise real drops, income and migration
-- without opening a store, adding instances or mutating any player state.
for player=1,projection.players do
    local d=game.HttpService:JSONDecode(game.HttpService:JSONEncode(saved))
    d.Ranch=#C.RanchSlots
    d.Animals,d.Bag={},{}
    local function fill(list,count)
        for n=1,count do
            local z=C.Zones[(n+player-2)%#C.Zones+1]
            local pet=roll.draw(dice,z.nodes[1],0,C.eggSize(dice:NextInteger(1,100)))
            list[n]=pet
            d.Found[tostring(pet[1])]=true
        end
    end
    fill(d.Animals,C.RanchSlots[d.Ranch])
    fill(d.Bag,C.BagLimit)
    local restored=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(d)))
    assert(#restored.Bag==C.BagLimit and #restored.Animals==#d.Animals and restored.Cash==d.Cash)
    for i,pet in restored.Animals do
        assert(pet[1]==d.Animals[i][1] and C.rate(pet)==C.rate(d.Animals[i]))
        projection.residents+=1
    end
end
local function round(x) return math.round(x*10000)/10000 end
local last=C.Zones[#C.Zones]
local previousLevel=C.Economy[#C.Economy]
local target=last.recommended
local lastWalk=C.StartSpeed
for i=1,horizon do
    local z=C.Zones[i]
    -- For the expansion only, reuse the final regular pool and toughness.
    local roster=z or last
    local f=roster.fossils[#roster.fossils]
    local rock=C.Rocks[f[1]]
    local rank,level,guardian,hp,trainingSeconds
    if z then
        target=z.recommended
        rank=f[4]
        level=C.Economy[rank]
        guardian=z.speed
        hp=rock[3]
    else
        rank=#C.Economy+i-#C.Zones
        level=C.economyLevel(rank,previousLevel)
        assert(N.less(previousLevel.price,level.price) and N.less(previousLevel.mill,level.mill))
        local nextTarget=C.nextRecommendation(target)
        trainingSeconds=N.ratio(N.sub(nextTarget,target),previousLevel.gain)*C.TrainSeconds
        assert(trainingSeconds>0 and trainingSeconds<3600 and level.seconds<=C.Expansion.maxSeconds)
        previousLevel=level
        target=nextTarget
        guardian=C.guardSpeed(i,target)
        hp=N.scale(level.hp,f[7] or 100,100)
    end
    local walk=C.walk(target,0)
    assert(walk>lastWalk and walk>guardian and C.walk(target,C.Runes[3][6])<C.SpeedCap)
    lastWalk=walk
    local chance=odds(rock[5],roster.animals[#roster.animals],i,0)
    assert(chance.top>=.00025 and chance.top<.0025 and chance.high<.02 and chance.combined>=1 and chance.combined<=64)
    local rate=N.scale(level.income,level.slots)
    local seconds=N.ratio(level.price,rate)
    assert(math.abs(seconds-level.seconds)<=1/tonumber(rate)+1e-8*level.seconds)
    local travel=2*(89+(i-.5)*C.Depth)/walk
    local hits=math.ceil(N.ratio(hp,level.damage)-1e-5)
    local perHour=3600/(travel+(hits-1)*C.Tick+chance.hatch+6)
    assert(hits<=60 and perHour*chance.top>=.025 and perHour*chance.top<.085)
    if z or i==12 or i==25 or i==horizon then
        table.insert(projection.zones,{zone=i,rank=rank,walk=round(walk),lead=round(walk-guardian),roundTrip=round(travel),
            baseHours=round(seconds/3600),traitHours=round(seconds/chance.combined/3600),trainingSeconds=trainingSeconds,
            hits=hits,hatches=round(perHour),x1000ppm=round(chance.top*1e6),x64Plus=round(chance.high),
            mutated=round(chance.mutated),giant=round(chance.giant),combined=round(chance.combined),
            featured=round(chance.featured),combo=chance.combo,comboPerHour=round(chance.combo*perHour),extreme=chance.extreme})
    end
end
return game.HttpService:JSONEncode({drills=result,baseline=standard,mixed=mixed,boosted=boosted,active=active,passive=passive,medians=medians,projection=projection})
