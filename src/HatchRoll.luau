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
local function weight(pool,id,best,luck,jackpot)
    local gap=best-C.Animals[id][4]
    if jackpot then return gap==0 and 1 or 0 end
    local weights=C.PoolWeights[pool]
    return (weights and weights[id] or 1)*luck^(-gap*C.RarityExponent)
end
function Roll.speciesAtLuck(pool,species,luck,best,jackpot)
    best=best or highestRarity(pool)
    local match,total=0,0
    for _,id in pool do
        local w=weight(pool,id,best,luck,jackpot)
        total+=w
        if id==species then match+=w end
    end
    return match/total
end
function Roll.speciesChance(pool,species,zone,jackpot)
    local best=highestRarity(pool)
    local chance=0
    if jackpot then return Roll.speciesAtLuck(pool,species,C.MaxLuck,best,true) end
    for _,pair in C.luckWeights(zone) do
        chance+=pair[2]*Roll.speciesAtLuck(pool,species,pair[1],best)
    end
    return math.min(1,chance)
end
function Roll.species(rng,pool,luck,jackpot)
    local best=highestRarity(pool)
    local total=0
    for _,id in pool do total+=weight(pool,id,best,luck,jackpot) end
    local cursor=rng:NextNumber()*total
    for _,id in pool do
        cursor-=weight(pool,id,best,luck,jackpot)
        if cursor<0 then return id end
    end
    for _,id in pool do if C.Animals[id][4]==best then return id end end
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
    local k=math.max(1,luck^C.SizeExponent*C.EggSizes[eggSize or 2][4])
    local minimum=luck>=C.MaxLuck and C.MaxLuckSizeRank or 1
    return tilted(rng,C.SizeRoll,k,C.sizeRank,minimum)
end
local mutationRows={}
for id=2,#C.Mutations do
    local m=C.Mutations[id]
    table.insert(mutationRows,{id,m[4],m[5]})
end
local function mutationRank(id) return C.Mutations[id][6] end
function Roll.mutation(rng,luck,prism)
    local base=math.min(C.MutationCap,(C.BaseOdds+8*prism)/100)
    local boosted=Roll.odds(base,luck^C.MutationExponent)
    -- Preserve the 1x baseline and leave room for unmutated rolls below max luck.
    local chance=base+(C.MutationCap-base)*(boosted-base)/(1-base)
    local premium=luck>=C.MaxLuck
    local minimum=premium and C.MaxLuckMutationRank or 1
    if not rng then
        local odds=tilted(nil,mutationRows,luck,mutationRank,minimum)
        if not premium then
            for id,p in odds do odds[id]=p*chance end
            odds[1]=1-chance
        end
        return odds
    end
    if not premium and rng:NextNumber()>=chance then return 1 end
    return tilted(rng,mutationRows,luck,mutationRank,minimum)
end
function Roll.draw(rng,id,prism,eggSize)
    local rock=C.Rocks[id]
    local zone=rock[7] or 1
    local luck=rock.jackpot and C.MaxLuck or Roll.tier(rng:NextNumber(),zone)
    local species=Roll.species(rng,rock[5],luck,rock.jackpot)
    local variant=rock.jackpot and 9 or Roll.mutation(rng,luck,prism)
    local size=rock.jackpot and 8 or Roll.size(rng,luck,eggSize)
    -- Save the pre-hatch species chance for this egg. Older specimens have no provenance.
    return {species,variant,size,false,rock.event or "",false,false,Roll.speciesChance(rock[5],species,zone,rock.jackpot)},luck
end
return Roll
