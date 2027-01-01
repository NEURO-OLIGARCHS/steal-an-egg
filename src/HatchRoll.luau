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
-- Rank distinct incomes within the actual egg, including its Large pool.
-- Thin out the bottom group progressively without changing the base tickets.
local floors={}
local function incomeFloor(pool)
    if floors[pool] then return floors[pool] end
    local rates={}
    for _,id in pool do
        local rate=tonumber(C.Animals[id][3])
        if not table.find(rates,rate) then table.insert(rates,rate) end
    end
    table.sort(rates)
    local floor=rates[math.max(1,#rates-(#rates>=5 and 2 or 1))]
    floors[pool]=floor
    return floor
end
local function smooth(t)
    t=math.clamp(t,0,1)
    return t*t*(3-2*t)
end
local function baseWeight(pool,id,best,luck)
    local gap=best-C.Animals[id][4]
    local weights=C.PoolWeights[pool]
    local w=(weights and weights[id] or 1)*luck^(-gap*C.RarityExponent)
    if luck>4 and C.Animals[id][4]==1 and table.find(C.Biomes.jungle.animals,id) then
        w*=1-smooth((luck-4)/21)
    end
    return w
end
-- Move only the weak tickets to the floor. Keep the rarer tail intact.
local function weight(pool,id,best,luck)
    local w=baseWeight(pool,id,best,luck)
    if luck<=8 then return w end
    -- Jungle already suppresses Commons. Reserve the stronger floor for near-aura eggs.
    local start=table.find(C.Biomes.jungle.animals,id) and 20 or 8
    if luck<=start then return w end
    local floor=incomeFloor(pool)
    local rate=tonumber(C.Animals[id][3])
    local share=smooth((luck-start)/(24-start))
    if rate<floor then return w*(1-share) end
    if rate>floor then return w end
    local low,at=0,0
    for _,other in pool do
        local value=tonumber(C.Animals[other][3])
        if value<floor then low+=baseWeight(pool,other,best,luck)
        elseif value==floor then at+=baseWeight(pool,other,best,luck) end
    end
    return at>0 and w*(1+share*low/at) or w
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
local function tilted(rng,rows,luck,upgrade)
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
        if upgrade then
            local moved=probabilities[2]*upgrade
            probabilities[2]-=moved
            probabilities[3]+=moved
        end
        return probabilities
    end
    local cursor=rng:NextNumber()*total
    local last
    for _,row in rows do
        last=row[1]
        local weight=row[2]*luck^row[3]
        if upgrade and row[1]==2 and cursor<weight then
            return cursor<weight*(1-upgrade) and 2 or 3
        end
        cursor-=weight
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
    -- Transfer Normal rolls to Big without affecting Giant odds or consuming another ticket.
    local start,finish=16,24
    if zone==1 then start,finish=24,50 end
    return tilted(rng,sizeRowsFor(zone),k,luck>start and smooth((luck-start)/(finish-start)) or nil)
end
local mutationRows={}
for id=2,#C.Mutations do
    local m=C.Mutations[id]
    if m[4]>0 then table.insert(mutationRows,{id,m[4],m[5]}) end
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
local function pick(rng,rows)
    local total=0
    for _,row in rows do total+=row[2] end
    local cursor=rng:NextNumber()*total
    for _,row in rows do
        cursor-=row[2]
        if cursor<0 then return row[1],row[2]/total end
    end
    return rows[#rows][1],rows[#rows][2]/total
end
-- Exclusive animal of a special stone or of Guardian Hunt, with its full chance for the showcase.
local function exclusive(rng,zone,special,event)
    if event=="hunt" and rng:NextNumber()<C.HuntChance then return 115+zone,C.HuntChance end
    local row=C.Special[special]
    if special=="anomaly" then
        local share=zone==#C.Zones and row.rarest or row.share
        if rng:NextNumber()<share then return 127+zone,share*row.spawn end
    elseif row and row.species and rng:NextNumber()<row.share then
        local species,part=pick(rng,row.species)
        return species,row.share*part
    end
end
local own={void=10,gift=11}
-- Mutation of a special stone or event. Without one this is the ordinary roll.
function Roll.eventMutation(rng,luck,prism,special,event)
    local row=C.Special[special]
    if row and row.mutation and rng:NextNumber()<row.mutation then return own[special] end
    if special=="golden" then
        if rng:NextNumber()<row.mutated then return tilted(rng,mutationRows,luck*row.tilt) end
    elseif event=="storm" then
        -- Raise only the overall chance. The rows keep their relative rarity.
        local plain=Roll.mutation(nil,luck,prism)
        local chance=math.min(C.MutationCap,Roll.odds(1-plain[1],C.StormOdds))
        if rng:NextNumber()>=chance then return 1 end
        return tilted(rng,mutationRows,luck)
    end
    return Roll.mutation(rng,luck,prism)
end
-- A species the player hatched just before is swapped for another ordinary one of the same egg.
-- Lucky rolls retain the selected income and rarity when breaking repeats.
local function vary(rng,pool,luck,species,recent)
    local weights=C.PoolWeights[pool]
    if not recent or not weights or not table.find(recent,species) or weights[species]<4 then return species end
    local best,rate=highestRarity(pool),tonumber(C.Animals[species][3])
    local options={}
    for _,id in pool do
        local candidate=C.Animals[id]
        local comparable=luck<=4 or (tonumber(candidate[3])==rate and candidate[4]==C.Animals[species][4])
        if comparable and weights[id]>=4 and not table.find(recent,id) and tonumber(candidate[3])<=rate*1.6 then
            local w=weight(pool,id,best,luck)
            if w>0 then table.insert(options,{id,w}) end
        end
    end
    return #options>0 and (pick(rng,options)) or species
end
-- recent lists the player's last species. special is the stone's Special attribute, event the active server event. Both are optional.
function Roll.draw(rng,id,prism,eggSize,fixedLuck,special,event,recent)
    local rock=C.Rocks[id]
    local zone=rock[7] or 1
    local luck=fixedLuck and math.clamp(fixedLuck,1,C.MaxLuck) or Roll.luck(rng,zone)
    local pool=C.eggPool(id,eggSize)
    local species,chance
    if special or event then species,chance=exclusive(rng,zone,special,event) end
    if not species then
        species=vary(rng,pool,luck,Roll.species(rng,pool,luck),recent)
        chance=Roll.speciesChance(pool,species,zone)
    end
    local variant=(special or event) and Roll.eventMutation(rng,luck,prism,special,event) or Roll.mutation(rng,luck,prism)
    local size
    if special=="titan" and rng:NextNumber()<C.Special.titan.giant then size=pick(rng,C.TitanSizes)
    else size=Roll.size(rng,luck,eggSize,zone,id) end
    -- Slot 8 keeps the species chance of this egg, slot 9 the biome. Older specimens have neither.
    return {species,variant,size,false,rock.event or (C.Animals[species][4]>=C.EventTier and special or "") or "",false,false,chance,zone},luck
end
-- How rare a specimen is overall, as 1 in N. Mutation and size count at ordinary luck.
function Roll.oddsOf(a)
    local chance=a[8] or 1/3^math.min(C.Animals[a[1]][4]-1,12)
    if a[2]==10 then chance*=C.Special.void.mutation
    elseif a[2]==11 then chance*=C.Special.gift.mutation
    elseif a[2]>1 then chance*=Roll.mutation(nil,1,0)[a[2]] or 1 end
    local size=a[3] or 2
    if C.sizeRank(size)>=2 then chance*=Roll.size(nil,1,2,a[9] or 1)[size] or 1 end
    return math.clamp(1/math.max(chance,1e-12),1,1e12)
end
return Roll
