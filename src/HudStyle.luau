-- Shared presentation for the expedition HUD, collection, stores and guide.
local R=game.ReplicatedStorage
local UI,Motion,Icons=require(R.StudUI),require(R.StudMotion),require(R.CheckUIIcons)
local TS=game:GetService("TweenService")
local hex,px,scale,V=Color3.fromHex,UDim2.fromOffset,UDim2.fromScale,Vector2.new
local ink,white=hex("070b19"),hex("ffffff")
local studTexture=R.Library.Icons:GetAttribute("Studs")
local H={ink=ink,navy=hex("1c202e"),font=UI.Fonts.Heavy}
H.locale=require(R.HudLocale)
H.icons={
    Gift=Icons.Get("Item/Gift/Red Gift 1st Outline"),
    Index=Icons.Get("Item/Book/Blue Book 1st Outline"),
    Shop=Icons.Get("Main/Shopping Cart/Red Shopping Cart 1st Outline"),
    Ranch=Icons.Get("Main/Paw/Golden Paw 1st Outline"),
    Settings=Icons.Get("Main/Settings/Settings 1 1st Outline"),
    Speed=Icons.Get("Item/Shoe/Blue Shoe 1st Outline"),
    Cash=Icons.Get("Currency/Cash/Green Cash 1st Outline"),
    Coin=Icons.Get("Currency/Coin/Golden Coin 1st Outline"),
    Lock=Icons.Get("Item/Lock/Lock 1st Outline"),
    Star=Icons.Get("Main/Star/Golden Star 1st Outline"),
    Trophy=Icons.Get("Item/Trophy/Golden Trophy 1st Outline"),
    Egg=Icons.Get("Item/Cracked Egg/Golden Cracked Egg 1st Outline"),
}
local eventIcons={
    golden=H.icons.Coin,
    titan=Icons.Get("Player/Arm/Arm 1st Outline"),
    storm=Icons.Get("Main/Lighting/Purple Lighting 1st Outline"),
    meteor=Icons.Get("Main/Fire/Fire 1st Outline"),
    hunt=Icons.Get("Item/Shield/Shield 1st Outline"),
    void=Icons.Get("Main/Fire/Purple Fire 1st Outline"),
    christmas=H.icons.Gift,
}
local colors={
    Gift={"ff9dfe","ff43ac","dd1176","840348","490c34"},
    Index={"86ffff","25caff","2077fc","114198","082e52"},
    Shop={"efff52","98fa21","39cc22","107d1d","143d04"},
    Ranch={"fff262","ffbc13","ff7e18","d34502","5e2109"},
    Settings={"6c85b9","405077","273456","19223b","10162d"},
}
local themes={}
for name,c in colors do
    themes[name]={fond=UI.seq(hex(c[1]),hex(c[2]),hex(c[3])),biseau=UI.seq(hex(c[4]),hex(c[5])),
        bord=ink,texte=hex(c[5]),liserE=hex(c[1])}
end

function H.box(parent,name,pos,size,tint,radius,z)
    local f=UI.new("Frame",{Name=name,Position=pos,Size=size,BackgroundColor3=tint or white,
        BackgroundTransparency=tint and 0 or 1,BorderSizePixel=0,ZIndex=z or 1},parent)
    if radius then UI.Corner(f,radius) end
    return f
end
function H.text(parent,name,text,pos,size,max,color,align)
    return UI.Text(parent,text,{Name=name,Position=pos,Size=size,AnchorPoint=Vector2.zero,Max=max,
        Color=color,Stroke=ink,AlignX=align,Thickness=math.clamp(max*.096,1.8,4)})
end
function H.image(parent,id,pos,size,angle,z)
    return UI.Image(parent,id,{Position=pos,Size=px(size,size),Rotation=angle or 0,ZIndex=z or 5})
end
function H.surface(f,color,r)
    f.BackgroundColor3=hex(color)
    f.BorderSizePixel=0
    UI.Corner(f,r or 14)
    UI.Stroke(f,ink,3)
    UI.Gradient(f,UI.seq({0,white},{.49,hex("fbfcff")},{.88,hex("dbdfed")},{.9,hex("858ba9")},{1,hex("767d99")}),90)
end
function H.pattern(f,r)
    local studs=UI.StudsFlat(nil,1,.86)
    studs.Image=studTexture
    studs.Parent=f
    studs.TileSize=px(29,29)
    UI.Corner(studs,r or 12)
    return studs
end
-- A gradient enamel panel and an independent metallic rim.
function H.foil(frame,tint,active)
    frame.BackgroundColor3=white
    local fill=frame:FindFirstChildOfClass("UIGradient") or UI.Gradient(frame,ColorSequence.new(white),65)
    fill.Color=UI.seq(tint:Lerp(white,.42),tint,tint:Lerp(hex("28104e"),.6))
    fill.Rotation=60
    local line=frame:FindFirstChildOfClass("UIStroke")
    line.Color=white
    line.Thickness=active and 4 or 3
    local rim=UI.Gradient(line,UI.seq(tint,white,tint,ink,tint),28)
    if active then
        TS:Create(rim,TweenInfo.new(8,Enum.EasingStyle.Linear,Enum.EasingDirection.InOut,-1),{Rotation=388}):Play()
        TS:Create(fill,TweenInfo.new(3,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut,-1,true),{Rotation=103}):Play()
    end
end

-- Keep the kit's bevel, reflection, highlight and extruded text on one rounded face.
function H.action(parent,name,text,theme,center,w,h,max,callback)
    local b=UI.Button(parent,{Name=name,Style="Chunky",Theme=themes[theme] or theme,Position=center,
        Size=V(w,h),Text=text,TextHeight=.69,TextSize=max,TextThickness=math.clamp(max*.105,2,4),ZIndex=5})
    local r=math.floor(math.min(w,h)*.24)
    b.UICorner.CornerRadius=UDim.new(0,r)
    b.Face.UICorner.CornerRadius=UDim.new(0,r-2)
    for _,v in b.Face:GetChildren() do
        if v:IsA("Frame") and v:FindFirstChild("UICorner") then v.UICorner.CornerRadius=UDim.new(0,r-4) end
    end
    UI.Stroke(b,ink,2)
    if name=="Index" or name=="HoldDrill" then
        -- Interface drives this button's scale only while rewards are available.
        b.Activated:Connect(callback)
    else
        Motion.BindButton(b,1.045,nil,callback)
    end
    return b
end
function H.navigation(canvas,U)
    local controls={}
    local names={"Index","Shop","Ranch"}
    if require(R.Balance).GiftEnabled then table.insert(names,1,"Gift") end
    for i,name in names do
        local b=H.action(canvas,name,nil,name,px(0,0),180,68,28,function()
            U.open(name)
        end)
        controls[i]=b
        local studs=UI.StudsOverlay(nil,2)
        studs.Image=studTexture
        studs.Parent=b.Face
        studs.TileSize=px(26,26)
        studs.ImageTransparency=.25
        H.image(b,H.icons[name],px(28,27),74,-11,11)
        UI.ShadowText(b,name,{Position=px(119,31),Size=px(111,44),Max=30,Stroke=themes[name].texte,Thickness=3.1,ZIndex=12})
    end
    local wide=game:GetService("UserInputService").TouchEnabled and 72 or 61
    U.gear=wide
    local gear=H.action(canvas,"Settings",nil,"Settings",UDim2.new(1,-9-wide/2,0,8+wide/2),wide,wide,26,function() U.open("Settings") end)
    H.image(gear,H.icons.Settings,px(wide*.49,wide*.44),math.floor(wide*.79),-9,11)
    return function(w,h,vertical)
        for i,b in controls do
            local right=i==#controls
            local x=right and w-111 or 111
            local y=(vertical and .39 or .45)*h+(right and 0 or i-#controls/2)*81
            if U.phone and not vertical and not right then y=math.max(y,183+(i-1)*80) end
            b.Position=px(x,y)
            b.ButtonScale.Scale=1
        end
    end
end

function H.wallet(canvas)
    local wallet=H.box(canvas,"Wallet",px(17,0),px(271,131))
    local function row(name,y,tint)
        local plate=H.box(wallet,name,px(12,y),px(246,57))
        H.image(plate,H.icons[name],px(20,28),64,-10,5)
        local value=H.text(plate,"Value","0",px(59,5),px(107,46),34,tint,Enum.TextXAlignment.Left)
        value.AutoLocalize=false
        local rate=H.text(plate,"Caption","",px(166,11),px(83,34),21,tint,Enum.TextXAlignment.Left)
        local function alignCaption()
            local units=plate.AbsoluteSize.X/246
            if units>0 then rate.Position=px(71+math.min(107,value.TextBounds.X/units),11) end
        end
        value:GetPropertyChangedSignal("TextBounds"):Connect(alignCaption)
        plate:GetPropertyChangedSignal("AbsoluteSize"):Connect(alignCaption)
        alignCaption()
        return value,rate,plate
    end
    local cash,rate,pill=row("Cash",1,hex("99ff5e"))
    rate.AutoLocalize=false
    local speed,title=row("Speed",70,hex("56e5ff"))
    return wallet,cash,rate,pill,speed,title
end

-- Event pill, left of the settings gear. "next" stays small and quiet, "soon" counts the last seconds
-- in large digits and "active" drains a bar. Rows: x, y, width, height, largest text size.
local phases={
    next={size=V(236,46),disc=42,rim=.5,caption={44,4,122,15,13},name={44,17,122,25,18},timer={168,6,60,34,20}},
    soon={size=V(258,92),disc=72,rim=0,caption={68,7,120,19,16},name={68,25,122,33,24},timer={192,8,60,52,46},detail={68,63,182,20,15}},
    active={size=V(258,68),disc=58,rim=0,name={58,5,130,27,21},timer={190,5,62,28,22},detail={58,31,192,17,14},bar=true},
}
function H.event(canvas,U)
    local outer=H.box(canvas,"Event",UDim2.new(1,-26-U.gear,0,11),px(236,46))
    outer.AnchorPoint=V(1,0)
    outer.Visible=false
    local fit=UI.new("UIScale",{Name="Fit"},outer)
    local plate=H.box(outer,"Plate",px(0,0),scale(1,1),H.navy,18)
    UI.Stroke(plate,ink,3)
    UI.Gradient(plate,UI.seq(white,hex("bfc9ea")),90)
    local line=UI.Stroke(H.box(plate,"Inlay",px(3,3),UDim2.new(1,-6,1,-6),nil,15),white,2)
    local rim=UI.Gradient(line,ColorSequence.new(white),16)
    local disc=H.box(plate,"Badge",px(0,0),px(42,42),white,99,3)
    disc.AnchorPoint=V(.5,.5)
    UI.Stroke(disc,ink,3)
    local glaze=UI.Gradient(disc,ColorSequence.new(white),75)
    local picture=H.image(disc,"",scale(.5,.48),0,-10,5)
    picture.Size=scale(.94,.94)
    local rows={}
    for _,key in {"caption","name","detail","timer"} do
        local t=H.text(plate,key,"",px(0,0),px(9,9),20,white,key~="timer" and Enum.TextXAlignment.Left or nil)
        rows[key]=t
    end
    rows.timer.AutoLocalize=false
    rows.timer.AnchorPoint=V(.5,.5)
    local beat=UI.new("UIScale",{Name="Beat"},rows.timer)
    local track=H.box(plate,"Track",px(58,51),px(190,8),ink,4)
    local fill=H.box(track,"Fill",px(0,0),scale(1,1),white,4)
    local id,phase,shown
    return function(e,now,left)
        outer.Visible=e~=nil and not U.menu
        if not e then return end
        local tint=hex(e.color)
        local look=phases[now]
        if e.id~=id then
            id=e.id
            picture.Image=eventIcons[id] or H.icons.Star
            rim.Color=UI.seq(white,tint,tint:Lerp(ink,.55))
            glaze.Color=UI.seq(white,tint,tint:Lerp(ink,.43))
            rows.name.Text=e.name
            rows.detail.Text=e.detail
            rows.caption.TextColor3=tint:Lerp(white,.35)
            fill.BackgroundColor3=tint
        end
        if now~=phase then
            local first=phase==nil
            phase,shown=now,nil
            for key,t in rows do
                local row=look[key]
                t.Visible=row~=nil
                if row then
                    t.Size=px(row[3],row[4])
                    t.Position=px(row[1]+row[3]*t.AnchorPoint.X,row[2]+row[4]*t.AnchorPoint.Y)
                    t.UITextSizeConstraint.MaxTextSize=row[5]
                    t.UIStroke.Thickness=math.clamp(row[5]*.096,1.8,4)
                end
            end
            rows.caption.Text=now=="soon" and "Get ready!" or "Next event"
            rows.timer.TextColor3=now=="soon" and hex("ffe35b") or white
            disc.Size=px(look.disc,look.disc)
            disc.Position=px(look.disc*.36,look.size.Y*.5)
            line.Transparency=look.rim
            plate.BackgroundTransparency=now=="next" and .14 or 0
            track.Visible=look.bar==true
            local size=px(look.size.X,look.size.Y)
            if first or U.reduced then outer.Size=size
            else TS:Create(outer,TweenInfo.new(.3,Enum.EasingStyle.Back),{Size=size}):Play() end
        end
        -- Short phone screens shrink the whole HUD, so the pill takes the free space beside the gear.
        fit.Scale=U.stackBelow and 1.08 or 1
        local seconds=math.max(0,math.ceil(left))
        if look.bar then fill.Size=scale(math.clamp(left/(e.length or 120),0,1),1) end
        if seconds==shown then return end
        shown=seconds
        rows.timer.Text=now=="soon" and tostring(seconds) or string.format("%d:%02d",seconds//60,seconds%60)
        if now=="soon" and not U.reduced then
            beat.Scale=1.32
            TS:Create(beat,TweenInfo.new(.42,Enum.EasingStyle.Back),{Scale=1}):Play()
            line.Thickness=5
            TS:Create(line,TweenInfo.new(.6),{Thickness=2}):Play()
        end
    end
end

function H.window(overlay,U,mode,title,w,h,factor,keep)
    local root=H.box(overlay,"Window",scale(.5,.5),px(w,h))
    root.AnchorPoint=V(.5,.5)
    local s=UI.new("UIScale",{Name="WindowScale",Scale=factor},root)
    if not keep and not U.reduced then
        s.Scale=factor*.87
        TS:Create(s,TweenInfo.new(.29,Enum.EasingStyle.Back),{Scale=factor}):Play()
    end
    local back=H.box(root,"Backing",px(-4,7),px(w+6,h),hex("101420"),30)
    back.Rotation=-2.3
    UI.Stroke(back,ink,3)
    local panel=H.box(root,"Panel",px(0,0),px(w,h),H.navy,28,2)
    UI.Stroke(panel,ink,4)
    local icon=mode=="Trails" and "Shop" or mode
    local badge=H.image(panel,H.icons[icon] or H.icons.Star,px(46,8),84,-12)
    badge.Name="Emblem"
    local titleWidth=mode=="Index" and math.min(249,w*.36-130) or (mode=="Shop" or mode=="Trails") and 171 or w-185
    local titleLabel=H.text(panel,"Title",title,px(89,-22),px(titleWidth,63),43,white,Enum.TextXAlignment.Left)
    UI.Gradient(titleLabel,UI.seq(hex("98fbff"),hex("23bfff")),90)
    local close=H.action(panel,"Close","X","close",px(w-19,4),72,73,53,U.close)
    close.Rotation=9
    local head=(mode=="Shop" or mode=="Trails") and w<700 and 119 or 60
    local field=H.box(panel,"Field",px(14,head),px(w-28,h-head-14),hex("111624"),20)
    UI.Stroke(field,ink,2)
    H.pattern(field,20).ImageTransparency=.96
    return panel,field
end
return H
