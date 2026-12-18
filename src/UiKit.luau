-- Shared UI style (playtest stage 3): glossy candy buttons with a darker bottom lip,
-- navy pills with a soft inner edge, framed panels over a dark patterned field,
-- animated rarity shimmer and counting numbers. Interface builds everything from here.
local TS=game:GetService("TweenService")
local Run=game:GetService("RunService")
local hex=Color3.fromHex
local K={}
K.font=Enum.Font.FredokaOne
K.ink=hex("1c1730")
K.navy=hex("26304f")
K.navyEdge=hex("4a5a8c")
K.slot=hex("2b2638")
K.slotEdge=hex("4b4560")
K.active=hex("9fe26f")
K.lilac=hex("b7a8ec")
K.close=hex("ee4a5c")
K.white=hex("ffffff")
-- Panel accent per screen; the content field is the accent pushed toward ink.
K.accents={Index="b77cff",Shop="ffa53a",Trails="45b8ff",Ranch="6fd36a",Pack="6fd36a",Runes="c46bff",Premium="ffc23a"}
local function create(class,parent,props)
    local v=Instance.new(class)
    for k,value in props do v[k]=value end
    v.Parent=parent
    return v
end
K.create=create
function K.corner(obj,radius)
    return create("UICorner",obj,{CornerRadius=UDim.new(0,radius or 12)})
end
function K.stroke(obj,color,thickness)
    return create("UIStroke",obj,{Color=color or K.ink,Thickness=thickness or 3,ApplyStrokeMode=Enum.ApplyStrokeMode.Border})
end
-- Multiplies BackgroundColor3, so runtime colour changes keep the gloss and the lip.
function K.gloss(obj)
    return create("UIGradient",obj,{Rotation=90,Color=ColorSequence.new({
        ColorSequenceKeypoint.new(0,hex("ffffff")),ColorSequenceKeypoint.new(.5,hex("f2f2f2")),
        ColorSequenceKeypoint.new(.79,hex("dedede")),ColorSequenceKeypoint.new(.81,hex("a3a3a3")),
        ColorSequenceKeypoint.new(1,hex("8f8f8f"))})})
end
function K.text(parent,props)
    local t=create("TextLabel",parent,{BackgroundTransparency=1,Font=K.font,TextScaled=true,TextColor3=K.white})
    for k,v in props do t[k]=v end
    create("UIStroke",t,{Thickness=props.stroke or 2.2,Color=K.ink})
    return t
end
-- Dots/diamond texture over a field. Uses the existing tiled Studs icon.
function K.pattern(frame,image,transparency,tile)
    local img=create("ImageLabel",frame,{Name="Pattern",BackgroundTransparency=1,Image=image or "",
        ImageTransparency=transparency or .86,ScaleType=Enum.ScaleType.Tile,TileSize=UDim2.fromOffset(tile or 34,tile or 34),
        Size=UDim2.fromScale(1,1),ZIndex=frame.ZIndex})
    K.corner(img,14)
    return img
end
-- Navy pill: outer ink ring plus a lighter inner edge, like the reference tab bars.
function K.pill(parent,position,size,color)
    local outer=create("Frame",parent,{Position=position,Size=size,BackgroundColor3=K.ink,BorderSizePixel=0})
    K.corner(outer,999)
    local inner=create("Frame",outer,{Name="Inner",Position=UDim2.fromOffset(3,3),Size=UDim2.new(1,-6,1,-6),
        BackgroundColor3=color or K.navy,BorderSizePixel=0})
    K.corner(inner,999)
    create("UIStroke",inner,{Color=K.navyEdge,Thickness=2,Transparency=.2})
    return outer,inner
end
-- Moving white band for Rare+ surfaces. One RenderStepped loop drives every band.
local bands=setmetatable({},{__mode="k"})
function K.shimmer(frame,strength,speed)
    local sheen=create("Frame",frame,{Name="Shimmer",BackgroundColor3=K.white,BorderSizePixel=0,
        Size=UDim2.fromScale(1,1),ZIndex=frame.ZIndex+1,Active=false})
    local radius=frame:FindFirstChildOfClass("UICorner")
    if radius then K.corner(sheen,radius.CornerRadius.Offset) end
    local a=1-(strength or .45)
    local g=create("UIGradient",sheen,{Rotation=20,Transparency=NumberSequence.new({
        NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.4,1),NumberSequenceKeypoint.new(.5,a),
        NumberSequenceKeypoint.new(.6,1),NumberSequenceKeypoint.new(1,1)})})
    bands[g]={speed=speed or .45,phase=math.random()}
    return sheen
end
-- Rainbow hue drift for the top tiers (Mythic, Rainbow mutation).
local hues=setmetatable({},{__mode="k"})
function K.rainbow(gradient)
    hues[gradient]=true
end
Run.RenderStepped:Connect(function()
    local t=os.clock()
    for g,b in bands do
        if g.Parent then g.Offset=Vector2.new(((t*b.speed+b.phase)%1.6)*2-1.6,0) end
    end
    for g in hues do
        if g.Parent then
            local h=(t*.12)%1
            g.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,Color3.fromHSV(h,.55,1)),
                ColorSequenceKeypoint.new(.5,Color3.fromHSV((h+.15)%1,.55,1)),ColorSequenceKeypoint.new(1,Color3.fromHSV((h+.3)%1,.55,1))})
        end
    end
end)
-- Number that counts toward its target. format(value) renders a plain number.
function K.counter(label,format,onRaise)
    local value=create("NumberValue",label,{Name="Count"})
    local pop=label:FindFirstChildOfClass("UIScale") or create("UIScale",label,{})
    local last
    value.Changed:Connect(function(v) label.Text=format(v) end)
    return function(target)
        local n=tonumber(target)
        if not n or n>=1e15 or not last then
            value.Value=n or 0
            label.Text=format(target)
            last=n
            return
        end
        local rise=n-last
        last=n
        if rise==0 then return end
        TS:Create(value,TweenInfo.new(math.clamp(.25+math.log10(math.abs(rise)+1)*.05,.25,.6),Enum.EasingStyle.Quad),{Value=n}):Play()
        if rise>0 then
            pop.Scale=1.12
            TS:Create(pop,TweenInfo.new(.22,Enum.EasingStyle.Back),{Scale=1}):Play()
            if onRaise then onRaise(rise) end
        end
    end
end
return K
