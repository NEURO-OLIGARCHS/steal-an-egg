-- Studio Play server diagnostic for Primal Jungle. Seeded rolls, no profile writes.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local Roll=require(game.ServerScriptService.HatchRoll)
local zone=C.Biomes.jungle
local seen={}
for _,id in zone.nodes do
    for size=2,3 do
        for _,animal in C.eggPool(id,size) do seen[animal]=true end
    end
end
for _,id in zone.animals do assert(seen[id]) end
-- Evaluate income with the game's full luck distribution, size and mutation rolls.
local function yieldFor(id,pool,size,totals,weight)
    local income,epic=0,0
    for _,pair in C.luckSamples(1) do
        local luck,w=unpack(pair)
        local sizes=Roll.size(nil,luck,size,1,id)
        local variants=Roll.mutation(nil,luck,0)
        for _,animal in pool do
            local p=w*Roll.speciesAtLuck(pool,animal,luck)
            totals[tostring(animal)]=(totals[tostring(animal)] or 0)+p*weight
            if C.Animals[animal][4]>=4 then epic+=p end
            for m,pm in variants do
                for s,ps in sizes do income+=p*pm*ps*tonumber(C.rate({animal,m,s})) end
            end
        end
    end
    return income,epic
end
local function stats(nodes)
    local report,totals={},{}
    local rate,hp,epic=0,0,0
    local taps={0,0,0}
    for _,id in nodes do
        for size,spec in C.sizesFor(id) do
            if spec[2]==0 then continue end
            local w=spec[2]/100/#nodes
            local pool=C.eggPool(id,size)
            local payout,rare=yieldFor(id,pool,size,totals,w)
            local health=tonumber(C.eggHP(id,size))
            rate+=w*payout
            hp+=w*health
            epic+=w*rare
            for j,power in {5,15,30} do taps[j]+=w*math.ceil(health/power) end
            table.insert(report,{id,size,health,payout,rare})
        end
    end
    local _,cycle=C.spawnRate(1)
    return {mean=rate,hp=hp,epic=epic,taps=taps,cycle=cycle,details=report,totals=totals}
end
local S=require(R.Specimens)
local points={}
local retries=0
local minimum=math.huge
local function insert(pos)
    assert(S.clear(pos,1,points))
    assert(not S.clear(pos,1,{pos}))
    for _,p in points do minimum=math.min(minimum,(pos-p).Magnitude) end
    table.insert(points,pos)
end
for _,m in workspace.Expedition.Fossils:GetChildren() do
    if m:GetAttribute("Zone")==1 then
        assert(m:GetAttribute("EggSize")>=2)
        insert(m:GetPivot().Position)
    end
end
assert(#points==C.siteCount(1))
local rng=Random.new(174)
local counts={{0,0,0},{0,0,0}}
for i=1,6000 do
    local id=rng:NextInteger(1,2)
    local size=C.eggSize(rng:NextInteger(1,100),id)
    counts[id][size]+=1
    local a=Roll.draw(rng,id,0,size)
    assert(a[8]==Roll.speciesChance(C.eggPool(id,size),a[1],1))
    if i%10==0 then
        table.remove(points,rng:NextInteger(1,#points))
        local point=S.scatter(rng,1,points,i%90==0)
        while not point and retries<500 do
            retries+=1
            point=S.scatter(rng,1,points,i%90==0)
        end
        insert(assert(point))
    end
end
for id=1,2 do
    for i=1,100 do assert(C.eggSize(i,id)==(i<=85 and 2 or 3)) end
end
assert(minimum>=2*6.6*1.5+1)
local report=stats(zone.nodes)
assert(math.abs(report.mean/7.90417-1)<.01 and math.abs(report.hp/96.9333-1)<.01)
return game.HttpService:JSONEncode({retries=retries,gap=minimum,counts=counts,mean=report.mean,hp=report.hp,cycle=report.cycle})
