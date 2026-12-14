local N=require(game.ReplicatedStorage.Amount)
local Http=game:GetService("HttpService")
local studio=game:GetService("RunService"):IsStudio() or game.GameId==0
local board=not studio and game:GetService("DataStoreService"):GetDataStore("ExpeditionLeaders_v1")
local function merge(entries,batch)
    local result={}
    for _,field in {"Money","Speed","Time"} do
        local users={}
        local sorted={}
        for _,value in entries[field] or {} do users[value.id]=value end
        for _,row in batch do
            local old=users[row.id]
            if not old or N.less(old.score,row[field]) then
                users[row.id]={id=row.id,name=row.name,score=row[field]}
            end
        end
        for _,entry in users do table.insert(sorted,entry) end
        table.sort(sorted,function(a,b) return N.less(b.score,a.score) end)
        while #sorted>20 do table.remove(sorted) end
        result[field]=sorted
    end
    return result
end
return function(states)
    local scores={}
    local lastSync=-120
    while true do
        local batch={}
        for p,s in states do
            local d=s.profile.data
            if N.less(d.Peak,d.Cash) then d.Peak=d.Cash end
            p:SetAttribute("Peak",d.Peak)
            p:SetAttribute("Time",d.Playtime)
            table.insert(batch,{id=p.UserId,name=p.Name,Money=d.Peak,Speed=d.Speed,Time=tostring(d.Playtime)})
        end
        if #batch>0 then
            if studio then scores=merge(scores,batch) end
            if board and os.clock()-lastSync>=120 then
                lastSync=os.clock()
                local ok,global=pcall(function()
                    return board:UpdateAsync("Best",function(old) return merge(old or {},batch) end)
                end)
                if ok then scores=global else scores={} warn("Leaderboard update failed",global) end
            end
            workspace:SetAttribute("RankScope",studio and "Studio session" or scores.Money and "Global top 20" or "Global unavailable")
            workspace:SetAttribute("Rankings",Http:JSONEncode(scores))
        end
        task.wait(10)
    end
end