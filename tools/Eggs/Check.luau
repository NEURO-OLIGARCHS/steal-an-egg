-- Run once in Edit and again on the Play server. No profile writes.
local R=game.ReplicatedStorage
local running=game.RunService:IsRunning()
-- Glacier Heart uses the PolarisGeode template inside OreVisuals instead of a registered design.
local templates={[17]=true}
local function check(C,Egg)
    local S=running and require(R.Specimens)
    local Roll=running and require(game.ServerScriptService.HatchRoll)
    local rng=Random.new(174)
    local report={}
    local checked={}
    for index,zone in C.Zones do
        if not zone.eggSizes and not Egg.designs[zone.nodes[1]] then continue end
        local species={}
        local hp=0
        local large=0
        for _,id in zone.nodes do
            local design=Egg.designs[id]
            assert(design or templates[id],"Missing design "..id)
            checked[id]=true
            local source=design and assert(R.Content:FindFirstChild(design.module),design.module)
            if design and not running then
                for _,name in {design.name,design.variant} do
                    assert(source:FindFirstChild(name),name)
                    for label,data in Egg.decode(source,name) do
                        local vertices,indices=data[1],data[2]
                        assert(#vertices>0 and #vertices%9==0 and #indices>0 and #indices%3==0,name.." "..label)
                        for _,v in indices do
                            assert(v%1==0 and v>=1 and v<=#vertices/9,name.." index")
                        end
                    end
                end
            end
            for ticket=1,100 do
                local size=C.eggSize(ticket,id)
                assert(size==(not zone.eggSizes and ticket<=25 and 1 or ticket<=85 and 2 or 3),"Size odds "..id)
                hp+=tonumber(C.eggHP(id,size))/(100*#zone.nodes)
            end
            assert(tonumber(C.eggHP(id,3))>tonumber(C.eggHP(id,2)),"HP "..id)
            for size=zone.eggSizes and 2 or 1,3 do
                local pool=assert(C.eggPool(id,size),"Missing pool "..id)
                local total=0
                local tier=C.eggTier(id,size)
                assert(C.Tiers[tier],"Rarity "..id)
                for _,animal in pool do
                    species[animal]=true
                    total+=C.PoolWeights[pool][animal]
                end
                assert(math.abs(total-100)<1e-8,"Odds "..id)
                local reach=0
                for _,animal in pool do
                    if C.Animals[animal][4]>=tier then reach+=C.PoolWeights[pool][animal] end
                end
                assert(reach>=C.EggTierFloor-1e-6,"Rarity label promises too much "..id)
            end
        end
        for _,animal in zone.animals do assert(species[animal],"Unreachable species "..animal) end
        local row={hp=math.round(hp*100)/100}
        report[zone.id]=row
        if not running then continue end
        local points={}
        local gap=math.huge
        local function add(p)
            assert(S.clear(p,index,points),zone.id.." overlap")
            for _,other in points do gap=math.min(gap,(p-other).Magnitude) end
            table.insert(points,p)
        end
        for _,m in workspace.Expedition.Fossils:GetChildren() do
            if m:GetAttribute("Zone")==index and not m:GetAttribute("EventEgg") then
                assert(table.find(zone.nodes,m:GetAttribute("Kind")) and m:GetAttribute("EggSize")>=(zone.eggSizes and 2 or 1),zone.id)
                add(m:GetPivot().Position)
            end
        end
        assert(#points==C.siteCount(index),zone.id.." site count")
        for i=1,6000 do
            local id=zone.nodes[rng:NextInteger(1,#zone.nodes)]
            local size=C.eggSize(rng:NextInteger(1,100),id)
            if size==3 then large+=1 end
            local a=Roll.draw(rng,id,0,size)
            local pool=C.eggPool(id,size)
            assert(table.find(pool,a[1]) and a[8]==Roll.speciesChance(pool,a[1],index),zone.id)
            if i%10==0 then
                table.remove(points,rng:NextInteger(1,#points))
                local p
                for attempt=1,20 do
                    p=S.scatter(rng,index,points,index==1 and i%90==0)
                    if p then break end
                end
                add(assert(p,zone.id.." scatter"))
            end
        end
        row.large=large
        row.minGap=gap
    end
    for id in Egg.designs do assert(type(id)=="string" or checked[id],"Inactive design "..id) end
    return game.HttpService:JSONEncode(report)
end
if running then return check(require(R.Balance),require(R.Content.EggVisuals)) end

-- Fresh module identities bypass Edit's require cache, including old biome tables.
local root=Instance.new("Folder")
local content=Instance.new("Folder",root)
content.Name="Content"
local ok,result=pcall(function()
    for _,m in {R.Amount,R.Balance} do m:Clone().Parent=root end
    for _,m in {R.Content.Biomes,R.Content.Calendar,R.Content.Creatures,R.Content.EggVisuals} do
        m:Clone().Parent=content
    end
    return check(require(root.Balance),require(content.EggVisuals))
end)
root:Destroy()
assert(ok,result)
return result
