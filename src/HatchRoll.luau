-- Server-only reward selection. Repeated pool entries retain their base weight.
-- One fractional luck value drives species, size and mutation for each egg.
local C=require(game.ReplicatedStorage.Balance)
local Roll={}
function Roll.odds(p,k)
    return p*k/(1-p+p*k)
end
function Roll.luck(rng,zone)
    local bands=C.luckWeights(zone)
    local ticket=rng:NextInteger(1,1000000)
    for i=#bands,1,-1 do
        local row=bands[i]
        if ticket<=row.ppm then return C.luckAtFraction(row,rng:NextNumber()) end
    end
    error("Invalid egg luck ticket")
end
local function highestRarity(pool)
    local best=0
    for _,id in pool do best=math.max(best,C.Animals[id][4]) end
    return best
end
local function weight(pool,id,best,luck)
    local gap=best-C.Animals[id][4]
    local weights=C.PoolWeights[pool]
    return (weights and weights[id] or 1)*luck^(-gap*C.RarityExponent)
end
function Roll.speciesAtLuck(pool,species,luck,best)
    best=best or highestRarity(pool)
    local match,total=0,0
    for _,id in pool do
        local w=weight(pool,id,best,luck)
        total+=w
        if id==species then match+=w end
    end
    return match/total
end
local chanceCache={}
function Roll.speciesChance(pool,species,zone)
    zone=zone or 1
    local best=highestRarity(pool)
    local chance=0
    local byPool=chanceCache[pool] or {}
    chanceCache[pool]=byPool
    local byZone=byPool[zone] or {}
    byPool[zone]=byZone
    if byZone[species] then return byZone[species] end
    for _,pair in C.luckSamples(zone) do
        chance+=pair[2]*Roll.speciesAtLuck(pool,species,pair[1],best)
    end
    byZone[species]=math.min(1,chance)
    return byZone[species]
end
function Roll.species(rng,pool,luck)
    local best=highestRarity(pool)
    local total=0
    for _,id in pool do total+=weight(pool,id,best,luck) end
    local cursor=rng:NextNumber()*total
    for _,id in pool do
        cursor-=weight(pool,id,best,luck)
        if cursor<0 then return id end
    end
    for _,id in pool do if C.Animals[id][4]==best then return id end end
end
-- Weighted pick over rows {id, weight, exponent}. No forced cutoffs, even at x500.
local function tilted(rng,rows,luck)
    local total=0
    for _,row in rows do
        total+=row[2]*luck^row[3]
    end
    -- BalanceCheck passes nil to enumerate the same conditional weights.
    if not rng then
        local probabilities={}
        for _,row in rows do
            probabilities[row[1]]=row[2]*luck^row[3]/total
        end
        return probabilities
    end
    local cursor=rng:NextNumber()*total
    local last
    for _,row in rows do
        last=row[1]
        cursor-=row[2]*luck^row[3]
        if cursor<0 then return row[1] end
    end
    return last
end
local sizeRows={}
local function sizeRowsFor(zone)
    zone=math.clamp(zone or #C.Zones,1,#C.Zones)
    if not sizeRows[zone] then
        local t=math.min(1,(zone-1)/10) -- Size progression caps at Gilded Vault.
        local scale=C.BigSizeScale[1]+(C.BigSizeScale[2]-C.BigSizeScale[1])*t
        local rows={}
        for _,row in C.SizeRoll do
            table.insert(rows,{row[1],C.sizeRank(row[1])>=2 and row[2]*scale or row[2],row[3]})
        end
        sizeRows[zone]=rows
    end
    return sizeRows[zone]
end
function Roll.size(rng,luck,eggSize,zone,id)
    local factor=C.sizesFor(id)[eggSize or 2][4]
    local k=math.max(1,factor)+factor*(luck^C.SizeExponent-1)
    return tilted(rng,sizeRowsFor(zone),k)
end
local mutationRows={}
for id=2,#C.Mutations do
    local m=C.Mutations[id]
    table.insert(mutationRows,{id,m[4],m[5]})
end
function Roll.mutation(rng,luck,prism)
    local base=math.min(C.MutationCap,(C.BaseOdds+8*prism)/100)
    local boosted=Roll.odds(base,luck^C.MutationExponent)
    -- Preserve the 1x baseline and leave room for unmutated rolls through x500.
    local chance=base+(C.MutationCap-base)*(boosted-base)/(1-base)
    if not rng then
        local odds=tilted(nil,mutationRows,luck)
        for id,p in odds do odds[id]=p*chance end
        odds[1]=1-chance
        return odds
    end
    if rng:NextNumber()>=chance then return 1 end
    return tilted(rng,mutationRows,luck)
end
function Roll.draw(rng,id,prism,eggSize,fixedLuck)
    local rock=C.Rocks[id]
    local zone=rock[7] or 1
    local luck=fixedLuck and math.clamp(fixedLuck,1,C.MaxLuck) or Roll.luck(rng,zone)
    local pool=C.eggPool(id,eggSize)
    local species=Roll.species(rng,pool,luck)
    local variant=Roll.mutation(rng,luck,prism)
    local size=Roll.size(rng,luck,eggSize,zone,id)
    -- Save the pre-hatch species chance for this egg. Older specimens have no provenance.
    return {species,variant,size,false,rock.event or "",false,false,Roll.speciesChance(pool,species,zone)},luck
end
return Roll
