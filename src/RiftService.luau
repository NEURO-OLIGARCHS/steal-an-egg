-- Authoritative profile transitions. No yields between validation and commit.
local C=require(game.ReplicatedStorage.Balance)
local N=require(game.ReplicatedStorage.Amount)
local Roll=require(script.Parent.HatchRoll)
local R=C.Rift
local Service={}
local rng=Random.new()

function Service.init(d)
    if not d.Rift then
        d.Rift={initial=math.min(3,d.Rescues or 0),used=false,progress=0,caps={},items={},serial=0,boostEnd=0}
    end
    local r=d.Rift
    -- Older profiles can be at 8/10 or 9/10. Bank the capsule once and retain the excess.
    if r.used and r.progress>=R.deliveries then
        local key=tostring(C.highest(d.Speed))
        r.caps[key]=(r.caps[key] or 0)+math.floor(r.progress/R.deliveries)
        r.progress%=R.deliveries
    end
    return r
end

function Service.unlock(d)
    local r=d.Rift
    if not r.used and not r.freeZone and r.initial==3 and d.Tutorial>#C.Tutorial.steps then
        r.freeZone=C.highest(d.Speed)
        return true
    end
    return false
end

function Service.deliver(d,info)
    if not info or info.credited or info.testSpawn then return end
    info.credited=true
    local r=d.Rift
    if not r.used then
        r.initial=math.min(3,r.initial+1)
    elseif info.zone==C.highest(d.Speed) then
        r.progress+=1
        if r.progress>=R.deliveries then
            local key=tostring(info.zone)
            r.caps[key]=(r.caps[key] or 0)+1
            r.progress-=R.deliveries
            return true
        end
    end
end

function Service.ticket(n)
    assert(n>=1 and n<=C.RiftTickets and n%1==0)
    for _,row in C.RiftPool do
        if n<=row.limit then return row end
    end
end

function Service.open(d,serial,zone,now,random)
    local r=d.Rift
    if r.serial~=serial then return nil,"Your inventory changed. Try again." end
    if not zone or zone~=R.nextZone(r) then return nil,"No capsule ready." end
    if not r.used and (r.initial<3 or d.Tutorial<=#C.Tutorial.steps) then return nil,"Finish the tutorial first." end
    if #d.Bag>=C.BagLimit then return nil,"Make room in your pack first." end
    local dice=random or rng
    local row=Service.ticket(dice:NextInteger(1,C.RiftTickets))
    local id=row.id
    local result={kind=row.kind,id=id,zone=zone,odds=R.odds(row)}
    if row.kind=="pet" then
        local size=Roll.size(dice,1,2,zone)
        local a={id,1,size,false,"rift",false,false,row.weight/C.RiftTickets,zone}
        local key=tostring(id)
        result.rate=C.rate(a)
        result.size=size
        result.new=not d.Found[key]
        table.insert(d.Bag,a)
        if result.new then
            d.DiscoveryOrder=d.DiscoveryOrder or {}
            d.DiscoveryOrder[key]=d.Rescues+r.serial+1
            d.EventOrigins[key]=zone
            d.Found[key]=true
        end
        d.Variants["a"..id.."m1"]=true
    elseif row.kind=="item" then
        local key=tostring(id)
        r.items[key]=(r.items[key] or 0)+1
    else
        r.boostEnd=math.max(now,r.boostEnd)+R.seconds
    end
    if r.used then
        local key=tostring(zone)
        r.caps[key]-=1
        if r.caps[key]==0 then r.caps[key]=nil end
    else
        r.used=true
    end
    r.serial+=1
    r.last=result
    return result
end

function Service.target(d,serial,request)
    local r=d.Rift
    if serial~=r.serial or type(request)~="table" then return end
    local id,index=request.mutation,request.index
    if type(id)~="number" or id%1~=0 or id<=1 or not C.Mutations[id] then return end
    if id~=R.mutation and C.Mutations[id][4]==0 then return end
    if type(index)~="number" or index%1~=0 or type(request.owned)~="boolean" then return end
    local key=tostring(id)
    local a=(request.owned and d.Animals or d.Bag)[index]
    if not a or not R.canApply(C.Animals[a[1]]) or a[2]==id or (r.items[key] or 0)<1 then return end
    if a[1]~=request.species or a[2]~=request.before or a[3]~=request.size then return end
    return a
end

function Service.apply(d,serial,request)
    local a=Service.target(d,serial,request)
    if not a then return end
    local id,r=request.mutation,d.Rift
    local key=tostring(id)
    a[2]=id
    d.Variants["a"..a[1].."m"..id]=true
    r.items[key]-=1
    if r.items[key]==0 then r.items[key]=nil end
    r.serial+=1
    return a
end

-- Slot 9 is immutable. Give slot 10 to the equipped dragon with the largest income gain.
local function rates(a,zone)
    if a[1]~=R.dragon then return C.rate(a) end
    local copy=table.clone(a)
    copy[10]=nil
    local fixed=C.rate(copy)
    copy[10]=zone
    return fixed,C.rate(copy)
end
function Service.scale(d)
    local active,gain,zone=nil,"0",C.highest(d.Speed)
    for _,list in {d.Animals,d.Bag} do
        for _,a in list do
            if a[1]~=R.dragon then continue end
            a[10]=nil
            if list==d.Animals then
                local fixed,scaled=rates(a,zone)
                local delta=N.sub(scaled,fixed)
                if not active or N.less(gain,delta) then active,gain=a,delta end
            end
        end
    end
    if active then active[10]=zone end
end

-- Start with the best fixed rates. At most one boosted dragon can displace the last slot.
function Service.best(d,slots)
    local all,zone={},C.highest(d.Speed)
    for _,list in {d.Animals,d.Bag} do
        for _,a in list do
            local rate,scaled=rates(a,zone)
            table.insert(all,{a=a,rate=rate,scaled=scaled,order=#all+1})
        end
    end
    table.sort(all,function(x,y)
        if x.rate==y.rate then return x.order<y.order end
        return N.less(y.rate,x.rate)
    end)
    local chosen,gain,extra={},"0",nil
    for i,row in all do
        if i<=slots then chosen[row.a]=true end
        if row.scaled then
            local cost=all[math.min(i,slots)].rate
            if N.less(N.add(cost,gain),row.scaled) then
                gain=N.sub(row.scaled,cost)
                extra=i>slots and row.a or nil
            end
        end
    end
    if extra then chosen[all[slots].a]=nil chosen[extra]=true end
    return chosen
end

function Service.income(d,event,now)
    local sum="0"
    for _,a in d.Animals do sum=N.add(sum,C.rate(a)) end
    return N.scale(sum,math.max(event or 1,d.Rift.boostEnd>now and C.GoldenIncome or 1))
end
return Service
