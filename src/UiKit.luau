-- Shared UI style (playtest stage 3): glossy candy buttons with a darker bottom lip,
-- navy pills with a soft inner edge, framed panels over a dark patterned field,
-- animated rarity shimmer and counting numbers. Interface builds everything from here.
local TS=game:GetService("TweenService")
local Run=game:GetService("RunService")
local C=require(script.Parent.Balance)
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
-- World captions scale with the camera. Keep their outlines proportional to the glyphs.
K.captionFont=Font.new("rbxasset://fonts/families/Roboto.json",Enum.FontWeight.Bold)
K.difficultyFont=Font.new("rbxasset://fonts/families/Montserrat.json",Enum.FontWeight.Heavy,Enum.FontStyle.Italic)
function K.caption(t,weight,ink)
    t.FontFace=K.captionFont
    t.AutoLocalize=true
    t.TextScaled=true
    local stroke=t:FindFirstChildOfClass("UIStroke") or Instance.new("UIStroke",t)
    stroke.StrokeSizingMode=Enum.StrokeSizingMode.ScaledSize
    stroke.Thickness=weight or .105
    stroke.Color=ink or Color3.new()
    return t
end

-- Color emoji ignore text strokes. Give round faces the reference's rounded rim.
function K.face(label,emoji)
    label.Text=emoji
    label.AutoLocalize=false
    label.ZIndex=3
    local rim=label.Parent:FindFirstChild("Rim")
    if rim then rim:Destroy() end
    if not table.find({"😄","🙂","😐","😬","😤","😡","🤬"},emoji) then return end
    rim=create("Frame",label.Parent,{Name="Rim",AnchorPoint=Vector2.new(.5,.5),Position=UDim2.fromScale(.5,.27),
        Size=UDim2.fromScale(1,label.Size.Y.Scale*.86),BackgroundColor3=hex((emoji=="😡" or emoji=="🤬") and "fa5733" or "ffce38"),
        BorderSizePixel=0,ZIndex=1})
    create("UIAspectRatioConstraint",rim,{DominantAxis=Enum.DominantAxis.Height})
    create("UICorner",rim,{CornerRadius=UDim.new(.34,0)})
    local stroke=K.stroke(rim,hex("140e14"),.062)
    stroke.StrokeSizingMode=Enum.StrokeSizingMode.ScaledSize
end

-- Keep an icon or number separate from the translated phrase. TextBounds follows
-- automatic translation, including changes while the billboard is already visible.
function K.captionPair(left,right,split,gap,icon)
    local row=left.Parent
    left.AnchorPoint=Vector2.new(1,.5)
    right.AnchorPoint=Vector2.new(0,.5)
    left.TextXAlignment=Enum.TextXAlignment.Right
    right.TextXAlignment=Enum.TextXAlignment.Left
    left.Size=UDim2.fromScale(split,1)
    right.Size=UDim2.fromScale(1-split,1)
    local function center()
        local w=row.AbsoluteSize.X
        if w<=0 then return end
        local iconWidth=icon and row.AbsoluteSize.Y*1.16 or 0
        local x=.5+(iconWidth+left.TextBounds.X-right.TextBounds.X)/(2*w)
        local pad=row.AbsoluteSize.Y*gap/(2*w)
        left.Position=UDim2.fromScale(x-pad,.5)
        right.Position=UDim2.fromScale(x+pad,.5)
        if icon then icon.Position=UDim2.fromScale(x-pad-left.TextBounds.X/w-.06*iconWidth/w,.5) end
        local rim=row:FindFirstChild("Rim")
        if rim then rim.Position=UDim2.fromScale(x-pad-left.TextBounds.X/(2*w),.5) end
    end
    left:GetPropertyChangedSignal("TextBounds"):Connect(center)
    right:GetPropertyChangedSignal("TextBounds"):Connect(center)
    row:GetPropertyChangedSignal("AbsoluteSize"):Connect(center)
    center()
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
-- White sheen for actions and shop surfaces. Text uses a separate colour ramp.
-- Strong keys on purpose: a weak table drops the Instance wrapper and freezes the sweep.
-- The slow pass below forgets gradients that left the game.
local bands={}
function K.shimmer(frame,strength,speed)
    local sheen=create("Frame",frame,{Name="Shimmer",BackgroundColor3=K.white,BorderSizePixel=0,
        Size=UDim2.fromScale(1,1),ZIndex=frame.ZIndex+1,Active=false})
    local radius=frame:FindFirstChildOfClass("UICorner")
    if radius then K.corner(sheen,radius.CornerRadius.Offset) end
    local a=1-(strength or .45)
    local g=create("UIGradient",sheen,{Rotation=20,Transparency=NumberSequence.new({
        NumberSequenceKeypoint.new(0,1),NumberSequenceKeypoint.new(.4,1),NumberSequenceKeypoint.new(.5,a),
        NumberSequenceKeypoint.new(.6,1),NumberSequenceKeypoint.new(1,1)})})
    bands[g]={speed=speed or .45,phase=math.random(),born=os.clock()}
    return sheen
end
-- The two ends use the same tier tint so the sweep can wrap off the right edge.
-- Keep Divine red through the glint. Higher tiers get a wider spectrum within six stops.
local highlights={
    [6]={{.39,"ff6fa7"},{.5,"ffd6e5"},{.61,"ff6fa7"}},
    [7]={{.41,"ff393e"},{.5,"ffc5b0"},{.59,"ff393e"}},
    [8]={{.22,"9756ff"},{.41,"399aff"},{.5,"e0faff"},{.59,"438aff"}},
    [9]={{.19,"9154ff"},{.4,"ff66df"},{.5,"fff0ff"},{.6,"ce56ff"}},
    [10]={{.16,"ff5864"},{.39,"ffb938"},{.5,"ffffe6"},{.61,"ffe052"}},
    [11]={{.32,"698bff"},{.43,"64eaff"},{.5,"ffffff"},{.67,"e965ff"}},
    [12]={{.18,"ff61b8"},{.38,"ff8fc8"},{.5,"fffdf0"},{.76,"e781ff"}},
    [13]={{.12,"4aceff"},{.34,"a493ff"},{.5,"ffffff"},{.71,"6effee"}},
    [14]={{.18,"fffdeb"},{.36,"ffb649"},{.5,"ffffff"},{.75,"ffb637"}},
    [15]={{.17,"9f80ff"},{.36,"ff61b2"},{.5,"ffffff"},{.69,"fff066"}},
    -- Bonus classes: Event, Guardian, Secret.
    [16]={{.2,"ff9a62"},{.38,"ffe27a"},{.5,"ffffff"},{.7,"7dffb4"}},
    [17]={{.2,"9dff7a"},{.4,"ffe36a"},{.5,"fffbe6"},{.68,"37ffc4"}},
    [C.Rift.tier]={{.1,"9550ff"},{.24,"ed73ff"},{.39,"ad55ff"},{.47,"fcadff"},
        {.51,"ffffff"},{.56,"d8b8ff"},{.68,"894aff"},{.84,"f37aff"}},
    [18]={{.16,"ff3f6a"},{.36,"ff9bf0"},{.5,"ffffff"},{.68,"a34dff"}},
}
local ramps,rims={},{}
local flairs={}
-- Optional flair for egg captions and drill cards grows with rank: a coloured rim from
-- Astral, a slow breath from Singularity and twinkles from Ethereal, four of them on top.
local function flair(label,rank,host)
    local f={label=label,rank=rank,host=host,stars={},phase=rank*.61,born=os.clock()}
    if rank>=9 then
        local tint=hex(C.Colors[rank])
        if not rims[rank] then
            local h,sat=tint:ToHSV()
            local dark=rank==C.Rift.tier and hex("6806ab") or Color3.fromHSV(h,math.min(1,sat+.35),.36)
            local deep=Color3.fromHSV((h+.09)%1,math.min(1,sat+.35),.2)
            rims[rank]=ColorSequence.new({ColorSequenceKeypoint.new(0,deep),ColorSequenceKeypoint.new(.5,dark),ColorSequenceKeypoint.new(1,deep)})
        end
        local stroke=label:FindFirstChildOfClass("UIStroke")
        if stroke then
            stroke.Color=K.white
            f.rim=create("UIGradient",stroke,{Name="RarityRim",Color=rims[rank]})
        end
    end
    if rank>=11 and rank~=C.Rift.tier then f.pop=create("UIScale",label,{Name="RarityPop"}) end
    for i=1,rank==C.Rift.tier and 2 or rank>=15 and 4 or rank>=13 and 2 or 0 do
        f.stars[i]=create("ImageLabel",label,{Name="RarityStar",BackgroundTransparency=1,Image="rbxassetid://14960943986",
            AnchorPoint=Vector2.new(.5,.5),SizeConstraint=Enum.SizeConstraint.RelativeYY,
            Size=UDim2.fromScale(i>2 and .85 or 1.25,i>2 and .85 or 1.25),ImageColor3=hex(C.Colors[rank]),ZIndex=label.ZIndex})
    end
    local function place()
        local w=label.AbsoluteSize.X
        if w<=0 then return end
        local half=label.TextBounds.X/(2*w)
        local em=label.AbsoluteSize.Y/w
        for i,star in f.stars do
            local side=i%2==1 and -1 or 1
            star.Position=UDim2.fromScale(.5+side*(half+em*(i>2 and .88 or .48)),i>2 and .2 or .52)
        end
    end
    if #f.stars>0 then
        label:GetPropertyChangedSignal("TextBounds"):Connect(place)
        label:GetPropertyChangedSignal("AbsoluteSize"):Connect(place)
        place()
    end
    flairs[label]=f
end
function K.rarity(label,rank,extra)
    local host=label:FindFirstAncestorWhichIsA("BillboardGui")
    local sheen=label:FindFirstChild("RaritySheen")
    if label:GetAttribute("Rarity")==rank and (not highlights[rank] or sheen and bands[sheen] and (not extra or flairs[label])) then return label end
    label:SetAttribute("Rarity",rank)
    for _,v in label:GetDescendants() do
        if v.Name=="RaritySheen" or v.Name=="RarityRim" or v.Name=="RarityPop" or v.Name=="RarityStar" then v:Destroy() end
    end
    flairs[label]=nil
    local tint=hex(C.Colors[rank])
    local stroke=label:FindFirstChildOfClass("UIStroke")
    if stroke then stroke.Color=hex("100d19") end
    if not highlights[rank] then
        label.TextColor3=tint
        return label
    end
    if not ramps[rank] then
        local points={ColorSequenceKeypoint.new(0,tint)}
        for _,k in highlights[rank] do table.insert(points,ColorSequenceKeypoint.new(k[1],hex(k[2]))) end
        table.insert(points,ColorSequenceKeypoint.new(1,tint))
        ramps[rank]=ColorSequence.new(points)
    end
    -- UIGradient multiplies the font colour. The outline stays dark throughout.
    label.TextColor3=K.white
    local g=create("UIGradient",label,{Name="RaritySheen",Rotation=10,Color=ramps[rank]})
    bands[g]={rank=rank,speed=.34+.02*(rank-6),phase=rank*.13,host=host,born=os.clock()}
    if rank==C.Rift.tier then
        g.Rotation=-16
        if stroke then
            stroke.Color=hex("270548")
            stroke.Thickness=2.7
        end
    end
    if extra then flair(label,rank,host) end
    return label
end
-- Rainbow hue drift for the Rainbow mutation.
local hues={}
function K.rainbow(gradient)
    hues[gradient]={born=os.clock()}
end
local reduced=false
function K.setReduced(low)
    reduced=low
    if low then
        for g,b in bands do
            if g.Parent then g.Offset=b.rank and Vector2.zero or Vector2.new(-1.6,0) end
        end
        for _,f in flairs do
            if f.rim then f.rim.Rotation=0 end
            if f.pop then f.pop.Scale=1 end
            for _,star in f.stars do star.ImageTransparency=0 star.Rotation=0 end
        end
    end
end
-- Captions keep Enabled while out of range, so test the distance a few times a second.
local shown,nextCheck=setmetatable({},{__mode="k"}),0
local function visible(host)
    if not host then return true end
    if not host.Enabled then return false end
    local state=shown[host]
    if state==nil then
        local part=host.Parent
        state=not part or not part:IsA("BasePart") or host.MaxDistance<=0
            or (part.Position-workspace.CurrentCamera.CFrame.Position).Magnitude<host.MaxDistance+16
        shown[host]=state
    end
    return state
end
Run.RenderStepped:Connect(function()
    local t=os.clock()
    if t>nextCheck then
        nextCheck=t+.3
        table.clear(shown)
        for _,list in {bands,flairs,hues} do
            for v,entry in list do
                if t-entry.born>3 and not v:IsDescendantOf(game) then list[v]=nil end
            end
        end
    end
    for g,b in bands do
        if not g.Parent then bands[g]=nil
        elseif not reduced and visible(b.host) then
            local span=b.rank and 1 or 1.6
            if b.rank==C.Rift.tier then
                -- Keep a violet band on the lettering even at the ends of the sweep.
                g.Offset=Vector2.new(.49*math.sin(t*2.35+b.phase),0)
            else
                g.Offset=Vector2.new(((t*b.speed+b.phase)%span)*2-span,0)
            end
        end
    end
    if reduced then return end
    for label,f in flairs do
        if not label.Parent then flairs[label]=nil continue end
        if not visible(f.host) then continue end
        local w=t+f.phase
        if f.rim then f.rim.Rotation=(w*(26+4*f.rank))%360 end
        if f.pop then f.pop.Scale=1+(.012+.006*(f.rank-11))*(1+math.sin(w*2.6)) end
        for i,star in f.stars do
            local u=.5+.5*math.sin(w*3.1+i*1.9)
            star.ImageTransparency=.7*(1-u)
            star.Rotation=18*math.sin(w*1.4+i)
        end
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
