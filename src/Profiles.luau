local Http=game:GetService("HttpService")
local Run=game:GetService("RunService")
local studio=Run:IsStudio() or game.GameId==0
local store=not studio and game:GetService("DataStoreService"):GetDataStore("Excavation_1")
local C=require(game.ReplicatedStorage.Balance)
local N=require(game.ReplicatedStorage.Amount)
local Profiles={}
local function defaults()
    return {Version=1,Cash=0,Speed=0,Tier=1,Found={},Animals={},Runes={0,0,0,0,0,0},Rescues=0,Choices=0,Tutorial=1,Guide=2,FirstSpawnPending=true}
end
function Profiles.migrate(d)
    assert(d.Version==1 or d.Version==2 or d.Version==3)
    assert(type(d.Runes)=="table" and type(d.Animals)=="table" and type(d.Found)=="table")
    d.Cash=N.read(d.Cash)
    d.Speed=N.read(d.Speed)
    if d.Version==1 then
        d.Version=2
        d.Ranch=1
        while #d.Animals>C.RanchSlots[d.Ranch] do d.Ranch+=1 end
        -- Only a brand-new profile starts without a treadmill.
        d.Mill=d.Guide and 0 or 1
        d.Trails=0
        d.Trail=0
        d.Drill=d.Tier
        d.Bag={}
        d.Claims={}
        d.Variants={}
        d.Carryover=0
    end
    if not d.DrillSet then
        d.DrillSet={}
        for i=1,d.Drill do d.DrillSet[tostring(i)]=true end
    end
    -- Old saves bought a contiguous prefix of the six original IDs.
    if not d.TrailSet then
        d.TrailSet={}
        for id=1,d.Trails do d.TrailSet[tostring(id)]=true end
    end
    d.Trails=0
    for rank,item in C.Trails do
        if d.TrailSet[tostring(item[2])] then d.Trails=rank end
    end
    d.Version=3
    d.SpeedAwards=d.SpeedAwards or {}
    for _,z in C.Zones do
        if not N.less(d.Speed,z.recommended) then d.SpeedAwards[z.id]=true end
    end
    d.Playtime=d.Playtime or 0
    -- Profiles from before the first-session guide skip it.
    -- Guide 2 renumbered the steps. Anyone who has already hatched, saved or trained is done with it.
    if d.Guide~=2 then
        local started=(d.Tutorial or 99)>1 or d.Rescues>0 or #d.Animals>0 or #d.Bag>0 or d.Speed~="0"
        d.Tutorial=started and #C.Tutorial.steps+1 or 1
        d.Guide=2
    end
    d.Title=tonumber(d.Title) or 0
    if type(d.Feats)~="table" then
        d.Feats={}
        -- Credit veterans for what their collection already proves.
        for i,z in C.Zones do
            for _,id in z.animals do if d.Found[tostring(id)] then d.Feats.deepest=i end end
        end
        for _,list in {d.Animals,d.Bag} do
            for _,a in list do
                if C.sizeRank(a[3] or 2)>=5 then d.Feats.giants=(d.Feats.giants or 0)+1 end
                if a[3]==8 then d.Feats.extra=(d.Feats.extra or 0)+1 end
            end
        end
    end
    d.Peak=d.Peak or d.Cash
    for _,list in {d.Animals,d.Bag} do
        for _,a in list do
            a[3]=a[3] or 2
            a[4]=a[4] or false
            a[5]=a[5] or ""
            assert(C.Sizes[a[3]] and C.Animals[a[1]] and C.Mutations[a[2]])
            -- Slots 6 to 9 must stay dense in JSON.
            a[6]=a[6] or false
            a[7]=a[7] or false
            if a[9] and not a[8] then a[8]=false end
            d.Variants["a"..a[1].."m"..a[2]]=true
        end
    end
    assert(C.RanchSlots[d.Ranch]>=#d.Animals and C.Drills[d.Tier] and C.Drills[d.Drill])
    assert((d.Trail==0 or (C.TrailRank[d.Trail] and d.TrailSet[tostring(d.Trail)])) and (d.Mill==0 or C.Economy[d.Mill]))
    assert(type(d.Claims)=="table")
    require(script.Parent.RiftService).init(d)
    return d
end
local function fresh() return Profiles.migrate(defaults()) end
local LEASE=155
function Profiles.open(player)
    local self={token=Http:GenerateGUID(false),key="User_"..player.UserId,users={player.UserId}}
    if studio then self.data=fresh() return self end
    for attempt=1,4 do
        local ok,value=pcall(function()
            return store:UpdateAsync(self.key,function(old)
                local data=old and Profiles.migrate(old) or fresh()
                if data.Lease and data.Lease~=self.token and data.Expires>os.time() then return nil end
                data.Lease=self.token
                data.Expires=os.time()+LEASE
                return data,self.users
            end)
        end)
        if ok and value and value.Lease==self.token then
            self.data=value
            self.expires=value.Expires
            return self
        end
        if not ok then warn("Load failed for",self.key,value) end
        task.wait(attempt)
    end
end
-- True while this server still owns the record. A failed write alone is not fatal.
function Profiles.safe(self)
    return studio or self.closing or not self.lost and os.time()<self.expires-15
end
function Profiles.save(self,release)
    if studio then return true end
    if release then self.closing=true end
    while self.writing do task.wait(.1) end
    if self.closed or (self.closing and not release) then return true end
    self.writing=true
    local copied,snapshot=pcall(function() return Http:JSONDecode(Http:JSONEncode(self.data)) end)
    if not copied then
        self.writing=false
        warn("Unable to encode",self.key,snapshot)
        return false
    end
    if release then snapshot.Lease=nil snapshot.Expires=nil end
    local success,reason=false,"lease lost"
    -- The release write is the last chance, so it gets more attempts within the shutdown window.
    for attempt=1,release and 5 or 3 do
        local ok,result=pcall(function()
            return store:UpdateAsync(self.key,function(old)
                if not old or old.Lease~=self.token then return nil end
                if not release then snapshot.Expires=os.time()+LEASE end
                return snapshot,self.users
            end)
        end)
        if ok then
            success=result~=nil
            if success then self.expires=snapshot.Expires else self.lost=true end
            break
        end
        reason=result
        task.wait(attempt)
    end
    self.writing=false
    if release and (success or self.lost) then self.closed=true end
    if not success then warn("Save failed for",self.key,reason) end
    return success
end
return Profiles