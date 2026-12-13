local R=game.ReplicatedStorage
local C=require(R.Balance)
local N=require(R.Amount)
local Style={}
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local palette={"e99541","70cc48","27ceee","a477ff","ff61a3","ffca28","58ffe5"}
function Style.position(pen,i)
    return pen.Lawn.Position+V(-12+(i-1)%3*8,.37,math.floor((i-1)/3)*6-7.5)
end
function Style.apply(pen,tier,mill,trail)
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
    for i=1,C.RanchSlots[tier] do
        local pos=Style.position(pen,i)
        local cf=CF(pos-V(0,.1,0))*CFrame.Angles(0,0,math.pi/2)
        trim("Socket",V(.15,5.4,5.4),cf,color).Shape=Enum.PartType.Cylinder
        trim("Pad",V(.16,4.85,4.85),cf+V(0,.025,0),hex("fff4d8")).Shape=Enum.PartType.Cylinder
    end
    local entry=pen.Gate.Position
    for side=-1,1,2 do
        for j=1,tier-1 do
            local x=side*16
            local post=trim("Lantern",V(1.13,.91,1.13),CF(entry+V(x,4.2,2+j*3.3)),color)
            post.Material=Enum.Material.Neon
        end
        if tier>=2 then
            local bush=R.Library["Low Poly bush"]:Clone()
            bush:ScaleTo(2.4/bush:GetExtentsSize().Y)
            bush:PivotTo(CF(entry+V(side*7,1,-4)))
            bush.Parent=decoration
        end
    end
    if tier>=3 then
        trim("Arch",V(13,1.1,2),CF(entry+V(0,6.65,-2.4)),color)
        trim("Crest",V(2,2,2.1),CF(entry+V(0,6.8,-2.4))*CFrame.Angles(0,0,.785),hex("ffdf58")).Material=Enum.Material.Neon
    end
    for _,v in pen:GetChildren() do
        if v.Name=="fence1" then
            for _,p in v:GetChildren() do
                p.Color=tier==1 and hex("c67b37") or color
                p.Material=tier>=5 and Enum.Material.Metal or Enum.Material.Wood
            end
        elseif v.Name=="Trim" or v.Name=="Cap" or v.Name=="Gate" then v.Color=color end
    end
    local machine=hex(palette[(mill-1)%#palette+1])
    for _,part in pen.Mill:GetChildren() do
        if part.Name=="Part" then part.Color=machine
        elseif part.Name=="Stripe" then part.Color=machine:Lerp(Color3.new(1,1,1),.45) end
    end
    for i=1,mill do
        local cf=CF(pen.Mill.Belt.Position+V(-2.28+(i-1)*.41,1,-4))
        trim("Power",V(.29,.34,.68),cf,machine).Material=Enum.Material.Neon
    end
    pen.Training.Sign.Title.Text="Lv. "..mill.."   +"..N.fmt(C.training(mill,trail or 0)).." Speed"
    if pen:FindFirstChild("Decor") then pen.Decor:Destroy() end
    decoration.Parent=pen
end
return Style