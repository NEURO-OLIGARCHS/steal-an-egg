-- Local presentation of the shared events. Nothing here replicates or changes gameplay.
-- The skybox, time of day and biome lighting stay untouched: moods use one own colour correction
-- and particles around the camera, and every one of them fades out when its event ends.
local R=game.ReplicatedStorage
local FX=require(R.HatchFX)
local Lighting=game:GetService("Lighting")
local TS=game:GetService("TweenService")
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local NK,NS=NumberSequenceKeypoint.new,NumberSequence.new
local sin,cos,pi=math.sin,math.cos,math.pi
local touch=game:GetService("UserInputService").TouchEnabled
local EventFX={}
local helpers={sound=function() end,shake=function() end}
local rand=Random.new()
local root
local reduced=false
local eye=V()
local art={glint=73520285905010,snow=75417119989299,flake=89027255295106,star=132517113169526,sun=138581695385337,
    coin=128270030939665,puff=72386418035129,ring=115026245303253,sigil=133170132143617,fire=119263203549929,voidfire=118476138626509}
for name,id in art do art[name]="rbxassetid://"..id end
local function part(name,size,cf,color,material,shape)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.CastShadow=false
    p.TopSurface=Enum.SurfaceType.Smooth
    p.BottomSurface=Enum.SurfaceType.Smooth
    p.Material=material or Enum.Material.Neon
    p.Size=size
    p.CFrame=cf
    if color then p.Color=hex(color) else p.Transparency=1 end
    if shape then p.Shape=shape end
    p.Parent=root
    return p
end
local function tween(obj,time,props,style)
    TS:Create(obj,TweenInfo.new(time,style or Enum.EasingStyle.Quad),props):Play()
end
local function later(time,obj) task.delay(time,function() obj:Destroy() end) end
local function fade(peak,rise) return NS({NK(0,1),NK(rise or .15,peak),NK(.7,peak+(1-peak)*.25),NK(1,1)}) end
-- row: art, rate, life, size (start, end), speed, spread, color, glow, gravity, spin, flip (4x4 sheet)
local function emitter(host,row)
    local e=Instance.new("ParticleEmitter")
    e.Texture=art[row.art]
    e.Rate=0
    e.Lifetime=NumberRange.new(row.life[1],row.life[2])
    e.Speed=NumberRange.new(row.speed and row.speed[1] or .5,row.speed and row.speed[2] or 1.5)
    e.SpreadAngle=Vector2.new(row.spread or 180,row.spread or 180)
    e.Acceleration=V(row.wind or 0,row.gravity or 0,0)
    e.Drag=row.drag or 0
    e.Rotation=NumberRange.new(0,360)
    e.RotSpeed=NumberRange.new(-(row.spin or 40),row.spin or 40)
    e.LightInfluence=row.lit or 0
    e.LightEmission=row.glow or 1
    e.Color=type(row.color)=="table" and ColorSequence.new(hex(row.color[1]),hex(row.color[2])) or ColorSequence.new(hex(row.color or "ffffff"))
    local a,b=row.size[1],row.size[2]
    e.Size=NS({NK(0,a*.4),NK(.2,a,a*.25),NK(1,b)})
    e.Transparency=fade(row.fade or .1)
    if row.locked then e.LockedToPart=true end
    if row.flip then
        e.FlipbookLayout=Enum.ParticleFlipbookLayout.Grid4x4
        e.FlipbookMode=Enum.ParticleFlipbookMode.OneShot
        e.Rotation=NumberRange.new(-12,12)
    end
    e.Parent=host
    return e
end
-------------------------------------------------------------------- moods
local moods={
    golden={tint="fff3d2",sat=.06,contrast=.03,air={
        {art="glint",rate=26,life={2.5,4.5},size={.32,.1},speed={.4,1.4},color={"fff6c8","ffbe2a"},gravity=-.5},
        {art="coin",rate=5,life={2.5,3.6},size={.55,.5},speed={.4,1},gravity=-2.4,spin=260,glow=.3}}},
    titan={tint="ffeeda",sat=-.03,contrast=.06,air={
        {art="puff",rate=9,life={4,7},size={2.4,5},speed={.6,1.8},color="d6b48a",glow=0,lit=1,fade=.72,wind=1.2},
        {art="glint",rate=6,life={1.5,3},size={.24,.08},color="ffb45a",gravity=1.2}}},
    storm={tint="f1ebff",sat=.09,contrast=.06,air={
        {art="glint",rate=14,life={2,4},size={.35,.1},color={"6ff0ff","b45cff"},gravity=.9},
        {art="star",rate=11,life={2,3.6},size={.5,.15},color={"ff85d0","ffe27a"},gravity=.7,spin=120},
        {art="puff",rate=5,life={4,6},size={4,9},speed={.5,1.6},color={"b45cff","54e6ff"},glow=.35,fade=.8,gravity=.3}}},
    meteor={tint="ffe6d6",sat=.03,contrast=.07,air={
        {art="glint",rate=22,life={2,4},size={.22,.06},speed={1,3},color={"ffd98a","ff4a16"},gravity=-1.6,wind=1.8},
        {art="puff",rate=4,life={4,6},size={2,5},color="6b5a58",glow=0,lit=1,fade=.8,wind=1.6}}},
    hunt={tint="e6fff0",sat=.02,contrast=.05,air={
        {art="glint",rate=16,life={2.2,4},size={.34,.08},color={"d8ffe6","2fe08a"},gravity=.8}}},
    void={tint="cdbdff",sat=-.12,contrast=.14,bright=-.05,air={
        {art="glint",rate=20,life={2,3.4},size={.3,.05},color={"7af2ff","8a3cff"},gravity=5.5,drag=.6},
        {art="voidfire",rate=5,life={1.2,1.9},size={1.1,.5},gravity=3,glow=.2,fade=.3,flip=true}}},
    christmas={tint="eef6ff",sat=.05,contrast=.02,air={
        {art="flake",rate=22,life={4,6},size={.4,.38},speed={1,2.4},gravity=-2,wind=1.6,glow=.2,spin=70},
        {art="sun",rate=6,life={1,1.9},size={.5,.1},color="ffe9a8",spin=30}}},
}
local cues={golden={"coinRain",.16,1},titan={"rumble",.2,.9},storm={"riser",.12,1.1},meteor={"rumble",.18,1.15},
    hunt={"alert",.2,.62},void={"voidDrop",.2,.9},christmas={"bells",.22,1}}
local tone,air,current,mood
local airRows={}
local nextBeat=0
local eclipse
local function setTone(m,time)
    if not tone then
        tone=Instance.new("ColorCorrectionEffect")
        tone.Name="EventTone"
        tone.Parent=Lighting
    end
    tween(tone,time,{TintColor=m and hex(m.tint) or Color3.new(1,1,1),Saturation=m and m.sat or 0,
        Contrast=m and m.contrast or 0,Brightness=m and m.bright or 0},Enum.EasingStyle.Sine)
end
-- A black sun far ahead of the runner. Geometry in front of it still covers it.
local function openEclipse()
    local p=part("Eclipse",V(1,1,1),CF())
    local gui=Instance.new("BillboardGui")
    gui.Size=UDim2.fromScale(74,74)
    gui.LightInfluence=0
    gui.MaxDistance=math.huge
    gui.Parent=p
    local function img(name,image,size,color,alpha)
        local i=Instance.new("ImageLabel")
        i.Name=name
        i.BackgroundTransparency=1
        i.AnchorPoint=Vector2.new(.5,.5)
        i.Position=UDim2.fromScale(.5,.5)
        i.Size=UDim2.fromScale(size,size)
        i.Image=image
        i.ImageColor3=hex(color)
        i.ImageTransparency=1
        i:SetAttribute("Alpha",alpha)
        i.Parent=gui
        return i
    end
    local glow=img("Glow","rbxasset://textures/particles/explosion01_implosion_main.dds",1.5,"7a3cff",.25)
    local flare=img("Flare",art.sigil,.95,"5a2cff",.55)
    local corona=img("Corona",art.ring,.74,"c9a2ff",.05)
    local rim=img("Rim",art.ring,.66,"7af2ff",.35)
    local disc=Instance.new("Frame")
    disc.AnchorPoint=Vector2.new(.5,.5)
    disc.Position=UDim2.fromScale(.5,.5)
    disc.Size=UDim2.fromScale(.43,.43)
    disc.BackgroundColor3=hex("000000")
    disc.BackgroundTransparency=1
    disc.BorderSizePixel=0
    Instance.new("UICorner",disc).CornerRadius=UDim.new(.5,0)
    disc.Parent=gui
    for _,i in {glow,flare,corona,rim} do tween(i,2.6,{ImageTransparency=i:GetAttribute("Alpha")}) end
    tween(disc,1.6,{BackgroundTransparency=0})
    eclipse={part=p,glow=glow,flare=flare,corona=corona,rim=rim,disc=disc}
end
local function closeEclipse()
    local e=eclipse
    if not e then return end
    eclipse=nil
    for _,i in {e.glow,e.flare,e.corona,e.rim} do tween(i,1.6,{ImageTransparency=1}) end
    tween(e.disc,1.6,{BackgroundTransparency=1})
    later(1.8,e.part)
end
function EventFX.setEvent(id)
    if current==id then return end
    current=id
    mood=moods[id]
    setTone(not reduced and mood or nil,mood and 2.2 or 1.6)
    for _,row in ipairs(airRows) do
        row.e.Rate=0
        later(7,row.e)
    end
    table.clear(airRows)
    closeEclipse()
    if not mood then return end
    if not air then air=part("EventAir",V(96,34,96),CF()) end
    for _,row in mood.air do table.insert(airRows,{e=emitter(air,row),rate=row.rate}) end
    if id=="void" then openEclipse() end
    local cue=cues[id]
    helpers.sound(cue[1],cue[2],cue[3])
    nextBeat=0
end
-------------------------------------------------------------------- beats of the running event
-- Coloured strike from the clouds into the ground ahead, a few flickers long.
local function lightning(now)
    local floorY=require(R.Balance).floorY
    local at=V(math.clamp(eye.X+rand:NextNumber(-38,38),-64,64),0,eye.Z-rand:NextNumber(34,96))
    if at.Z>-8 then return end
    at+=V(0,floorY(at.Z)+.2,0)
    local from=at+V(rand:NextNumber(-16,16),70,rand:NextNumber(-16,8))
    local color=({"54faff","ff85b4","ffcc24","c46bff","8affa8"})[rand:NextInteger(1,5)]
    local bolt=Instance.new("Model")
    bolt.Name="Bolt"
    bolt.Parent=root
    local count=touch and 7 or 11
    local last=from
    local segments={}
    local function arc(a,b,width)
        local p=part("Arc",V(width,width,(b-a).Magnitude+.25),CFrame.lookAt((a+b)/2,b),color)
        p.Parent=bolt
        table.insert(segments,p)
    end
    for i=1,count do
        local point=from:Lerp(at,i/count)+(i<count and V(rand:NextNumber(-4.5,4.5),rand:NextNumber(-1.5,1.5),rand:NextNumber(-3,3)) or V())
        arc(last,point,.62)
        if i%4==2 and not touch then arc(point,point+V(rand:NextNumber(-9,9),-rand:NextNumber(4,9),rand:NextNumber(-4,4)),.28) end
        last=point
    end
    local lamp=Instance.new("PointLight")
    lamp.Color=hex(color)
    lamp.Range=48
    lamp.Brightness=4
    lamp.Parent=segments[#segments]
    task.delay(.07,function() for _,p in segments do p.Transparency=.7 end end)
    task.delay(.12,function() for _,p in segments do p.Transparency=0 tween(p,.3,{Transparency=1,Size=p.Size*V(.2,.2,1)}) end end)
    later(.46,bolt)
    FX.ring(at,13,hex(color),.7)
    -- A bloom of glowing spores stays where it struck.
    local host=part("Spores",V(6,.4,6),CF(at))
    emitter(host,{art="star",life={.9,1.9},size={.95,.15},speed={5,15},spread=55,color={"ffffff",color},gravity=-7,spin=160}):Emit(touch and 8 or 20)
    emitter(host,{art="puff",life={1.4,2.4},size={3,6.5},speed={1.5,4},spread=70,color=color,glow=.5,fade=.55,drag=1.5}):Emit(touch and 4 or 9)
    later(2.6,host)
    if now>(EventFX.nextCrackle or 0) then
        EventFX.nextCrackle=now+2.6
        helpers.sound("crack",.08,rand:NextNumber(1.5,1.9))
    end
end
-- Glowing paw prints of an unseen guardian cross the path ahead.
local spirit
local function prints()
    if not spirit or spirit.left<=0 then
        local side=rand:NextInteger(0,1)*2-1
        spirit={left=9,at=V(side*rand:NextNumber(26,40),0,eye.Z-rand:NextNumber(28,70)),dir=V(-side*.8,0,rand:NextNumber(-.5,.5)).Unit,foot=1}
    end
    spirit.left-=1
    spirit.foot*=-1
    spirit.at+=spirit.dir*5.2
    if spirit.at.Z>-6 then spirit=nil return end
    local ground=require(R.Balance).floorY(spirit.at.Z)+.14
    local cf=CFrame.lookAt(V(spirit.at.X,ground,spirit.at.Z),V(spirit.at.X,ground,spirit.at.Z)+spirit.dir)*CF(spirit.foot*1.5,0,0)
    for i=0,3 do
        local size=i==0 and V(.08,2,1.7) or V(.08,.72,.86)
        local spot=i==0 and CF(0,0,.4) or CF((i-2)*.82,0,-1-(i==2 and .3 or 0))
        local p=part("Print",size,cf*spot*A(0,0,pi/2),i==0 and "3fe08a" or "9affc4",nil,Enum.PartType.Cylinder)
        p.Transparency=1
        tween(p,.18,{Transparency=.25})
        task.delay(1.1,function() tween(p,1.2,{Transparency=1}) end)
        later(2.5,p)
    end
end
-- An unseen titan walks beside the runner. Every step leaves a cracked footprint.
local titan
local debris={}
local function stomp()
    if not titan or titan.left<=0 then
        local side=rand:NextInteger(0,1)*2-1
        titan={left=6,foot=1,at=V(side*rand:NextNumber(14,34),0,eye.Z-rand:NextNumber(88,112)),dir=V(-side*rand:NextNumber(.15,.6),0,.6).Unit}
    end
    titan.left-=1
    titan.foot*=-1
    titan.at+=titan.dir*15
    if titan.at.Z>-14 then titan=nil return end
    local ground=require(R.Balance).floorY(titan.at.Z)
    local home=V(titan.at.X,ground+.13,titan.at.Z)
    local cf=CFrame.lookAt(home,home+titan.dir)*CF(titan.foot*5,0,0)
    local pos=cf.Position
    local pieces={}
    local function press(size,spot,color,glow)
        local p=part("Step",size,cf*spot*(glow and CF() or A(0,0,pi/2)),color,not glow and Enum.Material.Slate or nil,not glow and Enum.PartType.Cylinder or nil)
        p.Transparency=glow and 0 or .28
        table.insert(pieces,p)
    end
    press(V(.14,11,8.4),CF(0,0,1.4),"4a3526")
    for i=-1,1 do press(V(.14,3.7,3.4),CF(i*3.1,0,-5.4-(i==0 and .8 or 0)),"4a3526") end
    for i=1,touch and 4 or 7 do
        local length=rand:NextNumber(3.5,7.5)
        press(V(.34,.1,length),CF(0,.08,0)*A(0,i*2*pi/7+rand:NextNumber(-.3,.3),0)*CF(0,0,-4.6-length/2),"ff9a34",true)
    end
    for _,p in pieces do
        local glow=p.Material==Enum.Material.Neon
        task.delay(glow and .5 or 2,function() tween(p,glow and 1.3 or 1.4,{Transparency=1}) end)
        later(3.6,p)
    end
    local host=part("Dust",V(11,.4,11),CF(pos))
    emitter(host,{art="puff",life={1.3,2.4},size={3.6,8},speed={5,13},spread=78,color="cfa878",glow=0,lit=1,fade=.35,drag=2.4}):Emit(touch and 8 or 22)
    later(2.7,host)
    FX.ring(pos+V(0,.4,0),19,hex("ffb45a"),.75)
    if not reduced then
        for _=1,touch and 3 or 8 do
            local size=rand:NextNumber(.5,1.5)
            local a=rand:NextNumber(0,2*pi)
            local start=pos+V(cos(a)*5,.8,sin(a)*5)
            local p=part("Shard",V(size,size*.8,size),CF(start),"7a5c42",Enum.Material.Slate)
            table.insert(debris,{part=p,at=start,velocity=V(cos(a)*7,rand:NextNumber(13,25),sin(a)*7),
                spin=V(rand:NextNumber(-6,6),rand:NextNumber(-6,6),0),floor=ground+size*.4,age=0,life=rand:NextNumber(1.3,2)})
        end
    end
    local power=math.clamp(1-(pos-eye).Magnitude/130,0,1)
    helpers.shake(.2*power,.26)
    if power>0 then helpers.sound("boom",.03+.12*power,.72) end
end
-------------------------------------------------------------------- meteors
local falling={}
local LIVE=touch and 3 or 6
local function boulder(k)
    local m=Instance.new("Model")
    m.Name="Meteor"
    local core=part("Core",V(4.4,4.4,4.4)*k,CF(),"ff7a1e")
    core.Parent=m
    m.PrimaryPart=core
    for i=1,touch and 5 or 8 do
        local turn=A(i*1.7,i*2.3,i*.9)
        local p=part("Crust",V(3.4+i%3*.5,2.7,3.6-i%2*.6)*k,turn*CF(0,0,1.15*k)*A(i*.5,i,0),i%2==0 and "2a1c20" or "43292a",Enum.Material.Slate)
        p.Parent=m
    end
    m.Parent=root
    return m,core
end
local function warning(pos)
    local host=part("Target",V(.16,1,1),CF(pos+V(0,.16,0))*A(0,0,pi/2),"ff5a1e",nil,Enum.PartType.Cylinder)
    host.Transparency=.65
    local marks={}
    for i=1,touch and 8 or 14 do marks[i]=part("Mark",V(1.7,.16,.42),CF(pos),"ffb03a") end
    return {host=host,marks=marks}
end
local function closeWarning(w)
    tween(w.host,.2,{Transparency=1})
    later(.25,w.host)
    for _,p in w.marks do tween(p,.2,{Transparency=1}) later(.25,p) end
end
local function impact(item)
    local pos,distance=item.pos,item.distance
    local power=math.clamp(1-distance/190,0,1)
    FX.flash(pos+V(0,4,0),36,hex("ffb24a"))
    FX.ring(pos+V(0,.5,0),42,hex("ff8a2e"),.7)
    task.delay(.07,function() FX.ring(pos+V(0,.8,0),27,hex("fff0b0"),.55) end)
    -- Hot dome, then a flat shock front of leaning slabs.
    local dome=part("Dome",V(4,4,4),CF(pos),"ffd27a",nil,Enum.PartType.Ball)
    dome.Transparency=.15
    tween(dome,.42,{Size=V(38,27,38),Transparency=1})
    later(.44,dome)
    local lamp=Instance.new("PointLight")
    lamp.Color=hex("ff8a3a")
    lamp.Range=52
    lamp.Brightness=5
    lamp.Parent=part("Lamp",V(.2,.2,.2),CF(pos+V(0,4,0)))
    tween(lamp,.8,{Brightness=0})
    later(.9,lamp.Parent)
    if not reduced then
        local n=touch and 10 or 18
        for i=1,n do
            local turn=CF(pos)*A(0,i*2*pi/n,0)
            local slab=part("Front",V(3.6,2.6,.6),turn*CF(0,.6,-3)*A(-.5,0,0),i%2==0 and "ff9a3a" or "ffd98a")
            slab.Transparency=.05
            tween(slab,.55,{CFrame=turn*CF(0,.5,-27)*A(-.9,0,0),Size=V(8.4,.5,.4),Transparency=1})
            later(.6,slab)
        end
        for i=1,touch and 7 or 15 do
            local s=rand:NextNumber(.5,1.7)
            local a=rand:NextNumber(0,2*pi)
            local p=part("Shard",V(s,s*.8,s*1.1),CF(pos+V(0,1.4,0)),i%3==0 and "ff7a26" or i%2==0 and "3a2527" or "59413c",i%3==0 and Enum.Material.Neon or Enum.Material.Slate)
            table.insert(debris,{part=p,at=p.Position,velocity=V(cos(a)*rand:NextNumber(9,26),rand:NextNumber(17,40),sin(a)*rand:NextNumber(9,26)),
                spin=V(rand:NextNumber(-9,9),rand:NextNumber(-9,9),0),floor=pos.Y+s*.4,age=0,life=rand:NextNumber(1.7,2.7)})
        end
    end
    -- Scorch and embers cool down for several seconds.
    local scorch=part("Scorch",V(.12,15,15),CF(pos+V(0,.1,0))*A(0,0,pi/2),"1c1114",Enum.Material.Slate,Enum.PartType.Cylinder)
    scorch.Transparency=.25
    local heat=part("Heat",V(.12,9,9),CF(pos+V(0,.17,0))*A(0,0,pi/2),"ff6a1e",nil,Enum.PartType.Cylinder)
    tween(heat,3.2,{Transparency=1,Size=V(.12,4,4)})
    later(3.3,heat)
    local host=part("Embers",V(9,.4,9),CF(pos+V(0,.6,0)))
    local fire=emitter(host,{art="fire",life={.5,.95},size={3.2,1.4},speed={4,9},spread=22,flip=true,glow=.9})
    local smoke=emitter(host,{art="puff",life={1.8,3.2},size={3.4,8},speed={4,10},spread=48,color="4a4040",glow=0,lit=.6,fade=.35,drag=1.4})
    local spark=emitter(host,{art="glint",life={.8,1.8},size={.5,.08},speed={12,34},spread=70,color={"fff0a0","ff5a1a"},gravity=-26})
    fire:Emit(touch and 7 or 16)
    smoke:Emit(touch and 7 or 18)
    spark:Emit(touch and 14 or 46)
    fire.Rate=touch and 5 or 12
    spark.Rate=touch and 5 or 14
    task.delay(1.6,function() fire.Rate=0 spark.Rate=0 end)
    task.delay(3.4,function() tween(scorch,2,{Transparency=1}) end)
    later(5.5,scorch)
    later(5.2,host)
    helpers.shake(.62*power^1.4,.2+.26*power)
    if power>0 then
        helpers.sound("boom",.05+.34*power,rand:NextNumber(.92,1.06))
        helpers.sound("breakRock",.03+.13*power,.72)
    end
end
function EventFX.meteors(list)
    local now=workspace:GetServerTimeNow()
    for _,row in list do
        local distance=(row.pos-eye).Magnitude
        if distance>620 or row.land<=now then continue end
        local side=rand:NextInteger(0,1)*2-1
        local item={pos=row.pos,land=row.land,distance=distance,from=row.pos+V(side*rand:NextNumber(46,82),rand:NextNumber(150,185),-rand:NextNumber(20,90)),
            time=1.55,far=distance>250 or #falling>=LIVE or reduced and distance>120}
        if not item.far then item.warning=warning(row.pos) end
        table.insert(falling,item)
    end
end
local function ignite(item)
    if item.far then
        local p=part("Streak",V(1.6,1.6,1.6),CF(item.from),"ffb24a",nil,Enum.PartType.Ball)
        item.body,item.root=p,p
    else
        item.body,item.root=boulder(1.75)
        local fire=emitter(item.root,{art="fire",life={.3,.62},size={8.6,2.6},speed={1,5},flip=true,glow=.8,color={"ffd9a0","ff7a2e"}})
        local smoke=emitter(item.root,{art="puff",life={.9,1.7},size={4.4,10},speed={.5,2},color="5a4742",glow=0,lit=.4,fade=.3})
        local spark=emitter(item.root,{art="glint",life={.5,1.1},size={.6,.08},speed={3,11},color={"fff2b0","ff4a12"},gravity=-9})
        fire.Rate,smoke.Rate,spark.Rate=touch and 26 or 62,touch and 9 or 24,touch and 14 or 44
        item.emitters={fire,smoke,spark}
        local lamp=Instance.new("PointLight")
        lamp.Color=hex("ff8a34")
        lamp.Range=38
        lamp.Brightness=3
        lamp.Parent=item.root
        if item.distance<210 then helpers.sound("swoosh",.05+.13*(1-item.distance/210),.55) end
    end
    local width=item.far and .9 or 3.4
    local a0,a1=Instance.new("Attachment",item.root),Instance.new("Attachment",item.root)
    a0.Position,a1.Position=V(0,width,0),V(0,-width,0)
    local trail=Instance.new("Trail")
    trail.Attachment0,trail.Attachment1=a0,a1
    trail.Lifetime=item.far and .5 or .62
    trail.FaceCamera=true
    trail.LightEmission=.7
    trail.LightInfluence=0
    trail.Color=ColorSequence.new({ColorSequenceKeypoint.new(0,hex("ffd66a")),ColorSequenceKeypoint.new(.18,hex("ff7a1c")),ColorSequenceKeypoint.new(1,hex("b3200c"))})
    trail.Transparency=NS({NK(0,.05),NK(.5,.45),NK(1,1)})
    trail.WidthScale=NS({NK(0,1),NK(1,.08)})
    trail.Parent=item.root
end
local function stepMeteors(server,dt)
    for i=#falling,1,-1 do
        local item=falling[i]
        local left=item.land-server
        local w=item.warning
        if w then
            local u=math.clamp(1-left/2.4,0,1)
            local r=8.2-1.6*u
            w.host.Size=V(.16,2*r*u,2*r*u)
            w.host.Transparency=.72-.24*u-.1*sin(server*18)
            for k,p in w.marks do
                p.CFrame=CF(item.pos+V(0,.2,0))*A(0,k*2*pi/#w.marks+server*(1.2+2.4*u),0)*CF(0,0,-r)
            end
        end
        if left<=0 then
            table.remove(falling,i)
            if w then closeWarning(w) end
            if item.body then
                if item.emitters then
                    -- Let the last smoke hang in the air where the rock disappeared.
                    for _,e in item.emitters do e.Rate=0 end
                    for _,p in item.body:GetDescendants() do
                        if p:IsA("BasePart") then p.Transparency=1 elseif p:IsA("Light") then p.Enabled=false end
                    end
                    later(1.8,item.body)
                else later(.6,item.body) item.root.Transparency=1 end
            end
            item.distance=(item.pos-eye).Magnitude
            if item.distance<260 then impact(item) end
            continue
        end
        if left<item.time then
            if not item.body then ignite(item) end
            local u=1-left/item.time
            local at=item.from:Lerp(item.pos+V(0,1.6,0),u^1.75)
            local cf=CF(at)*A(server*5.2,server*3.7,0)
            if item.far then item.root.CFrame=CF(at) else item.body:PivotTo(cf) end
        end
    end
    for i=#debris,1,-1 do
        local d=debris[i]
        d.age+=dt
        if d.age>=d.life then d.part:Destroy() table.remove(debris,i) continue end
        d.velocity-=V(0,74*dt,0)
        d.at+=d.velocity*dt
        if d.at.Y<d.floor and d.velocity.Y<0 then
            d.at=V(d.at.X,d.floor,d.at.Z)
            d.velocity=V(d.velocity.X*.5,-d.velocity.Y*.32,d.velocity.Z*.5)
            d.spin*=.45
        end
        d.part.CFrame=CF(d.at)*A(d.spin.X*d.age,d.spin.Y*d.age,0)
        if d.age>d.life-.4 then d.part.Transparency=1-(d.life-d.age)/.4 end
    end
end
-------------------------------------------------------------------- special stones
-- A tall soft shaft marks a stone from far away. Particles and light only run nearby.
local auras={
    golden={color="ffcf3a",rows={{art="glint",rate=9,life={.7,1.4},size={.75,.1},speed={.5,2},color={"ffffff","ffd23f"},gravity=1.5},
        {art="coin",rate=2,life={.9,1.4},size={.5,.5},speed={6,9},spread=26,gravity=-17,spin=260,glow=.35}}},
    titan={color="ffab5a",rows={{art="puff",rate=5,life={1.4,2.4},size={2,4.4},speed={1,3},color="c9a070",glow=0,lit=1,fade=.6},
        {art="sigil",rate=1.2,life={1.6,2.2},size={3.4,5.2},speed={.05,.1},color="ffb45a",fade=.45,spin=20}}},
    meteor={color="ff6a24",rows={{art="fire",rate=8,life={.5,.9},size={2.6,.9},speed={3,6},spread=24,flip=true,glow=.9},
        {art="glint",rate=9,life={.8,1.6},size={.42,.06},speed={2,5},color={"fff0a0","ff4a14"},gravity=3}}},
    void={color="8a3cff",rows={{art="voidfire",rate=8,life={.7,1.1},size={2.2,.8},speed={1.5,4},spread=40,flip=true,glow=.25},
        {art="glint",rate=8,life={.8,1.3},size={.45,.05},speed={-7,-4},color={"7af2ff","b45cff"}}}},
    gift={color="ff5a68",rows={{art="flake",rate=6,life={1.4,2.4},size={.5,.4},speed={1,3},gravity=-2.2,glow=.25,spin=90},
        {art="sun",rate=5,life={.5,1},size={.95,.1},speed={.4,1.4},color="ffe9a8"}}},
    anomaly={color="ff2bd0",tall=true,rows={{art="star",rate=7,life={.9,1.7},size={.75,.1},speed={2,5},color={"ffffff","ff4fd8"},gravity=2,spin=120},
        {art="sigil",rate=1.4,life={1.8,2.4},size={4.2,6.5},speed={.05,.1},color="ff4fd8",fade=.4,spin=45}}},
    power={color="5ff0ff",tall=true,rows={{art="star",rate=8,life={.8,1.5},size={.8,.1},speed={2,5},color={"ffffff","ffe07a"},gravity=2,spin=120},
        {art="glint",rate=8,life={.6,1.2},size={.7,.1},color="aef8ff"}}},
}
local Aura={}
Aura.__index=Aura
function EventFX.special(model,key,deposit)
    local look=auras[key]
    if not look then return nil end
    local cf,size=model:GetBoundingBox()
    local base=deposit:GetPivot().Position
    local p=part("EventAura",V(math.max(3,size.X*.62),math.max(3,size.Y*.55),math.max(3,size.Z*.62)),CF(V(base.X,cf.Position.Y,base.Z)))
    p.Parent=model
    local low,high=Instance.new("Attachment",p),Instance.new("Attachment",p)
    local bottom=base.Y-cf.Position.Y+.4
    local height=look.tall and 74 or 40
    -- The soft disc is brightest in the middle, so half of the shaft hides below the ground.
    low.Position,high.Position=V(0,bottom-height*.8,0),V(0,bottom+height,0)
    local beam=Instance.new("Beam")
    beam.Attachment0,beam.Attachment1=low,high
    beam.FaceCamera=true
    beam.Segments=1
    beam.Width0,beam.Width1=size.X*1.5,size.X*1.7
    beam.Texture="rbxasset://textures/particles/explosion01_implosion_main.dds"
    beam.TextureMode=Enum.TextureMode.Stretch
    beam.LightEmission=.75
    beam.LightInfluence=0
    beam.Color=ColorSequence.new(hex(look.color))
    beam.Transparency=NS(.4)
    beam.Parent=p
    local rows={}
    for _,row in look.rows do table.insert(rows,{e=emitter(p,row),rate=row.rate}) end
    local lamp=Instance.new("PointLight")
    lamp.Color=hex(look.color)
    lamp.Range=20
    lamp.Brightness=0
    lamp.Parent=p
    return setmetatable({part=p,beam=beam,rows=rows,lamp=lamp,seed=rand:NextNumber(0,6),color=look.color,tall=look.tall},Aura)
end
function Aura:step(now,distance,low)
    local level=distance<62 and not low and 1 or distance<105 and .4 or 0
    if touch then level*=.6 end
    if level~=self.level then
        self.level=level
        for _,row in self.rows do row.e.Rate=row.rate*level end
        self.lamp.Enabled=level>.5
    end
    local pulse=.5+.5*sin(now*2.6+self.seed)
    if self.lamp.Enabled then self.lamp.Brightness=1+pulse end
    if (self.nextBeam or 0)<=now then
        -- Ten updates a second are enough for a slow glow.
        self.nextBeam=now+.1
        self.beam.Transparency=NS(.3+.2*pulse)
    end
end
function Aura:Destroy()
    self.part:Destroy()
end
function EventFX.awaken(pos,key)
    local look=auras[key]
    if not look or reduced then return end
    local color=hex(look.color)
    local distance=(pos-eye).Magnitude
    FX.flash(pos,9,color)
    FX.ring(pos-V(0,1.6,0),12,color,.7)
    local host=part("Awaken",V(3,3,3),CF(pos))
    emitter(host,{art="glint",life={.5,1.1},size={.8,.08},speed={8,20},color={"ffffff",look.color},drag=3}):Emit(touch and 10 or 24)
    later(1.3,host)
    if distance<120 then helpers.sound("pluck",.1*(1-distance/140),key=="void" and .7 or 1.25) end
end
function EventFX.twin(pos)
    if reduced then return end
    for side=-1,1,2 do FX.ring(pos+V(side*4,-.6,0),9,hex(side==1 and "ffd98a" or "ff7a3a"),.6) end
    helpers.sound("pluck",.12,1.05)
    task.delay(.14,function() helpers.sound("pluck",.12,1.32) end)
end
-------------------------------------------------------------------- frame
function EventFX.init(_,given)
    helpers=given
    root=Instance.new("Folder")
    root.Name="EventFX"
    root.Parent=workspace
end
function EventFX.step(now,dt,camera,zone,low)
    eye=camera
    if low~=reduced then
        reduced=low
        setTone(not reduced and mood or nil,.5)
    end
    if #falling>0 or #debris>0 then stepMeteors(workspace:GetServerTimeNow(),dt) end
    if not mood then return end
    air.CFrame=CF(camera+V(0,3,-26))
    local density=zone>0 and 1 or .35
    density*=reduced and .2 or touch and .45 or 1
    if density~=airRows.density then
        airRows.density=density
        for _,row in ipairs(airRows) do row.e.Rate=row.rate*density end
    end
    if eclipse then
        -- Near enough to stay crisp in the haze of every biome.
        eclipse.part.CFrame=CF(camera+V(-40,84,-262))
        eclipse.flare.Rotation=now*4
        eclipse.corona.Rotation=-now*7
        eclipse.rim.Rotation=now*11
        local s=1.5+.06*sin(now*1.4)
        eclipse.glow.Size=UDim2.fromScale(s,s)
    end
    if zone==0 or reduced or now<nextBeat then return end
    if current=="storm" then
        nextBeat=now+rand:NextNumber(.6,1.5)*(touch and 1.8 or 1)
        lightning(now)
    elseif current=="hunt" then
        nextBeat=now+.3
        prints()
    elseif current=="titan" then
        nextBeat=now+(titan and titan.left<=1 and rand:NextNumber(3,5) or .95)
        stomp()
    elseif current=="christmas" then
        nextBeat=now+rand:NextNumber(11,17)
        helpers.sound("bells",.06,rand:NextNumber(.95,1.08))
    else nextBeat=now+5 end
end
return EventFX
