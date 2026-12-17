-- Server-only reward selection. Repeated pool entries retain their base weight.
-- One geometric luck tier drives species, size and mutation for each egg.
local C=require(game.ReplicatedStorage.Balance)
local Roll={}
function Roll.odds(p,k)
    return p*k/(1-p+p*k)
end
function Roll.tier(n,zone)
    for _,pair in C.luckWeights(zone) do
        n-=pair[2]
        if n<=0 then return pair[1] end
    end
    return C.Luck[1][1]
end
local function highestRarity(pool)
    local best=0
    for _,id in pool do best=math.max(best,C.Animals[id][4]) end
    return best
end
local function weights(luck)
    return luck^C.RarityExponent,luck>=64 and 0 or 1
end
local function weight(id,best,top,other)
    return C.Animals[id][4]==best and top or other
end
function Roll.speciesAtLuck(pool,species,luck,best)
    best=best or highestRarity(pool)
    local top,other=weights(luck)
    local match,total=0,0
    for _,id in pool do
        local w=weight(id,best,top,other)
        total+=w
        if id==species then match+=w end
    end
    return match/total
end
function Roll.speciesChance(pool,species,zone,jackpot)
    local best=highestRarity(pool)
    local chance=0
    for _,pair in (jackpot and {{C.Luck[#C.Luck][1],1}} or C.luckWeights(zone)) do
        chance+=pair[2]*Roll.speciesAtLuck(pool,species,pair[1],best)
    end
    return math.min(1,chance)
end
function Roll.species(rng,pool,luck)
    local best=highestRarity(pool)
    local top,other=weights(luck)
    local total=0
    for _,id in pool do total+=weight(id,best,top,other) end
    local cursor=rng:NextNumber()*total
    for _,id in pool do
        cursor-=weight(id,best,top,other)
        if cursor<0 then return id end
    end
    for _,id in pool do if C.Animals[id][4]==best then return id end end
end
local function floorFor(list,luck)
    for _,row in list do if luck>=row[1] then return row[2] end end
    return 0
end
-- Weighted pick over rows {id, weight, exponent}; rows under the minimum rank are excluded.
local function tilted(rng,rows,luck,rankOf,minimum)
    local total=0
    for _,row in rows do
        if rankOf(row[1])>=minimum then total+=row[2]*luck^row[3] end
    end
    -- BalanceCheck passes nil to enumerate the same conditional weights.
    if not rng then
        local probabilities={}
        for _,row in rows do
            if rankOf(row[1])>=minimum then probabilities[row[1]]=row[2]*luck^row[3]/total end
        end
        return probabilities
    end
    local cursor=rng:NextNumber()*total
    local last
    for _,row in rows do
        if rankOf(row[1])<minimum then continue end
        last=row[1]
        cursor-=row[2]*luck^row[3]
        if cursor<0 then return row[1] end
    end
    return last
end
function Roll.size(rng,luck,eggSize)
    local k=math.max(1,luck*C.EggSizes[eggSize or 2][4])
    return tilted(rng,C.SizeRoll,k,C.sizeRank,floorFor(C.SizeFloor,luck))
end
local mutationRows={}
for id=2,#C.Mutations do
    local m=C.Mutations[id]
    table.insert(mutationRows,{id,m[4],m[5]})
end
local function mutationRank(id) return C.Mutations[id][6] end
function Roll.mutation(rng,luck,prism,common)
    local chance=Roll.odds(math.min(.95,(C.BaseOdds+8*prism)/100),luck)
    local minimum=floorFor(C.MutationFloor,luck)
    local sure=luck>=C.MutationSure or minimum>0 or (common and luck>=8)
    if not rng then
        local odds=tilted(nil,mutationRows,luck,mutationRank,math.max(1,minimum))
        if not sure then
            for id,p in odds do odds[id]=p*chance end
            odds[1]=1-chance
        end
        return odds
    end
    if not sure and rng:NextNumber()>=chance then return 1 end
    return tilted(rng,mutationRows,luck,mutationRank,math.max(1,minimum))
end
function Roll.draw(rng,id,prism,eggSize)
    local rock=C.Rocks[id]
    local zone=rock[7] or 1
    local luck=rock.jackpot and C.Luck[#C.Luck][1] or Roll.tier(rng:NextNumber(),zone)
    local species=Roll.species(rng,rock[5],luck)
    local variant=Roll.mutation(rng,luck,prism,C.Animals[species][4]==1)
    local size=Roll.size(rng,luck,eggSize)
    if rock.jackpot then
        -- Guaranteed Extra Giant Celestial of the top rarity.
        variant,size=9,8
    end
    -- Save the pre-hatch species chance for this egg. Older specimens have no provenance.
    return {species,variant,size,false,rock.event or "",false,false,Roll.speciesChance(rock[5],species,zone,rock.jackpot)},luck
end
return Roll
