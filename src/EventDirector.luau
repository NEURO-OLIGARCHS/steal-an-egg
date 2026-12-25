-- Server side of the shared timetable. Turns ordinary deposits into special stones and back, on the
-- same instances, so sites, refills and streaming never stop during an event.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local Clock=require(R.Content.EventClock)
local skins=require(R.Content.EggSkins)
local rng=Random.new()
local LINGER=25
return function(world,signal,changed)
    local D={}
    local live={}
    local zones={}
    local current
    local function full(m)
        return m:GetAttribute("HP")==(m:GetAttribute("MaxHP") or C.eggHP(m:GetAttribute("Kind"),m:GetAttribute("EggSize")))
    end
    local function caption(m,text)
        local marker=m:FindFirstChild("Marker")
        local title=marker and marker.Info:FindFirstChild("Title")
        if not title then return end
        if text and not m:GetAttribute("Caption") then m:SetAttribute("Caption",title.Text) end
        title.Text=text or m:GetAttribute("Caption") or title.Text
    end
    function D.mark(m,key)
        m:SetAttribute("Special",key)
        local skin=skins[key=="anomaly" and key..m:GetAttribute("Zone") or key]
        caption(m,skin and skin.label or "Special Stone")
    end
    local function clear(m)
        live[m]=nil
        if m.Parent and m:GetAttribute("Special") then
            m:SetAttribute("Special",nil)
            caption(m)
        end
    end
    local function candidate(zone)
        local list={}
        for _,m in world.Fossils:GetChildren() do
            if m:GetAttribute("Zone")==zone and not m:GetAttribute("Special") and not m:GetAttribute("Starter")
                and not m:GetAttribute("EventEgg") and not m:GetAttribute("Claimed") and full(m) then table.insert(list,m) end
        end
        return #list>0 and list[rng:NextInteger(1,#list)] or nil
    end
    local function begin(event,now)
        table.clear(zones)
        local row=C.Special[C.EventStone[event.id]]
        if not row then return end
        for zone in C.Zones do
            zones[zone]={count=0,open=0,at=now+rng:NextNumber(.2,2.5)}
        end
    end
    local function finish(now)
        for m,info in live do
            if not m.Parent then live[m]=nil
            elseif full(m) then clear(m)
            else info.till=now+LINGER end
        end
        table.clear(zones)
    end
    -- Seasonal decor leaves the world when its season is off. Players keep everything they earned.
    local hub=world:FindFirstChild("Hub")
    local decor=hub and hub:FindFirstChild("Christmas")
    local function season(now)
        if not decor then return end
        local parent=Clock.season("christmas",now) and hub or game.ServerStorage
        if decor.Parent~=parent then decor.Parent=parent end
    end
    function D.step(now)
        season(now)
        local event=Clock.active(now)
        local key=event and event.id..event.starts
        if key~=(current and current.id..current.starts) then
            if current then finish(now) end
            current=event
            D.id=event and event.id
            D.income=D.id=="golden" and C.GoldenIncome or 1
            if event then begin(event,now) end
            changed(D.id)
        end
        for m,info in live do
            if not m.Parent then
                live[m]=nil
                if zones[info.zone] then zones[info.zone].open-=1 end
            elseif info.till and now>=info.till then clear(m) end
        end
        if not event then return end
        local stone=C.EventStone[event.id]
        local row=C.Special[stone]
        if not row or event.ends-now<4 then return end
        local falling
        for zone,z in zones do
            if z.open>=row.live or z.count>=row.total or now<z.at then continue end
            local m=candidate(zone)
            if not m then z.at=now+2 continue end
            z.count+=1
            z.open+=1
            -- The opening wave arrives quickly, replacements at a steady pace.
            z.at=now+(z.count<row.live and rng:NextNumber(1,3) or rng:NextNumber(.7,1.3)*row.refill)
            local info={zone=zone}
            live[m]=info
            if stone=="meteor" then
                -- Reserve the target, warn every client, then convert at the moment of impact.
                m:SetAttribute("Claimed",true)
                local land=now+2.4
                falling=falling or {}
                table.insert(falling,{pos=m:GetPivot().Position,land=land,zone=zone})
                task.delay(land-now,function()
                    if not m.Parent then return end
                    m:SetAttribute("Claimed",nil)
                    if D.id=="meteor" then D.mark(m,stone) else live[m]=nil end
                end)
            else
                D.mark(m,stone)
            end
        end
        if falling then signal:FireAllClients("Meteor",falling) end
    end
    D.income=1
    return D
end
