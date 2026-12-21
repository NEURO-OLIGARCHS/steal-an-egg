-- Studio Play server diagnostic. Seeded rolls only, no world or profile writes.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local Roll=require(game.ServerScriptService.HatchRoll)
local zone=C.Biomes.valley
assert(zone==C.Zones[2] and #zone.nodes==2 and C.Rocks[5] and not table.find(zone.nodes,5))
local seen={}
for _,id in zone.nodes do
    for ticket=1,100 do assert(C.eggSize(ticket,id)==(ticket<=85 and 2 or 3)) end
    for size=2,3 do
        for _,animal in C.eggPool(id,size) do seen[animal]=true end
    end
end
for _,id in zone.animals do assert(seen[id]) end
-- Evaluate income with the game's full luck distribution, size and mutation rolls.
local function yieldFor(id,pool,size,totals,weight)
    local income,epic=0,0
    for _,pair in C.luckSamples(2) do
        local luck,w=unpack(pair)
        local sizes=Roll.size(nil,luck,size,2,id)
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
            for j,power in {75,200,500} do taps[j]+=w*math.ceil(health/power) end
            table.insert(report,{id,size,health,payout,rare})
        end
    end
    local _,cycle=C.spawnRate(2)
    return {mean=rate,hp=hp,epic=epic,taps=taps,cycle=cycle,details=report,totals=totals}
end
-- Pre-Oasis biome with three equally likely deposits and global egg sizes.
local baseline={mean=201.8574439765488,hp=1356.25,cycle=32.2009093736219}
local proposed=stats(zone.nodes)
assert(math.abs(proposed.mean/baseline.mean-1)<.015)
assert(math.abs(proposed.hp/baseline.hp-1)<.005)
assert(math.abs(proposed.cycle-baseline.cycle)<.1)
local details=proposed.details
for i=1,2 do
    assert(math.abs(details[i][4]/details[i+2][4]-1)<.015)
end
for _,i in {1,3} do
    local regular,large=details[i],details[i+1]
    assert(large[3]>regular[3] and large[5]>regular[5])
    assert(large[4]/large[3]>regular[4]/regular[3])
end
local rng=Random.new(174)
local counts={[4]={0,0,0},[6]={0,0,0}}
for _=1,6000 do
    local id=zone.nodes[rng:NextInteger(1,#zone.nodes)]
    local size=C.eggSize(rng:NextInteger(1,100),id)
    counts[id][size]+=1
    local reward=Roll.draw(rng,id,0,size)
    local pool=C.eggPool(id,size)
    assert(table.find(pool,reward[1]))
    assert(reward[8]==Roll.speciesChance(pool,reward[1],2))
end
for _,id in zone.nodes do
    assert(counts[id][1]==0 and counts[id][2]>counts[id][3] and counts[id][3]>0)
end
return game.HttpService:JSONEncode({baseline=baseline,actual=proposed,oasis=counts[4],scarab=counts[6]})

