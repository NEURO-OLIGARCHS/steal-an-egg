-- The stand beside each ranch gate. Shows the rarest animal its owner ever secured at one fixed size.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local N=require(R.Amount)
local S=require(R.Specimens)
local Models=require(R.Content.Models)
local hex=Color3.fromHex
local HEIGHT,WIDTH=8.6,13.2
local Showcase={}
-- Acquisition class is a display preference only. Keep the recorded odds intact.
local Roll=require(script.Parent.HatchRoll)
local function priority(id)
    local tier=C.Animals[id][4]
    if C.Rift.pets[id] or tier==C.SecretTier then return 3 end
    if tier==C.GuardianTier or tier==C.EventTier then return 2 end
    return 1
end
function Showcase.consider(d,a)
    local old=d.Best
    local rank=priority(a[1])
    local previous=old and priority(old.a[1]) or 0
    if previous>rank then return false end
    local odds=math.floor(Roll.oddsOf(a))
    if previous==rank and old.odds>=odds then return false end
    d.Best={odds=odds,a={a[1],a[2],a[3] or 2}}
    return true
end
function Showcase.restore(d)
    -- Historical winners remain valid after selling. Only repair older lower-class records.
    local previous=d.Best and priority(d.Best.a[1]) or 0
    if previous==3 then return end
    for _,list in {d.Animals,d.Bag} do
        for _,a in list do
            if priority(a[1])>previous then Showcase.consider(d,a) end
        end
    end
    -- A sold exclusive can still be identified by its Index entry. Never invent a rare trait.
    for id,pet in C.Rift.pets do
        if d.Found[tostring(id)] then Showcase.consider(d,{id,1,2,[8]=pet.odds/100}) end
    end
    local anomaly=C.Special.anomaly
    for zone=1,#C.Zones do
        local id=127+zone
        if d.Found[tostring(id)] then
            local share=zone==#C.Zones and anomaly.rarest or anomaly.share
            Showcase.consider(d,{id,1,2,[8]=share*anomaly.spawn})
        end
    end
end
local function stand(pen) return pen:FindFirstChild("Showcase") end
function Showcase.clear(pen)
    local m=stand(pen)
    if not m then return end
    if m:FindFirstChild("Exhibit") then m.Exhibit:Destroy() end
    local gui=m.Plate:FindFirstChildOfClass("SurfaceGui")
    gui.Title.Text=""
    gui.Tier.Text=""
    gui.Odds.Text=""
end
-- info: id, variant, title, tier, odds (1 in N).
function Showcase.set(pen,info)
    Showcase.clear(pen)
    local m=stand(pen)
    if not m then return end
    local spec=C.Animals[info.id]
    -- Limit the turning diameter for wide silhouettes.
    local height=HEIGHT*math.min(1,WIDTH/(2*HEIGHT*(spec[6] or .5)))
    local stage=m:GetAttribute("Stage")
    local pet=S.creature(spec[1],stage.Position,height)
    pet.Name="Exhibit"
    for _,part in pet:GetDescendants() do
        if part:IsA("BasePart") then
            part.CanCollide=false
            part.CanTouch=false
            part.CanQuery=false
        end
    end
    pet:SetAttribute("Animal",info.id)
    if info.variant>1 then
        pet:SetAttribute("Mutation",info.variant)
        for _,part in pet:GetDescendants() do
            if part:IsA("BasePart") then Models.finish(part,info.variant) end
        end
    end
    pet:PivotTo(CFrame.new(pet:GetPivot().Position)*stage.Rotation)
    pet.Parent=m
    local gui=m.Plate:FindFirstChildOfClass("SurfaceGui")
    local mutation=C.Mutations[info.variant][1]
    gui.Title.Text=(mutation~="" and mutation.." " or "")..info.title
    gui.Tier.Text=C.Tiers[info.tier]
    gui.Tier.TextColor3=hex(C.Colors[info.tier])
    gui.Odds.Text=C.Rift.pets[info.id] and (C.Rift.pets[info.id].odds.."%") or "1 in "..N.fmt(math.max(1,math.floor(info.odds)))
end
return Showcase
