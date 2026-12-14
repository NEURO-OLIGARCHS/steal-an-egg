-- Server-only reward selection. Repeated pool entries retain their base weight.
local C=require(game.ReplicatedStorage.Balance)
local Roll={}
function Roll.odds(p,k)
    return p*k/(1-p+p*k)
end
function Roll.tier(n)
    for _,pair in C.Luck do
        n-=pair[2]
        if n<=0 then return pair[1] end
    end
    error("Luck weights must sum to 10000")
end
function Roll.species(rng,pool,luck)
    local best=0
    for _,id in pool do best=math.max(best,C.Animals[id][4]) end
    local bonus=luck^C.RarityExponent
    local function weight(id)
        if C.Animals[id][4]==best then return bonus end
        return luck>=50 and 0 or 1
    end
    local total=0
    for _,id in pool do total+=weight(id) end
    local cursor=rng:NextNumber()*total
    for _,id in pool do
        cursor-=weight(id)
        if cursor<0 then return id end
    end
    for _,id in pool do if C.Animals[id][4]==best then return id end end
end
function Roll.draw(rng,id,prism,eggSize)
    local rock=C.Rocks[id]
    local luck=Roll.tier(rng:NextInteger(1,10000))
    local species=Roll.species(rng,rock[5],luck)
    local variant=1
    if rng:NextNumber()<Roll.odds((C.BaseOdds+8*prism)/100,luck) then
        local n=rng:NextInteger(1,math.round(C.BaseOdds*100))
        for i=2,#C.Mutations do
            n-=C.Mutations[i][4]
            if n<=0 then variant=i break end
        end
    end
    -- Single-species deposits cannot award an out-of-pool species.
    if luck>=5 and C.Animals[species][4]==1 then variant=math.max(2,variant) end
    if luck>=25 then variant=math.max(variant,luck>=100 and 5 or luck>=50 and 4 or 3) end
    local n=rng:NextInteger(1,100)
    for size,weight in C.EggSizes[eggSize][4] do
        n-=weight
        if n<=0 then return {species,variant,size,false,rock.event or ""},luck end
    end
    error("Invalid egg size row")
end
return Roll