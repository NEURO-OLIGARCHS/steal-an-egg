local R=game.ReplicatedStorage
local C=require(R.Balance)
local N=require(R.Amount)
local Style={}
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local palette={"e99541","70cc48","27ceee","a477ff","ff61a3","ffca28","58ffe5"}
function Style.radius(a)
    local pet=C.Animals[a[1]]
    local rarity=C.petGrade(pet[4])
    local visual=(pet[6] or 0)*(3.2+rarity*.28)
    return math.max(1.87+rarity*.16,visual)*C.footprint(a[3],a[1])*C.PetScale
end
-- Placement and roaming spacing ignore the size trait (developer request): big pets may overlap their
-- neighbours instead of finding no room. Style.radius stays the visual footprint.
function Style.spacing(a)
    local pet=C.Animals[a[1]]
    local rarity=C.petGrade(pet[4])
    local visual=(pet[6] or 0)*(3.2+rarity*.28)
    return math.min(4.5,math.max(1.87+rarity*.16,visual)*C.PetScale)
end
function Style.fits(list,x,z,skip,a)
    local r=Style.spacing(a or list[skip])
    if math.abs(x)+r>C.RanchBounds.X or math.abs(z)+r>C.RanchBounds.Y then return false end
    for i,b in list do
        if i~=skip and b[6] and b[7] and (b[6]-x)^2+(b[7]-z)^2<(r+Style.spacing(b)+.35)^2 then return false end
    end
    return true
end
function Style.find(list,a,skip)
    if a[6] and a[7] and Style.fits(list,a[6],a[7],skip,a) then return a[6],a[7] end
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
    local x,z=Style.find(list,a,i)
    if not x then
        -- A crowded saved layout must never stop the ranch from loading. Overlap instead.
        x=math.clamp(a[6] or 0,-C.RanchBounds.X+4.5,C.RanchBounds.X-4.5)
        z=math.clamp(a[7] or 0,-C.RanchBounds.Y+4.5,C.RanchBounds.Y-4.5)
    end
    a[6],a[7]=x,z
    return pen.Lawn.Position+V(x,.29,z)
end
local function snap(list,x,z,a)
    if Style.fits(list,x,z,nil,a) then return x,z,true end
    for dist=1,3 do
        for i=0,11 do
            local angle=i*math.pi/6
            local u,v=x+math.round(2*dist*math.cos(angle))/2,z+math.round(2*dist*math.sin(angle))/2
            if Style.fits(list,u,v,nil,a) then return u,v,true end
        end
    end
    return x,z,false
end
local function limit(n,b,r) return math.clamp(math.round(n*2)/2,-math.floor((b-r)*2)/2,math.floor((b-r)*2)/2) end
function Style.aim(pen,root,list,a)
    local d=root.Position-pen.Lawn.Position
    local offset=root.CFrame.LookVector*4.5
    local r=Style.spacing(a)
    local x,z=limit(d.X+offset.X,C.RanchBounds.X,r),limit(d.Z+offset.Z,C.RanchBounds.Y,r)
    if math.abs(d.X)>32.5 or math.abs(d.Z)>26.5 or math.abs(d.Y)>11 then return x,z,false end
    return snap(list,x,z,a)
end
-- Cursor placement: x and z are lawn offsets chosen by mouse or touch.
-- The player must stand near their own ranch; the spot must lie on the lawn.
Style.CursorReach=58
function Style.point(pen,root,list,a,px,pz)
    if type(px)~="number" or type(pz)~="number" or px~=px or pz~=pz then return 0,0,false end
    local r=Style.spacing(a)
    local inside=math.abs(px)<=C.RanchBounds.X+2 and math.abs(pz)<=C.RanchBounds.Y+2
    local x,z=limit(px,C.RanchBounds.X,r),limit(pz,C.RanchBounds.Y,r)
    local d=root.Position-pen.Lawn.Position
    if not inside or (d*Vector3.new(1,0,1)).Magnitude>Style.CursorReach or math.abs(d.Y)>14 then return x,z,false end
    return snap(list,x,z,a)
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
    -- Playtest stage 6: themed treadmill models (ServerStorage.Treadmills, one per theme, ordered by tier)
    -- replace the procedural machine. The procedural Belt stays as the invisible authoritative contact
    -- zone and is lowered so its top matches the model's tread.
    -- Level 0: the newcomer has not bought a treadmill yet. Nothing stands on its spot.
    local skins=mill>0 and game:GetService("ServerStorage"):FindFirstChild("Treadmills")
    local count=skins and #skins:GetChildren() or 0
    local skin=count>0 and skins:FindFirstChild(tostring(math.clamp(math.ceil(mill*count/#C.Economy),1,count)))
    local belt=pen.Mill.Belt
    if skin then
        for _,part in pen.Mill:GetDescendants() do
            if part:IsA("BasePart") then
                part.Transparency=1
                part.CanCollide=part==belt
            end
        end
        local foot=pen.Mill.Foot
        local ground=foot.Position.Y-foot.Size.Y/2
        belt.CFrame=belt.CFrame.Rotation+V(belt.Position.X,ground+skin:GetAttribute("TreadHeight")-belt.Size.Y/2,belt.Position.Z)
        local model=skin:Clone()
        model.Name="Treadmill"
        model:PivotTo(belt.CFrame*CF(0,belt.Size.Y/2,0))
        model.Parent=decoration
    elseif mill==0 then
        for _,part in pen.Mill:GetDescendants() do
            if part:IsA("BasePart") then
                part.Transparency=1
                part.CanCollide=false
            end
        end
    else
        local machine=hex(mill==1 and "43ef53" or palette[(mill-1)%#palette+1])
        for _,part in pen.Mill:GetChildren() do
            if part.Name=="Part" then part.Color=machine
            elseif part.Name=="Stripe" then part.Color=machine:Lerp(hex("19ba32"),.36) end
        end
        for i=1,mill do
            local cf=CF(belt.Position+V(-2.28+(i-1)*.41,4.28,-3.75))
            trim("Power",V(.29,.34,.68),cf,machine).Material=Enum.Material.Neon
        end
    end
    pen.Training.Sign.Title.Text=mill==0 and "" or "Lv. "..mill.."   +"..N.fmt(C.training(mill,trail or 0)).." Speed"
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
