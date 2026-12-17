local R=game.ReplicatedStorage
local C=require(R.Balance)
local N=require(R.Amount)
local Style={}
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local palette={"e99541","70cc48","27ceee","a477ff","ff61a3","ffca28","58ffe5"}
function Style.radius(a)
    local pet=C.Animals[a[1]]
    local rarity=pet[4]
    local visual=(pet[6] or 0)*(3.2+rarity*.28)
    return math.max(1.87+rarity*.16,visual)*C.footprint(a[3])
end
function Style.fits(list,x,z,skip,a)
    local r=Style.radius(a or list[skip])
    if math.abs(x)+r>C.RanchBounds.X or math.abs(z)+r>C.RanchBounds.Y then return false end
    for i,b in list do
        if i~=skip and b[6] and b[7] and (b[6]-x)^2+(b[7]-z)^2<(r+Style.radius(b)+.35)^2 then return false end
    end
    return true
end
-- Only automatic placement searches for clearance. Chosen homes may overlap.
local function find(list,a,skip)
    for _,step in {12,3} do
        for z=-18,18,step do
            for x=-24,24,step do
                if Style.fits(list,x,z,skip,a) then return x,z end
            end
        end
    end
end
function Style.position(pen,list,i)
    local a=list[i]
    local lawn=pen.Lawn
    if not Style.point(lawn,a[6],a[7]) then
        local x,z=find(list,a,i)
        -- A full ranch of giant pets can exhaust the no-overlap search.
        a[6],a[7]=x or ((i-1)%4-1.5)*12,z or (math.floor((i-1)/4)-1)*12
    end
    return lawn.Position+V(a[6],.29,a[7])
end
function Style.aim(lawn,root)
    local d=root.Position-lawn.Position
    local offset=root.CFrame.LookVector*4.5
    local x=math.clamp(d.X+offset.X,-lawn.Size.X/2,lawn.Size.X/2)
    local z=math.clamp(d.Z+offset.Z,-lawn.Size.Z/2,lawn.Size.Z/2)
    if math.abs(d.X)>32.5 or math.abs(d.Z)>26.5 or math.abs(d.Y)>11 then return x,z,false end
    return x,z,true
end
function Style.point(lawn,x,z)
    return type(x)=="number" and type(z)=="number" and math.abs(x)<=lawn.Size.X/2 and math.abs(z)<=lawn.Size.Z/2
end
function Style.sample(m,now)
    local dest=m:GetAttribute("To")
    if not dest then return m:GetAttribute("Home") or m:GetPivot().Position,0 end
    local t=math.clamp((now-m:GetAttribute("Depart"))/m:GetAttribute("Span"),0,1)
    return m:GetAttribute("From"):Lerp(dest,t*t*(3-2*t)),4*t*(1-t)
end
function Style.apply(pen,tier,mill,trail)
    pen.RanchBoard:SetAttribute("Level",tier)
    pen.MillBoard:SetAttribute("Level",mill)
    local color=hex(palette[tier])
    local decoration=Instance.new("Model")
    decoration.Name="Decor"
    local function trim(name,size,cf,tint)
        local p=Instance.new("Part")
        p.Anchored=true
        p.CanCollide=false
        p.CanTouch=false
        p.CanQuery=false
        p.Name=name
        p.Size=size
        p.CFrame=cf
        p.Color=tint
        p.TopSurface=Enum.SurfaceType.Studs
        p.Parent=decoration
        return p
    end
    local entry=pen.Gate.Position
    for side=-1,1,2 do
        for j=1,tier-1 do
            local x=side*32
            local post=trim("Lantern",V(1.13,.91,1.13),CF(entry+V(x,3.6,j*7)),color)
            post.Material=Enum.Material.Neon
        end
        if tier>=2 then
            local bush=R.Library["Low Poly bush"]:Clone()
            bush:ScaleTo(2.4/bush:GetExtentsSize().Y)
            bush:PivotTo(CF(entry+V(side*10,1,-3)))
            bush.Parent=decoration
        end
    end
    for _,v in pen:GetChildren() do
        if v.Name=="Rail" then v.Color=tier==1 and hex("a45730") or color v.Material=tier>=5 and Enum.Material.Metal or Enum.Material.Wood
        elseif v.Name=="fence1" then
            for _,p in v:GetChildren() do
                p.Color=tier==1 and hex("c67b37") or color
                p.Material=tier>=5 and Enum.Material.Metal or Enum.Material.Wood
            end
        elseif v.Name=="Trim" or v.Name=="Cap" or v.Name=="Gate" then v.Color=color end
    end
    local machine=hex(mill==1 and "43ef53" or palette[(mill-1)%#palette+1])
    for _,part in pen.Mill:GetChildren() do
        if part.Name=="Part" then part.Color=machine
        elseif part.Name=="Stripe" then part.Color=machine:Lerp(hex("19ba32"),.36) end
    end
    for i=1,mill do
        local cf=CF(pen.Mill.Belt.Position+V(-2.28+(i-1)*.41,4.28,-3.75))
        trim("Power",V(.29,.34,.68),cf,machine).Material=Enum.Material.Neon
    end
    pen.Training.Sign.Title.Text="Lv. "..mill.."   +"..N.fmt(C.training(mill,trail or 0)).." Speed"
    if pen:FindFirstChild("Decor") then pen.Decor:Destroy() end
    decoration.Parent=pen
end
-- Identical footprint for local prediction and authoritative training.
function Style.beltContact(belt,root,h)
    local offset=belt.CFrame:PointToObjectSpace(root.Position)
    local half=belt.Size*.5
    local inside=math.abs(offset.X)<=half.X and math.abs(offset.Z)<=half.Z
    local hip=h.RigType==Enum.HumanoidRigType.R6 and 2 or h.HipHeight
    local gap=offset.Y-half.Y-root.Size.Y*.5-hip
    -- A step up the lip can have substantial vertical velocity without a jump.
    return inside and gap>=-1.55 and gap<=.62 and not h.Sit
        and not h.Jump and h:GetState()~=Enum.HumanoidStateType.Jumping
        and root.AssemblyLinearVelocity.Y>=-12
end
return Style
