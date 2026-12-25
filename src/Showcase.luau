-- The stand beside each ranch gate. Shows the rarest animal its owner ever secured at one fixed size.
local R=game.ReplicatedStorage
local C=require(R.Balance)
local N=require(R.Amount)
local S=require(R.Specimens)
local Models=require(R.Content.Models)
local hex=Color3.fromHex
local HEIGHT,WIDTH=4.6,4.9
local Showcase={}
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
    -- Wide animals shrink further, so wings and tails stay inside the frame.
    local height=HEIGHT*math.min(1,WIDTH/(2*HEIGHT*(spec[6] or .5)))
    local stage=m:GetAttribute("Stage")
    local pet=S.creature(spec[1],stage.Position,height)
    pet.Name="Exhibit"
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
    gui.Odds.Text="1 in "..N.fmt(math.max(1,math.floor(info.odds)))
end
return Showcase
