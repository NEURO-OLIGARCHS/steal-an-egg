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
assert(C.MaxLuck==500 and roll.odds(.075,1)==.075)
-- Both Jungle skins and sizes, including repeated species substitutions.
do
    local dice=Random.new(5721)
    for _,id in C.Biomes.jungle.nodes do
        for size=2,3 do
            local pool=C.eggPool(id,size)
            assert(roll.speciesAtLuck(pool,45,3)>0)
            for _,luck in {24,25,30,50,100,500} do
                for _,species in pool do
                    if C.Animals[species][4]==1 then assert(roll.speciesAtLuck(pool,species,luck)==0) end
                end
                for i=1,100 do
                    local pet=roll.draw(dice,id,0,size,luck,nil,nil,{42,83,43})
                    assert(tonumber(C.base(pet))>=15 and (luck<50 or C.sizeRank(pet[3])>=2))
                end
            end
        end
    end
end
local horizon=math.max(15,#C.Zones)
-- Check the exact ticket boundaries, including the last cent before x500.
local function forcedLuck(zone,ticket,u)
    return roll.luck({NextInteger=function(_,lo,hi)
        assert(lo==1 and hi==1000000)
        return ticket
    end,NextNumber=function() return u end},zone)
end
for zone=1,horizon do
    local sum=0
    for i,row in C.luckWeights(zone) do
        sum+=row[2]
        assert(forcedLuck(zone,row.ppm,0)==row[1])
        if row.upper then
            local last=(row.upper[1]*100-1)/100
            assert(forcedLuck(zone,row.upper.ppm+1,1)==last)
            local previous=row[1]
            for j=1,64 do
                local value=C.luckAtFraction(row,j/64)
                assert(value>=previous and value<=last,"Nonmonotone luck distribution")
                previous=value
            end
        else
            assert(row[1]==500 and row.ppm==20 and row[2]==.00002)
        end
    end
    assert(math.abs(sum-1)<1e-9,"Luck weights must sum to one")
    assert(forcedLuck(zone,1,0)==500 and forcedLuck(zone,21,1)==499.99)
end
do
    local check=Random.new(91)
    assert(math.abs(roll.mutation(nil,1,0)[1]-.96)<1e-10)
    assert(math.abs(roll.mutation(nil,1,3)[1]-.72)<1e-10)
    assert(roll.mutation(nil,32,0)[1]>.40 and roll.mutation(nil,32,0)[1]<.65)
    for egg in C.EggSizes do
        assert(roll.size(nil,1.01,egg)[2]<roll.size(nil,1,egg)[2],"Size roll has a flat start")
    end
    for _,tier in C.Luck do
        local luck=tier[1]
        for egg in C.EggSizes do
            local sizes=roll.size(nil,luck,egg)
            local mutations=roll.mutation(nil,luck,0)
            assert((luck>=24 and sizes[2]==0 or luck<24 and sizes[2]>0) and mutations[1]>=1-C.MutationCap-1e-10)
            if luck==16 then assert(sizes[2]>.25) end
        end
        for _=1,40 do
            local size=roll.size(check,luck,2)
            local mutation=roll.mutation(check,luck,0)
            assert(C.Sizes[size] and size~=1 and C.Mutations[mutation])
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
    for _,id in z.animals do
        local key=(z.collection or z.id).."_find"..id
        local matches=0
        for _,reward in C.Rewards do
            if reward.key==key then
                matches+=1
                assert(C.eligible(reward,{[tostring(id)]=true}) and not C.eligible(reward,{}))
            end
        end
        assert(matches==1,key)
    end
end
for i=2,#C.Economy do
    for _,kind in {"Drill","Mill"} do assert(N.less(C.cost(kind,i-1),C.cost(kind,i))) end
    for trail=0,#C.Trails do assert(N.less(C.training(i-1,trail),C.training(i,trail))) end
end
for i=1,#C.Trails do assert(N.less(C.training(1,i-1),C.training(1,i))) end
assert(#C.Trails==20 and C.training(17,20)=="120000000000000")
assert(C.eggHP(25,3)==C.MaxEggHP and C.Zones[12].recommended=="40000000000000000")
assert(math.abs(C.walk(C.MaxSpeedTarget,0)*C.RouteScale-516)<.1)
for i=2,#C.Trails do assert(N.less(C.cost("Trail",i-1),C.cost("Trail",i))) end
local veteran=table.clone(legacy)
veteran.TrailSet=nil
veteran.Trails,veteran.Trail=6,6
P.migrate(veteran)
assert(veteran.Trails==7 and veteran.TrailSet["6"] and not veteran.TrailSet["7"])
assert(C.training(1,C.TrailRank[veteran.Trail])=="3000")
veteran.TrailSet["20"]=true
P.migrate(veteran)
assert(veteran.Trails==20 and not veteran.TrailSet["19"] and not veteran.TrailSet["7"])
local style=require(R.RanchStyle)
local a={C.Zones[1].animals[1],1,2,false,"",0,0}
local hatch=roll.draw(rng,C.Zones[1].nodes[2],0,2)
local roundtrip=game.HttpService:JSONDecode(game.HttpService:JSONEncode(hatch))
assert(roundtrip[6]==false and roundtrip[7]==false and roundtrip[8]==hatch[8])
assert(math.abs(hatch[8]-roll.speciesChance(C.Rocks[C.Zones[1].nodes[2]][5],hatch[1],1))<1e-10)
assert(not style.fits({a},1,1,nil,a) and style.fits({a},8,0,nil,a))
assert(not style.fits({},C.RanchBounds.X,0,nil,a))
local lawn={Position=Vector3.zero,Size=Vector3.new(66,.4,56)}
local pen={Lawn=lawn}
local root={Position=Vector3.new(0,3,0),CFrame=CFrame.new(0,3,0)}
local _,_,valid=style.point(pen,root,{},a,0,0)
assert(valid)
local _,_,invalid=style.point(pen,root,{},a,0/0,0)
assert(not invalid)
local _,_,outside=style.point(pen,root,{},a,100,0)
assert(not outside)
assert(style.spacing({a[1],1,2})==style.spacing({a[1],1,8}))
-- Fossil IDs are persistent and no longer match drill ranks after the event fossil (13).
-- Use each rank's first regular deposit for the route.
local byRank={}
for _,z in C.Zones do
    for _,f in z.fossils do byRank[f[4]]=byRank[f[4]] or C.Rocks[f[1]] end
end
for rank=1,#C.Drills do assert(byRank[rank],"No deposit for rank "..rank) end
local liveRanks=#C.Drills
local auditBiomes=15

local last=C.Zones[#C.Zones]
local routeRanks={}
for rank,rock in byRank do
    local zone=rock[7]
    local z=C.Zones[zone]
    local sites={}
    for _,f in z.fossils do
        if not f.archived and (z.eggSizes or f[4]==rank) then table.insert(sites,f[1]) end
    end
    routeRanks[rank]={zone=zone,target=z.recommended,level=C.Economy[rank],sites=sites}
end
local endRank=liveRanks+math.max(0,auditBiomes-#C.Zones)
for rank=liveRanks+1,endRank do
    local previous=routeRanks[rank-1]
    local level=C.economyLevel(rank,previous.level)
    local fossil=last.fossils[#last.fossils]
    routeRanks[rank]={zone=previous.zone+1,target=C.nextRecommendation(previous.target),level=level,
        pool=C.Rocks[fossil[1]][5],hp=N.scale(level.hp,fossil[7] or 100,100)}
end
local result={}
local standard,boosted,mixed=0,0,0
for i=1,#C.Drills-1 do
    local level=C.Economy[i]
    local cost=C.cost("Drill",i+1)
    local income=N.scale(level.income,math.min(10,i))
    local seconds=math.ceil(N.ratio(cost,income)-.00001)
    local blended=math.ceil(N.ratio(cost,N.scale(income,65,100))-.00001)
    local bonus=math.ceil(N.ratio(cost,N.scale(income,24,10))-.00001)
    table.insert(result,{i,cost,seconds,blended,bonus,math.ceil(N.ratio(byRank[i][3],level.damage)-.00001)})
    standard+=seconds boosted+=bonus mixed+=blended
end
-- Successful returns with the actual drop and income functions. Buy the next
-- drill plus the planned support upgrades before entering the next rank.
-- Reference shopping route. Recommendations never restrict field access.
local function purchases(level)
    local zone=routeRanks[level].zone
    local mill=({1,1,2,3,4,5,6,7,9,11,13,15})[zone] or level-1
    local ranch=({1,2,3,3,4,4,5,5,6,6,7,7})[zone] or 7
    local trail=({0,1,2,3,4,6,8,10,12,14,16,18})[zone] or #C.Trails
    return mill,ranch,trail
end
local function trainingGain(mill,trail)
    if mill<=liveRanks then return C.training(mill,trail) end
    return N.scale(routeRanks[mill].level.gain,C.Trails[trail][3])
end
local function route(seed,limit,projected)
    local dice=Random.new(seed)
    local chase=Random.new(seed+8000)
    local failed=0
    local secondReady
    local cash,speed,income="0","0","0"
    local pets,history,claimed,found={},{},{},{}
    local zoneTimes={}
    local elapsed,trips,waiting,training=0,0,0,0
    local mill,ranch,trail=1,1,0
    local function advance(seconds)
        elapsed+=seconds
        cash=N.add(cash,N.scale(income,seconds))
    end
    local finish=projected and endRank or liveRanks
    for level=1,finish-1 do
        local start=elapsed
        local rank=routeRanks[level]
        local zone=rank.zone
        if zone>1 and N.less(speed,rank.target) then
            local gain=trainingGain(mill,trail)
            local ticks=math.ceil(N.ratio(N.sub(rank.target,speed),gain)-1e-8)
            local seconds=ticks*C.TrainSeconds
            advance(seconds)
            training+=seconds
            speed=N.add(speed,N.scale(gain,ticks))
        end
        if zone==2 and not secondReady then secondReady=elapsed end
        local price=rank.level.price
        local m,r,t=purchases(level+1)
        for i=mill+1,m do price=N.add(price,routeRanks[i].level.mill) end
        for i=ranch+1,r do price=N.add(price,C.cost("Ranch",i)) end
        if t>trail then price=N.add(price,C.cost("Trail",t)) end
        if level==1 then price=N.add(price,C.MillUnlock) end
        local outings=0
        repeat
            local egg=C.eggSize(dice:NextInteger(1,100),rank.sites and rank.sites[1])
            local pet,luck,hp
            if rank.pool then
                luck=roll.luck(dice,zone)
                pet={roll.species(dice,rank.pool,luck),roll.mutation(dice,luck,0),roll.size(dice,luck,egg,zone)}
                hp=N.scale(rank.hp,C.EggSizes[egg][5],100)
            else
                local id=rank.sites[1+outings%#rank.sites]
                pet,luck=roll.draw(dice,id,0,egg)
                hp=C.eggHP(id,egg)
            end
            local hits=math.ceil(N.ratio(hp,rank.level.damage)-1e-5)
            local site=level==1 and C.FirstDepth+6*C.RouteScale or C.zoneDepth(zone)/2
            local travel=C.roundTrip(speed,C.entry(zone)+site)
            local success=chase:NextNumber()<math.max(.70,.92-.02*zone)
            advance(math.ceil(travel+(hits-1)*C.Tick+C.reveal(pet,luck)+C.HatchLock+C.Encounter.overhead+(success and 0 or 3)))
            if not success then
                failed+=1
                assert(failed<10000)
                continue
            end
            trips+=1
            outings+=1
            local value=C.rate(pet)
            for _=liveRanks+1,level do value=N.scale(value,C.Expansion.income,10000) end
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
        until outings>0 and (outings>=limit or not N.less(cash,price))
        if N.less(cash,price) then
            local seconds=math.ceil(N.ratio(N.sub(price,cash),income))
            waiting+=seconds
            advance(seconds)
        end
        cash=N.sub(cash,price)
        mill,ranch,trail=m,r,t
        table.insert(history,{level+1,elapsed,elapsed-start,trips})
        zoneTimes[zone]=(zoneTimes[zone] or 0)+elapsed-start
    end
    local target=routeRanks[finish].target
    if N.less(speed,target) then
        local ticks=math.ceil(N.ratio(N.sub(target,speed),trainingGain(mill,trail)))
        local seconds=ticks*C.TrainSeconds
        training+=seconds
        advance(seconds)
        local zone=routeRanks[finish].zone
        zoneTimes[zone]=(zoneTimes[zone] or 0)+seconds
    end
    return {ready=secondReady,history=history,seconds=elapsed,waiting=waiting,training=training,trips=trips,failed=failed,zoneTimes=zoneTimes}
end
local active,passive=route(3547,math.huge),route(3547,6)
local function median(values)
    table.sort(values)
    return (values[8]+values[9])/2
end
local ready,firstDrill,trainingTimes={},{},{}
local full,idle,projectedActive,projectedIdle,projectedWait,projectedTraining,projectedTrips={},{},{},{},{},{},{}
local zoneActive,zoneIdle={},{}
for zone=1,auditBiomes do zoneActive[zone],zoneIdle[zone]={},{} end
for i=1,16 do
    local seed=3546+i
    local live=route(seed,math.huge)
    trainingTimes[i]=live.training
    full[i]=live.seconds
    firstDrill[i]=live.history[1][2]
    ready[i]=live.ready
    idle[i]=route(seed,6).seconds
    local projected=route(seed,math.huge,true)
    local capped=route(seed,6,true)
    projectedActive[i],projectedTrips[i],projectedTraining[i]=projected.seconds,projected.trips,projected.training
    projectedIdle[i],projectedWait[i]=capped.seconds,capped.waiting
    for zone=1,auditBiomes do
        zoneActive[zone][i]=projected.zoneTimes[zone] or 0
        zoneIdle[zone][i]=capped.zoneTimes[zone] or 0
    end
    task.wait()
end
local medians={training=median(trainingTimes),ready=median(ready),firstDrill=median(firstDrill),active=median(full),passive=median(idle)}
assert(medians.ready>=120 and medians.ready<=180 and medians.firstDrill<=60,
    string.format("Opening pacing: B2 %.1fs, first drill %.1fs",medians.ready,medians.firstDrill))
local projectedMedians={active=median(projectedActive),passive=median(projectedIdle),waiting=median(projectedWait),
    training=median(projectedTraining),trips=median(projectedTrips)}
assert(medians.active<medians.passive)
assert(projectedMedians.active<projectedMedians.passive and projectedMedians.waiting>0)
assert(active.seconds>300 and boosted>300,"Optimistic progression too fast")
local test=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(legacy)))
test.Cash=big
test.Claims.r1=true
local saved=P.migrate(game.HttpService:JSONDecode(game.HttpService:JSONEncode(test)))
assert(saved.Claims.r1 and saved.Cash==big and N.less(N.sub(big,"1"),saved.Cash))
-- Enumerate species, mutation and size conditional on the SAME luck draw.
-- Average the three shell sizes by their production spawn weights.
-- Cache exact integer payouts once per animal instead of doing decimal-string
-- arithmetic for every integration point.
local payouts={}
local variants={}
for id,rock in C.Rocks do
    if rock.largePool then
        variants[rock[5]]={id,2}
        variants[rock.largePool]={id,3}
        for ticket=1,100 do assert(C.eggSize(ticket,id)==(ticket<=85 and 2 or 3)) end
        local hp=({[1]={"25","39"},[2]={"154","240"},[4]={"1250","1950"},[6]={"1250","1950"}})[id]
        assert(tonumber(C.eggHP(id,3))>tonumber(C.eggHP(id,2)))
        if hp then assert(C.eggHP(id,2)==hp[1] and C.eggHP(id,3)==hp[2]) end
    end
end
local function conditional(pool,zone,prism,luck)
    local sizes={}
    if variants[pool] then
        local id,size=unpack(variants[pool])
        sizes=roll.size(nil,luck,size,zone,id)
    else
        for egg,config in C.EggSizes do
            for id,p in roll.size(nil,luck,egg,zone) do
                sizes[id]=(sizes[id] or 0)+p*config[2]/100
            end
        end
    end
    local mutations=roll.mutation(nil,luck,prism)
    local seen,total,rate={},0,0
    for _,id in pool do
        if seen[id] then continue end
        seen[id]=true
        local species=roll.speciesAtLuck(pool,id,luck)
        if not payouts[id] then
            payouts[id]={}
            for m in mutations do
                local row={}
                for s in sizes do row[s]=tonumber(C.rate({id,m,s})) end
                payouts[id][m]=row
            end
        end
        for m,pm in mutations do
            local row=payouts[id][m]
            for s,ps in sizes do
                local p=species*pm*ps
                total+=p
                rate+=p*row[s]
            end
        end
    end
    assert(math.abs(total-1)<1e-10)
    return rate,sizes,mutations
end
local function singleOdds(pool,featured,zone,prism)
    local result={mutated=0,giant=0,combined=0,featured=0,combo=0,extreme=0,x25=0,x50=0,top=0,hatch=0,rate=0}
    local previousRate=0
    for _,pair in C.luckSamples(zone) do
        local luck,w=pair[1],pair[2]
        local tierRate,sizes,mutations=conditional(pool,zone,prism,luck)
        local species=roll.speciesAtLuck(pool,featured,luck)
        result.mutated+=w*(1-mutations[1])
        result.featured+=w*species
        result.combo+=w*species*(1-mutations[1])*(1-sizes[2])
        result.extreme+=w*species*mutations[9]*sizes[8]
        local sizeMean,mutationMean=0,0
        for id,p in sizes do
            if C.sizeRank(id)>=5 then result.giant+=w*p end
            sizeMean+=p*C.Sizes[id][3]
        end
        for id,p in mutations do mutationMean+=p*C.Mutations[id][2] end
        result.combined+=w*sizeMean*mutationMean/10000
        assert(tierRate>=previousRate,"Expected pet value decreased with luck")
        previousRate=tierRate
        result.rate+=w*tierRate
        if luck>=25 then result.x25+=w end
        if luck>=50 then result.x50+=w end
        if luck==C.MaxLuck then result.top=w end
        result.hatch+=w*C.reveal(a,luck)
    end
    assert(math.abs(result.featured-roll.speciesChance(pool,featured,zone))<1e-10)
    return result
end
local function odds(pool,featured,zone,prism)
    local result=singleOdds(pool,featured,zone,prism)
    if variants[pool] then
        local id=variants[pool][1]
        local large=singleOdds(C.eggPool(id,3),featured,zone,prism)
        assert(large.rate>result.rate and large.featured>result.featured)
        local weight=C.sizesFor(id)[3][2]/100
        for key,value in result do result[key]=value+(large[key]-value)*weight end
    end
    return result
end
local function featuredSpecies(z)
    local featured=z.animals[1]
    for _,id in z.animals do
        if N.less(C.Animals[featured][3],C.Animals[id][3]) then featured=id end
    end
    return featured
end
local dice=Random.new(3547)
local incomeByEgg={}
-- Check the analytic marginals against actual joint rolls. Very rare tails
-- are validated by enumeration and forced tiers, not by a small sample.
for zone,z in C.Zones do
    local featured=featuredSpecies(z)
    for _,id in z.nodes do
        local pool=C.Rocks[id][5]
        local target=odds(pool,featured,zone,0)
        local report={id=id,mean=target.rate}
        local previous=0
        for _,luck in {1,1.25,1.5,2,4,8,16,20,24,25,50,100,250,500} do
            local rate=conditional(pool,zone,0,luck)
            assert(rate>previous,"No expected income gain for egg "..id.." at x"..luck)
            previous=rate
            if luck>=25 or luck==1 then report["x"..luck]=rate end
            if luck>1 then
                local below=conditional(pool,zone,0,luck-.01)
                local above=conditional(pool,zone,0,math.min(C.MaxLuck,luck+.01))
                assert(below<rate and above>=rate and above/below<1.02,"Income discontinuity at x"..luck)
            end
        end
        assert(report.x50>2*report.x1 and report.x500>6*report.x1)
        table.insert(incomeByEgg,report)
        local hits,count=0,512
        for n=1,count do
            local pet=roll.draw(dice,id,0,C.eggSize(dice:NextInteger(1,100),id))
            if pet[1]==featured and pet[2]~=1 and C.sizeRank(pet[3])>=2 then hits+=1 end
        end
        local expected=count*target.combo
        assert(math.abs(hits-expected)<6*math.sqrt(expected*(1-target.combo))+1)
    end
    local regular=z.nodes[#z.nodes]
    for _,fixed in {1,2.22,25,50,100,499.99,500} do
        local pet,luck=roll.draw(dice,regular,0,1,fixed)
        assert(luck==fixed and table.find(C.Rocks[regular][5],pet[1]))
    end
    task.wait()
end
local projection={zones={},players=C.Encounter.players,sites=0,residents=0,medians=projectedMedians}
-- Six independent full profiles. Exercise real drops, income and migration
-- without opening a store, adding instances or mutating any player state.
for player=1,projection.players do
    local d=game.HttpService:JSONDecode(game.HttpService:JSONEncode(saved))
    d.Ranch=#C.RanchSlots
    d.Animals,d.Bag={},{}
    local function fill(list,count)
        for n=1,count do
            local z=C.Zones[(n+player-2)%#C.Zones+1]
            local pet=roll.draw(dice,z.nodes[1],0,C.eggSize(dice:NextInteger(1,100),z.nodes[1]))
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
local tiers={}
for _,row in C.Luck do
    local luck=row[1]
    local sizes=roll.size(nil,luck,2)
    local giant=0
    for id,p in sizes do if C.sizeRank(id)>=5 then giant+=p end end
    table.insert(tiers,{luck=luck,mutated=round(1-(roll.mutation(nil,luck,0)[1] or 0)),
        prism3=round(1-(roll.mutation(nil,luck,3)[1] or 0)),big=round(1-(sizes[2] or 0)),giant=round(giant)})
end
local previousLevel=C.Economy[#C.Economy]
local target=last.recommended
local lastWalk=C.StartSpeed
local specimens=require(R.Specimens)
-- Longer-route scenario only. Future zones inherit the last guardian's movement profile.
local function escapes(zone,profile,walk,chase,fraction)
    walk*=C.RouteScale
    chase*=C.RouteScale
    local depth=C.zoneDepth(zone)*fraction
    local player=Vector3.new(0,0,-depth)
    local guard=specimens.guardPost(zone)+Vector3.zAxis*(C.entry(zone))
    local speed=0
    local dt=.05
    for tick=1,math.ceil((C.entry(zone)+depth)/(walk*dt)) do
        player+=Vector3.zAxis*walk*dt
        if tick*dt<=.4 then continue end
        local delta=player-guard
        if delta.Magnitude<=profile.reach then return false end
        speed=math.min(chase,speed+dt*profile.accel*chase/profile.speed)
        if delta.Magnitude>.15 then guard+=delta.Unit*math.min(delta.Magnitude,speed*dt) end
    end
    return true
end
projection.longRoutes={}
for i=1,horizon do
    projection.sites+=C.siteCount(i)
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
        trainingSeconds=N.ratio(N.sub(nextTarget,target),N.scale(previousLevel.gain,C.Trails[#C.Trails][3]))*C.TrainSeconds
        assert(trainingSeconds>0 and trainingSeconds<3600)
        previousLevel=level
        target=nextTarget
        guardian=C.guardSpeed(i,target)
        hp=N.scale(level.hp,f[7] or 100,100)
    end
    local walk=C.walk(target,0)
    assert(walk>lastWalk and walk>guardian and C.walk(target,0)<C.SpeedCap)
    lastWalk=walk
    local chance=odds(rock[5],featuredSpecies(roster),i,0)
    assert(chance.top==.00002 and chance.combined>=1 and chance.combined<2)
    local rate=N.scale(level.income,math.min(10,rank))
    local seconds=N.ratio(level.price,rate)
    local travel=C.roundTrip(target,C.entry(i)+C.zoneDepth(i)/2)
    local hits=math.ceil(N.ratio(hp,level.damage)-1e-5)
    local cycleTime=(hits-1)*C.Tick+chance.hatch+C.HatchLock+C.Encounter.overhead
    local perHour=3600/(travel+cycleTime)
    local perMinute=z and C.spawnRate(i,chance.hatch) or perHour*projection.players/60
    local minutes25,minutes50=1/(perMinute*chance.x25),1/(perMinute*chance.x50)
    if z then
        assert(minutes25>=2 and minutes25<=5 and minutes50>=50 and minutes50<=75,
            "Natural egg encounter times in "..z.id)
    end
    if i<=15 then
        local longTravel=travel
        local cycle=longTravel+cycleTime
        assert(escapes(i,roster,walk,guardian,.5),"Midpoint escape failed in zone "..i)
        local expectedRate=chance.rate*(C.Expansion.income/10000)^math.max(0,i-#C.Zones)
        local mill,ranch,trail=purchases(rank)
        local fullRanchRate=expectedRate*C.RanchSlots[ranch]
        table.insert(projection.longRoutes,{zone=i,rank=rank,walk=round(walk),guardian=round(guardian),
            hits=hits,cycle=round(cycle),expectedRate=round(expectedRate),slots=C.RanchSlots[ranch],
            idleDrillHours=round(tonumber(level.price)/fullRanchRate/3600),nextDrill=level.price,
            mill=mill,millCost=routeRanks[mill].level.mill,ranchCost=C.cost("Ranch",ranch),
            trailCost=trail>0 and C.cost("Trail",trail) or "0",
            activeSeconds=median(zoneActive[i]),idleRouteSeconds=median(zoneIdle[i]),
            training=trainingSeconds,
            deep=escapes(i,roster,walk,guardian,.85)})
    end
    assert(hits<=60)
    if z or i<=15 or i==horizon then
        table.insert(projection.zones,{zone=i,rank=rank,walk=round(walk),lead=round(walk-guardian),roundTrip=round(travel),
            baseHours=round(seconds/3600),traitHours=round(seconds/chance.combined/3600),trainingSeconds=trainingSeconds,
            hits=hits,hatches=round(perHour),spawnsPerMinute=round(perMinute),x500ppm=round(chance.top*1e6),
            x25Minutes=round(minutes25),x50Minutes=round(minutes50),x500Hours=round(1/(60*perMinute*chance.top)),
            x25Plus=round(chance.x25),x50Plus=round(chance.x50),
            mutated=round(chance.mutated),giant=round(chance.giant),combined=round(chance.combined),
            featured=round(chance.featured),combo=chance.combo,comboPerHour=round(chance.combo*perHour),extreme=chance.extreme})
    end
end
return game.HttpService:JSONEncode({drills=result,baseline=standard,mixed=mixed,boosted=boosted,
    active=active,passive=passive,medians=medians,tiers=tiers,projection=projection,incomeByEgg=incomeByEgg})