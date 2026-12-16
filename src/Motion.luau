local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local Players=game:GetService("Players")
local p=Players.LocalPlayer
local C=require(R.Balance)
local S=require(R.Specimens)
local Style=require(R.RanchStyle)
local Models=require(R.Content.Models)
local Rig=require(R.Content.Rig)
local cutter=require(R.Cutter)
local W=workspace:WaitForChild("Expedition")
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local F={hatchLabels={}}
local N=require(R.Amount)
local rand=Random.new()
local function tween(obj,t,props)
    local anim=TS:Create(obj,TweenInfo.new(t,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),props)
    anim:Play()
    return anim
end
-- Preload once. Every one-shot owns its tail, even across a respawn or pickup.
local effects=Instance.new("SoundGroup",game.SoundService)
effects.Name="ExpeditionFX"
local compressor=Instance.new("CompressorSoundEffect",effects)
compressor.Threshold=-17
compressor.Ratio=3
compressor.Attack=.012
compressor.Release=.18
local bank={}
local preload={}
local lastCue={}
for key,id in C.Sounds do
    local source=Instance.new("Sound")
    source.Name=key
    source.SoundId="rbxassetid://"..id
    source.SoundGroup=effects
    local eq=Instance.new("EqualizerSoundEffect",source)
    eq.HighGain=key=="alert" and -6 or -13
    eq.MidGain=-2
    bank[key]=source
    table.insert(preload,source)
end
task.spawn(function() game.ContentProvider:PreloadAsync(preload) end)
local function playVoice(sound)
    sound.Ended:Once(function() sound:Destroy() end)
    sound:Play()
    -- Only reclaim failed loads. A slow or long playing sample may finish naturally.
    task.delay(15,function()
        if sound.Parent and (not sound.IsLoaded or not sound.IsPlaying) then sound:Destroy() end
    end)
end
function F.sound(key,volume,pitch)
    local source=bank[key]
    if not source then return end
    local now=os.clock()
    if now-(lastCue[key] or -1)<.085 then return end
    lastCue[key]=now
    local sound=source:Clone()
    sound.Volume=volume or (key=="coin" and .032 or .077)
    sound.PlaybackSpeed=pitch or 1
    sound.Parent=effects
    playVoice(sound)
end
local function part(pos,color,size)
    local t=Instance.new("Part")
    t.Size=size or V(.14,.14,.14)
    t.Color=hex(color)
    t.CFrame=CF(pos)
    t.CanCollide=false
    t.CanQuery=false
    t.CanTouch=false
    t.Anchored=true
    t.CastShadow=false
    t.Material=Enum.Material.Neon
    t.Parent=workspace
    return t
end
local function burst(pos,tint,n)
    if F.reduced then n=3 end
    local base=part(pos,tint)
    base.Transparency=1
    local emitter=S.particles(base,tint,0)
    emitter.Speed=NumberRange.new(6,14)
    emitter.SpreadAngle=Vector2.new(180,180)
    emitter:Emit(n)
    Debris:AddItem(base,1.4)
    local wave=part(pos-V(0,1.6,0),tint)
    wave.Shape=Enum.PartType.Cylinder
    wave.CFrame*=A(0,0,math.pi/2)
    tween(wave,.42,{Size=V(.07,10,10),Transparency=1})
    Debris:AddItem(wave,.44)
end
-- Shared per listener, including simultaneous mining on different deposits.
local mining=Instance.new("Folder",game.SoundService)
mining.Name="Mining"
local function sample(name,id,start,finish,loop)
    local snd=Instance.new("Sound")
    snd.Name=name
    snd.SoundId="rbxassetid://"..id
    snd.PlaybackRegionsEnabled=true
    snd.PlaybackRegion=NumberRange.new(start,finish)
    snd.Looped=loop or false
    snd.Volume=0
    local eq=Instance.new("EqualizerSoundEffect",snd)
    eq.HighGain=loop and -17 or -7
    eq.MidGain=loop and -6 or -1
    snd.Parent=mining
    return snd
end
local motor=sample("Motor",9114243723,1.15,3.35,true)
local fracture=sample("Fracture",9118582680,.91,1.24)
local rubble=sample("Rubble",9125869138,0,.49)
local shatter=sample("Break",9125392745,.49,1.38)
task.spawn(function() game:GetService("ContentProvider"):PreloadAsync(mining:GetChildren()) end)
local motorUntil,nextCrack,nextBreak=0,0,0
local tails={}
local function strike(source,volume,pitch)
    local snd=source:Clone()
    snd.SoundGroup=effects
    snd.Parent=mining
    snd.TimePosition=snd.PlaybackRegion.Min
    snd.Volume=volume*rand:NextNumber(.93,1.04)
    snd.PlaybackSpeed=pitch*rand:NextNumber(.96,1.045)
    tails[snd]=snd.Volume
    playVoice(snd)
end
local function drill(now,dt)
    for snd,level in tails do
        if not snd.Parent then
            tails[snd]=nil
        else
            local remaining=(snd.PlaybackRegion.Max-snd.TimePosition)/snd.PlaybackSpeed
            if remaining<.105 then snd.Volume=level*math.clamp(remaining/.105,0,1)^2 end
        end
    end
    if not motor.IsPlaying then return end
    local live=now<motorUntil
    local target=live and .083 or 0
    motor.Volume+=(target-motor.Volume)*(1-math.exp(-dt*(live and 29 or 24)))
    motor.PlaybackSpeed=.84+.012*math.sin(now*13)
    if not live and motor.Volume<.003 then motor:Stop() end
end
local function stageFor(hp,maximum)
    if hp=="0" then return 4 end
    if not N.less(N.scale(maximum,1,4),hp) then return 3 end
    if not N.less(N.scale(maximum,1,2),hp) then return 2 end
    if not N.less(N.scale(maximum,3,4),hp) then return 1 end
    return 0
end
local function contact(player,point,stage,advanced)
    local now=os.clock()
    if player==p then
        if stage==4 then motorUntil=0 else
            motorUntil=now+.34
            if not motor.IsPlaying then
                motor.Volume=0
                motor.TimePosition=motor.PlaybackRegion.Min
                motor:Play()
            end
        end
    end
    local volume=player==p and 1 or .42*math.clamp(1-(workspace.CurrentCamera.CFrame.Position-point).Magnitude/48,0,1)
    if volume==0 then return false end
    if stage==4 then
        if now<nextBreak then return false end
        nextBreak=now+.45
        nextCrack=math.max(nextCrack,now+.35)
        strike(shatter,.15*volume,.96)
        strike(rubble,.18*volume,.91)
        return true
    elseif advanced and now>=nextCrack then
        nextCrack=now+.35
        strike(fracture,(.09+.025*stage)*volume,1.19-.11*stage)
    end
    return false
end
local function chips(pos,count,tint,broken,k)
    local color=hex(tint)
    for i=1,count do
        local size=rand:NextNumber(.12,broken and .65 or .3)*k
        local angle=math.pi*2*i/count+rand:NextNumber(-.24,.24)
        local direction=V(math.sin(angle),0,math.cos(angle))
        local start=pos+direction*(broken and 1.65*k or 0)
        local shard=Instance.new("WedgePart")
        shard.Name="MineralShard"
        shard.Anchored=true
        shard.CastShadow=false
        shard.CanCollide=false
        shard.CanTouch=false
        shard.CanQuery=false
        shard.Material=Enum.Material.Slate
        shard.Color=color:Lerp(i%3==0 and hex("39283a") or hex("fff1d2"),rand:NextNumber(.17,.55))
        shard.Size=V(size*.63,size,size*1.35)
        shard.CFrame=CF(start)*A(angle,.8,angle*.3)
        shard.Parent=workspace
        local offset=direction*rand:NextNumber(.65,broken and 4.3 or 1.8)
        local peak=start+offset*.55+V(0,rand:NextNumber(.45,broken and 3.3 or 1.6),0)
        local fall=CF(start+offset-V(0,math.min(start.Y-.1,4),0))*A(angle+4,2,angle)
        tween(shard,.18,{CFrame=CF(peak)*A(angle+2,1.5,angle)})
        task.delay(.18,function()
            if shard.Parent then
                TS:Create(shard,TweenInfo.new(.3,Enum.EasingStyle.Quad,Enum.EasingDirection.In),{CFrame=fall,Transparency=1}):Play()
            end
        end)
        Debris:AddItem(shard,.52)
    end
    local dust=part(pos,"ffffff")
    dust.Transparency=1
    local e=Instance.new("ParticleEmitter",dust)
    e.Texture="rbxasset://textures/particles/smoke_main.dds"
    e.Lifetime=NumberRange.new(.28,.55)
    e.Rate=0
    e.Speed=NumberRange.new(2,broken and 12 or 6)
    e.Size=NumberSequence.new(.35,broken and 4.5 or 2.25)
    e.Transparency=NumberSequence.new(.48,1)
    e.Color=ColorSequence.new(color:Lerp(hex("fff1db"),.66))
    e.SpreadAngle=Vector2.new(110,110)
    e:Emit(F.reduced and 2 or broken and 15 or 4)
    Debris:AddItem(dust,1)
end
local actors={}
local guards={}
local poses={}
-- Tuned wood and plucked strings. Spread the same energy over a longer
-- resolving phrase for rare finds instead of stacking simultaneous accents.
local lastReward=-1
local function reward(grade)
    local now=os.clock()
    if now-lastReward<.48 then return end
    lastReward=now
    local rare=grade>=3
    F.sound("pluck",rare and .082 or .108,rare and .84 or 1)
    task.delay(.125,function() F.sound("wood",rare and .018 or .025,rare and 1.26 or 1.5) end)
    if rare then
        task.delay(.32,function() F.sound("pluck",.069,1.68) end)
        if grade>=5 then
            task.delay(.52,function() F.sound("wood",.015,2.1) end)
        end
    end
end
function F.chime(key)
    F.sound("tap",.062,.88)
    task.delay(.11,function() F.sound("wood",.021,key=="secured" and 1 or 1.26) end)
    if key=="milestone" then task.delay(.29,function() F.sound("pluck",.071,1.5) end) end
end
-- Break the shell into curved plates around the authored ellipsoid. The lid and
-- its crest leave together, side plates carry their spots, and the base cup stays
-- briefly. Debris runs past the reveal so it overlaps the creature pop.
local SHELL_X,SHELL_Y=1.69,1.98
-- Curved, tapered ribbons in world space. Keep the camera under player control.
local function ribbon(anchor,color,width,fade)
    local a,b=Instance.new("Attachment",anchor),Instance.new("Attachment",anchor)
    local beam=Instance.new("Beam")
    beam.Attachment0=a
    beam.Attachment1=b
    beam.FaceCamera=true
    beam.LightEmission=.84
    beam.LightInfluence=0
    beam.Color=ColorSequence.new(hex("fffdf0"),color)
    beam.Width0=width
    beam.Width1=0
    beam.Transparency=NumberSequence.new(fade)
    beam.Segments=10
    beam.Parent=anchor
    return beam,a,b
end
local function halo(center,normal,right,radius,color,life,ground)
    if F.reduced then return end
    local pivot=part(center,"ffffff")
    pivot.Transparency=1
    pivot.Name="HatchHalo"
    local up=normal:Cross(right).Unit
    pivot.CFrame=CFrame.fromMatrix(center,right,up,normal)
    for i=0,3 do
        local angle=i*math.pi/2
        local x=V(math.cos(angle),math.sin(angle),0)
        local y=V(-x.Y,x.X,0)
        local w=radius*(ground and .083 or .035)
        local beam,a,b=ribbon(pivot,color,w,.08)
        a.Axis=y
        b.Axis=-x
        a.Position=x*radius*.34
        b.Position=y*radius*.34
        beam.CurveSize0=radius*.188
        beam.CurveSize1=beam.CurveSize0
        beam.Width1=w*.18
        tween(a,life,{Position=x*radius})
        tween(b,life,{Position=y*radius})
        tween(beam,life,{CurveSize0=radius*.552,CurveSize1=radius*.552,Width0=0,Width1=0})
    end
    tween(pivot,life,{CFrame=pivot.CFrame*A(0,0,1.35)})
    Debris:AddItem(pivot,life+.04)
end
local function flare(center,radius,color,strong)
    if F.reduced then return end
    local view=workspace.CurrentCamera.CFrame
    local anchor=part(center,"ffffff")
    anchor.Name="HatchFlare"
    anchor.Transparency=1
    local toward=-view.LookVector
    anchor.CFrame=CFrame.fromMatrix(center,view.RightVector,view.UpVector,toward)
    local count=strong and 13 or 5
    local phase=rand:NextNumber(0,6.28)
    for i=1,count+4 do
        local star=i>count
        local angle=star and (i-count)*math.pi/2 or phase+6.283*i/count
        local dir=V(math.cos(angle),math.sin(angle),0)
        local width=radius*(star and .38 or strong and .28 or .2)
        local beam,a,b=ribbon(anchor,color,0,star and .02 or .16)
        local depth=V(0,0,star and radius*1.04 or radius*.52)
        local tip=dir*radius*(star and .83 or rand:NextNumber(1.38,strong and 3.2 or 2.15))
        a.Position=depth
        b.Position=depth+tip*.14
        tween(b,.19,{Position=depth+tip})
        tween(beam,.07,{Width0=width})
        task.delay(.075,function()
            if beam.Parent then
                tween(beam,.22,{Width0=0})
                if not star then tween(a,.24,{Position=depth+tip*.98}) end
            end
        end)
    end
    Debris:AddItem(anchor,.37)
    halo(center,toward,view.RightVector,radius*(strong and 2.4 or 1.65),color,.48,false)
end
local function smooth(x)
    x=math.clamp(x,0,1)
    return x*x*(3-2*x)
end
local function shatter(egg,cf,stretch,floor,hue,power,scale)
    local reduced=F.reduced
    local rings,sectors=reduced and 3 or 5,reduced and 6 or 10
    local cupTheta,lidTheta=.3*math.pi,.76*math.pi
    local folder=Instance.new("Folder")
    folder.Name="Eggshell"
    local tones={}
    for _,v in egg:GetChildren() do
        if v.Name=="Scale" then table.insert(tones,{cf:PointToObjectSpace(v.Position).Y/stretch.Y,v.Color}) end
    end
    local function tone(y)
        local best,gap=hue,math.huge
        for _,s in tones do
            local d=math.abs(s[1]-y)
            if d<gap then best,gap=s[2],d end
        end
        return best
    end
    local rotation=cf.Rotation
    local function surface(theta,phi)
        local s,c=math.sin(theta),math.cos(theta)
        local p=V(s*math.cos(phi)*SHELL_X,-c*SHELL_Y,s*math.sin(phi)*SHELL_X)
        local n=(rotation*(V(s*math.cos(phi)/SHELL_X,-c/SHELL_Y,s*math.sin(phi)/SHELL_X)/stretch)).Unit
        local up=(rotation*(V(c*math.cos(phi)*SHELL_X,s*SHELL_Y,c*math.sin(phi)*SHELL_X)*stretch)).Unit
        return cf*(p*stretch),n,up,p
    end
    local lid={frame=cf*CF(0,SHELL_Y*.88*stretch.Y,0),v=V(rand:NextNumber(-2,2),rand:NextNumber(15,19),rand:NextNumber(-2,2))*math.sqrt(scale),
        w=V(rand:NextNumber(-5,5),rand:NextNumber(-3,3),rand:NextNumber(6,9)*(rand:NextInteger(0,1)*2-1)),parts={}}
    local plates,cup={},{}
    local cells={}
    local thickness=.13*scale
    local function plate(theta,phi,dt,dp)
        local pos,n,up,localPos=surface(theta,phi)
        local right=up:Cross(n)
        local r=math.sin(theta)
        local shard=Instance.new("Part")
        shard.Name="Shard"
        shard.Anchored=true
        shard.CanCollide=false
        shard.CanQuery=false
        shard.CanTouch=false
        shard.CastShadow=false
        shard.Material=Enum.Material.SmoothPlastic
        local w=math.max(.18,r*SHELL_X*dp*(stretch.X+stretch.Z)*.5*rand:NextNumber(.9,1.04))
        local h=SHELL_Y*.9*dt*stretch.Y*rand:NextNumber(.92,1.06)
        shard.Size=V(w*.55,h*.59,thickness)
        shard.Color=tone(localPos.Y)
        -- A small roll breaks the regular grid into jagged edges.
        shard.CFrame=CFrame.fromMatrix(pos,right,up,n)*A(0,0,rand:NextNumber(-.2,.2))
        shard.Parent=folder
        local lining=Instance.new("Part")
        lining.Name="Lining"
        lining.Anchored=true
        lining.CanCollide=false
        lining.CanQuery=false
        lining.CanTouch=false
        lining.CastShadow=false
        lining.Material=Enum.Material.SmoothPlastic
        lining.Color=hex("fff6e4"):Lerp(hue,.22)
        lining.Size=shard.Size*V(.9,.9,.45)
        lining.Parent=folder
        return {part=shard,lining=lining,cf=shard.CFrame,n=n,attached={}}
    end
    local function cell(theta,phi)
        local ring=math.clamp(math.floor((theta-cupTheta)/(lidTheta-cupTheta)*rings)+1,1,rings)
        -- Odd rings are offset by half a plate.
        local sector=math.floor((phi%(2*math.pi))/(2*math.pi)*sectors-(ring%2)*.5)%sectors+1
        return cells[ring*100+sector]
    end
    -- Base cup stays upright in place.
    for j=1,sectors do
        local phi=(j-.5)/sectors*2*math.pi
        table.insert(cup,plate(cupTheta*.55,phi,cupTheta,2*math.pi/sectors))
    end
    for k=1,rings do
        local t0=cupTheta+(k-1)/rings*(lidTheta-cupTheta)
        local dt=(lidTheta-cupTheta)/rings
        for j=1,sectors do
            local phi=(j-.5+(k%2)*.5)/sectors*2*math.pi
            local q=plate(t0+dt*.5,phi,dt,2*math.pi/sectors)
            local out=(q.n*V(1,0,1))
            out=out.Magnitude>.01 and out.Unit or V(1,0,0)
            q.v=(out*rand:NextNumber(7,12.5)+V(0,rand:NextNumber(5.5,11)+k*.9,0))*math.sqrt(scale)
            q.w=V(rand:NextNumber(-11,11),rand:NextNumber(-7,7),rand:NextNumber(-11,11))
            cells[k*100+j]=q
            table.insert(plates,q)
        end
    end
    -- The lid is one rigid group, including its crest and decorations.
    local lidRings=reduced and 1 or 2
    for k=1,lidRings do
        local dt=(math.pi-lidTheta)/lidRings
        local count=k==lidRings and math.max(3,math.floor(sectors*.45)) or sectors
        for j=1,count do
            local q=plate(lidTheta+dt*(k-.5),(j-.5)/count*2*math.pi,dt,2*math.pi/count)
            q.offset=lid.frame:ToObjectSpace(q.cf)
            table.insert(lid.parts,q)
        end
    end
    -- Close the crown so the lid reads as one dome, not a ring.
    local crown=plate(math.pi,0,(math.pi-lidTheta)/lidRings,2*math.pi)
    crown.part.Shape=Enum.PartType.Cylinder
    local span=SHELL_X*math.sin((math.pi-lidTheta)/lidRings)*2.1*(stretch.X+stretch.Z)*.5
    crown.part.Size=V(thickness,span,span)
    crown.lining:Destroy()
    crown.lining=nil
    crown.part.CFrame=CF(surface(math.pi,0)-rotation.UpVector*thickness*.4)*rotation*A(0,0,math.pi/2)
    crown.offset=lid.frame:ToObjectSpace(crown.part.CFrame)
    table.insert(lid.parts,crown)
    -- Reuse the authored spots, glints and crest so the fragments keep the egg's identity.
    for _,v in egg:GetChildren() do
        if v.Name=="Scale" then continue end
        local p=cf:PointToObjectSpace(v.Position)/stretch
        local theta=math.acos(math.clamp(-p.Y/SHELL_Y,-1,1))
        local phi=math.atan2(p.Z,p.X)
        v.Parent=folder
        if theta>=lidTheta or p.Y>SHELL_Y*.7 then
            table.insert(lid.parts,{part=v,offset=lid.frame:ToObjectSpace(v.CFrame),attached={}})
        elseif theta<cupTheta then
            table.insert(cup,{part=v,cf=v.CFrame,attached={}})
        else
            local host=cell(theta,phi)
            if host then table.insert(host.attached,{v,host.cf:ToObjectSpace(v.CFrame)}) else v:Destroy() end
        end
    end
    folder.Parent=workspace
    local gravity=V(0,-58*math.sqrt(scale),0)
    local rest=floor+thickness*.5+.04
    local life=reduced and .44 or .76
    local function spin(w,dt)
        local m=w.Magnitude
        if m<1e-3 then return CFrame.identity end
        return CFrame.fromAxisAngle(w/m,m*dt)
    end
    local function place(q,cfNow,fade)
        q.part.CFrame=cfNow
        if q.lining then
            q.lining.CFrame=cfNow*CF(0,0,-thickness*.42)
            q.lining.Transparency=fade
        end
        q.part.Transparency=fade
        for _,a in q.attached do
            a[1].CFrame=cfNow*a[2]
            a[1].Transparency=fade
        end
    end
    task.spawn(function()
        local t=0
        while t<life and folder.Parent do
            local dt=math.min(game:GetService("RunService").RenderStepped:Wait(),1/30)
            t+=dt
            local fade=.14+.86*smooth((t-.05)/(life-.05))
            for _,q in plates do
                q.v+=gravity*dt
                local pos=q.cf.Position+q.v*dt
                if pos.Y<rest and q.v.Y<0 then
                    pos=V(pos.X,rest,pos.Z)
                    q.v=V(q.v.X*.5,math.abs(q.v.Y)>3 and -q.v.Y*.3 or 0,q.v.Z*.5)
                    q.w*=.45
                end
                q.cf=CF(pos)*spin(q.w,dt)*q.cf.Rotation
                place(q,q.cf,fade)
            end
            lid.v+=gravity*dt
            local pos=lid.frame.Position+lid.v*dt
            if pos.Y<rest+.32*scale and lid.v.Y<0 then
                pos=V(pos.X,rest+.32*scale,pos.Z)
                lid.v=V(lid.v.X*.5,math.abs(lid.v.Y)>3 and -lid.v.Y*.28 or 0,lid.v.Z*.5)
                lid.w*=.4
            end
            lid.frame=CF(pos)*spin(lid.w,dt)*lid.frame.Rotation
            for _,q in lid.parts do place(q,lid.frame*q.offset,fade) end
            -- The cup settles with a short damped rock, then sinks away.
            local rock=math.sin(t*19)*math.exp(-t*5)*.09
            local sink=math.clamp((t-life*.5)/(life*.5),0,1)
            for _,q in cup do place(q,CF(0,-sink*.5*scale,0)*CF(cf.Position)*A(rock,0,rock*.6)*CF(-cf.Position)*q.cf,fade) end
        end
        folder:Destroy()
    end)
end
local hitSlot=0
local hits={}
local hitLayer=Instance.new("ScreenGui")
hitLayer.Name="DrillHits"
hitLayer.IgnoreGuiInset=true
hitLayer.ResetOnSpawn=false
hitLayer.DisplayOrder=3
hitLayer.Parent=p.PlayerGui
function F.hit(player,pos,id,hp,damage,crit,luck,duration,power,revealTint,echo,deadline,size,mutation,rarity,eggSize)
    if (workspace.CurrentCamera.CFrame.Position-pos).Magnitude>100 then return end
    local tint=C.Rocks[id][6]
    local k=(1+(C.Rocks[id][2]-1)*.056)*C.EggSizes[eggSize][3]
    local actor=actors[player]
    local point=pos
    if actor then
        local delta=actor.root.Position-pos
        if delta.Magnitude>.1 then point=pos+delta.Unit*(2.85*k) end
        actor.untilTime=os.clock()+.31
        actor.impact=os.clock()
        actor.target=point
    end
    local maximum=C.Rocks[id][3]
    local stage=stageFor(hp,maximum)
    local advanced=stage>0 and (stage==4 or stage>stageFor(N.add(hp,damage),maximum))
    local audible=contact(player,point,stage,advanced)
    if player==p then
        local touch=part(point,crit and "ffae47" or "fff4be",V(.22,.22,.22))
        touch.Shape=Enum.PartType.Ball
        tween(touch,.14,{Size=V(.72,.72,.72),Transparency=1})
        Debris:AddItem(touch,.17)
        hitSlot=hitSlot%4+1
        local side=hitSlot%2==1 and 1 or -1
        local high=hitSlot>2
        local gui=Instance.new("Frame",hitLayer)
        gui.BackgroundTransparency=1
        gui.Size=UDim2.fromOffset(0,0)
        gui.Visible=false
        local sizing=Instance.new("UIScale",gui)
        hits[gui]={pos=pos,scale=sizing,expires=os.clock()+.53}
        local number=Instance.new("TextLabel",gui)
        number.AnchorPoint=Vector2.new(.5,.5)
        number.Size=UDim2.fromOffset(echo and 166 or 112,crit and 41 or 31)
        number.BackgroundTransparency=1
        number.Font=Enum.Font.FredokaOne
        number.TextColor3=hex(crit and "ff552b" or "ffffff")
        number.TextScaled=true
        number.Text=(echo and "ECHO -" or "-")..N.fmt(damage)..(crit and "!" or "")
        local border=Instance.new("UIStroke",number)
        border.Color=hex("201527")
        border.Thickness=crit and 3.6 or 2.9
        local pop=Instance.new("UIScale",number)
        pop.Scale=.52
        TS:Create(pop,TweenInfo.new(.135,Enum.EasingStyle.Back),{Scale=1}):Play()
        -- Screen-space lanes stay separated even when the camera rotates.
        local x=side*((echo and 155 or 113)+(high and 23 or 0))
        local y=high and -61 or 4
        number.Position=UDim2.new(.5,x,.5,y)
        tween(number,.53,{Position=UDim2.new(.5,x+side*rand:NextNumber(13,27),.5,y-50)})
        local fade=TweenInfo.new(.18,Enum.EasingStyle.Quad,Enum.EasingDirection.In,0,false,.33)
        TS:Create(number,fade,{TextTransparency=1}):Play()
        TS:Create(border,fade,{Transparency=1}):Play()
    end
    if echo then burst(pos,"62ffff",8) end
    if advanced then
        local origin=stage==4 and pos+V(0,2.7*k-2,0) or point
        chips(origin,F.reduced and 2 or stage==4 and 21 or 3+stage,tint,stage==4,k)
    end
    if hp~="0" then return end
    local egg=require(R.EggArt).egg(id)
    local base=pos-V(0,2,0)
    local scale=k
    local giant=size==4
    local peak=giant and math.min(4,3.12+power*.055+math.log(luck,2)*.12+(mutation>1 and .18 or 0)) or size==3 and 1.84 or 1.44
    local accent=hex(revealTint)
    -- One label counts up to the preselected server result. Intermediate
    -- numbers are animation frames and never trigger additional draws.
    local palette={"fff4c2","86ff86","ffe443","ff9842","c184ff","ff74b6","fff379"}
    local stage,shown,lastTick,lastSound=1,1,-1,-1
    local exceptional=luck>=50
    local nextFlare,risen=0,false
    if exceptional then peak=math.max(peak,math.min(2.85,(luck==100 and 2.45 or 2.14)/scale)) end
    local climbStart=math.max(.42,2.4-.68*math.log(luck,2))
    local fortune=hex(palette[1])
    local lastChange=-1
    local away=V()
    if (giant or exceptional) and actor then
        local delta=(base-actor.root.Position)*V(1,0,1)
        if delta.Magnitude>.01 then
            away=delta.Unit*math.clamp(scale*peak*2.35+1-delta.Magnitude,0,4)
        end
    end
    local ref={}
    for _,v in egg:GetChildren() do table.insert(ref,{v,v.Size,v.Position,v.CFrame.Rotation,v.Color}) end
    local dot=part(pos,tint)
    dot.Transparency=1
    local gui=Instance.new("BillboardGui",dot)
    gui.AlwaysOnTop=true
    local screen
    if player==p then
        screen=Instance.new("ScreenGui")
        screen.IgnoreGuiInset=true
        screen.Name="HatchLuck"
        screen.DisplayOrder=3
        screen.ResetOnSpawn=false
        screen.Parent=p.PlayerGui
        gui.Enabled=false
    end
    local text=Instance.new("TextLabel",screen or gui)
    text.Size=UDim2.fromScale(1,1)
    text.BackgroundTransparency=1
    text.Font=Enum.Font.FredokaOne
    text.TextScaled=true
    if screen then F.hatchLabels[text]=true end
    text.Text="×1 Luck"
    Instance.new("UIStroke",text).Thickness=2.4
    local light=Instance.new("PointLight",dot)
    light.Range=12
    light.Brightness=0
    local function ripple(strength)
        if F.reduced then return end
        halo(base+V(0,.18,0),V(0,1,0),V(1,0,0),4.6*strength*math.sqrt(scale),fortune,.52,true)
        for i=1,14 do
            local angle=i*math.pi/7
            local dir=V(math.cos(angle),0,math.sin(angle))
            local cf=CF(base+dir*1.1+V(0,.15,0))*A(0,-angle,0)
            local w=part(cf.Position,fortune:ToHex(),V(.16,.11,1))
            w.CFrame=cf
            tween(w,.38,{CFrame=cf+dir*(2.65*strength),Size=V(.07,.04,2*strength),Transparency=1})
            Debris:AddItem(w,.4)
            if i%2==0 then
                local puff=part(cf.Position,"fff3cc",V(.6,.52,.62))
                puff.Shape=Enum.PartType.Ball
                puff.Transparency=.28
                tween(puff,.43,{Position=cf.Position+dir*2.35+V(0,.47,0),Size=V(1.3,1,1.3),Transparency=1})
                Debris:AddItem(puff,.46)
            end
        end
    end
    local start=deadline-duration
    local pulse=Instance.new("UIScale",text)
    if not screen then
        text.AnchorPoint=Vector2.new(.5,.5)
        text.Position=UDim2.fromScale(.5,.5)
    end
    local nextBeat,nextPop=1,1
    local beats={.025,.61,1.23}
    local pops={.96,1.31,1.61,1.86,2.07,2.24,2.38,2.49}
    local charged=false
    local orbit={}
    if not F.reduced and power>=2 then
        for i=1,math.floor(4+power*2+(exceptional and 7 or 0)) do
            local star=part(base,"fff6b8")
            star.Transparency=1
            table.insert(orbit,star)
        end
    end
    local cracks={}
    -- Zigzag cracks follow the shell, grow in on each beat and glow with the reveal tint.
    local function fissure(azimuth,lift,count,born)
        for j=1,count do
            local y=lift+(j-2.8)*.31
            local r=SHELL_X*math.sqrt(math.max(.05,1-(y/SHELL_Y)^2))
            local v=part(pos,"552b25",V(.067,.41,.075))
            v.Material=Enum.Material.SmoothPlastic
            local cf=A(0,azimuth+(j%2)*.06,0)*CF(0,y,r+.012)*A(-y*.42,0,(-1)^j*.65)
            table.insert(cracks,{v,cf,v.Size,born})
        end
    end
    local fissures={[2]={0,0,5},[3]={.95,.15,5}}
    local splits={[3]={-1.2,.35,5},[6]={2.4,.2,6},[8]={-2.6,.55,5}}
    local breakAt,last
    local function crack(cf,stretch,grow,hue,power)
        breakAt=true
        for _,q in cracks do q[1]:Destroy() end
        table.clear(cracks)
        local center=cf.Position
        -- Fragments keep the authored shell palette under a light reveal tint, not the white-hot flash.
        for _,q in ref do q[1].Color=q[5]:Lerp(hue,q[1].Name=="Speckle" and .08 or .26) end
        shatter(egg,cf,stretch,base.Y,hue,power,(stretch.X+stretch.Y)*.5)
        for _,v in egg:GetChildren() do v.Transparency=1 end
        local glow=hue:Lerp(hex("ffffff"),.35)
        local core=part(center,glow:ToHex(),V(1,1,1)*1.9*grow)
        core.Shape=Enum.PartType.Ball
        core.Transparency=.04
        tween(core,.42,{Size=V(1,1,1)*4.6*grow,Transparency=1})
        Debris:AddItem(core,.45)
        flare(center,grow*2.35,glow,true)
        halo(base+V(0,.23,0),V(0,1,0),V(1,0,0),7.2*math.sqrt(grow),glow,.72,true)
        ripple(1.45+power*.19)
        burst(center,hue:ToHex(),17+power*4)
        if audible then
            F.sound("crack",.119,giant and .8 or rand:NextNumber(.94,1.02))
            F.sound("tap",.055,.74)
        end
    end
    while true do
        local now=workspace:GetServerTimeNow()
        if now>=deadline then break end
        -- Extra time for exceptional rolls is spent holding the charged silhouette.
        local elapsed=math.max(0,now-start)
        local sec=elapsed<2.45 and elapsed or 2.45+(elapsed-2.45)*1.55/(duration-2.45)
        local previous=stage
        local u=math.clamp((sec-climbStart)/math.max(.01,2.45-climbStart),0,1)
        local value=math.floor(1+(luck-1)*u^1.75+.00001)
        local changed=value~=shown
        if changed then
            shown=value
            while C.Luck[stage+1] and value>=C.Luck[stage+1][1] do stage+=1 end
            text.Text=string.format("×%d Luck",shown)
            fortune=hex(palette[stage])
            if sec-lastTick>.105 or value==luck then
                lastTick=sec
                if audible and player==p and sec-lastSound>.21 and math.abs(sec-1.23)>.12 and math.abs(sec-.61)>.12 then
                    lastSound=sec
                    F.sound("tap",.035,.76+u*.42)
                end
            end
            if stage~=previous then
                lastChange=sec
                if value==luck and exceptional then
                    ripple(2)
                    burst(dot.Position,fortune:ToHex(),luck==100 and 42 or 28)
                end
            end
        end
        local beat=math.max(0,1-(sec-lastChange)/.31)
        local tickPulse=math.max(0,1-(sec-lastTick)/.095)
        pulse.Scale=1+(F.reduced and 0 or (.2+(exceptional and .11 or 0))*math.sin(beat*math.pi)+.065*tickPulse)
        local intensity=math.max(stage-1,power*math.clamp((sec-1.82)/1.48,0,1))
        if beats[nextBeat] and sec>=beats[nextBeat] then
            ripple(1.16-nextBeat*.1)
            if audible then
                if nextBeat==1 then
                    F.sound("air",.052,1.28)
                else
                    local pitch=.83+nextBeat*.04+rand:NextNumber(-.02,.02)
                    F.sound("impact",.34,pitch)
                    F.sound("tap",.051,pitch*.76)
                    lastSound=sec
                end
            end
            local f=fissures[nextBeat]
            if f then fissure(f[1],f[2],f[3],sec) end
            nextBeat+=1
        end
        if pops[nextPop] and sec>=pops[nextPop] then
            if audible and nextPop==6 and sec-lastSound>.16 then F.sound("tap",.049,1.08) end
            if not F.reduced and intensity>=.9 and nextPop%2==0 then
                local count=math.ceil(2+intensity*1.5)
                for j=1,count do
                    local angle=math.pi*2*j/count+sec
                    local dir=V(math.sin(angle),0,math.cos(angle))
                    local spark=part(base+dir*(2.5+intensity*.44)+V(0,.35,0),j%2==0 and accent:ToHex() or fortune:ToHex(),V(.15,.43,.15))
                    if mutation==3 then spark.CFrame*=A(0,0,.785) end
                    tween(spark,.52,{Position=spark.Position+V(0,2.4+nextPop*.4,0)-dir*.68,Transparency=1})
                    Debris:AddItem(spark,.56)
                end
            end
            local f=splits[nextPop]
            if f and not breakAt then
                fissure(f[1],f[2],f[3],sec)
                if audible and nextPop==3 then F.sound("crack",.051,1.09) end
            end
            nextPop+=1
        end
        local jump,squash=0,0
        for i,b in beats do
            local u=(sec-b)/(({.585,.62,.47})[i])
            if u>=0 and u<1 then
                jump=4*u*(1-u)*(2.54-i*.43)*math.sqrt(scale)
                squash=math.sin(math.pi*u)*.18-.27*math.exp(-u*14)-.21*math.exp((u-1)*15)
            end
        end
        local build=smooth((sec-.64)/2.16)
        local charge=smooth((sec-2.28)/.52)
        local hold=math.clamp((sec-2.75)/1.07,0,1)
        local flash=smooth((sec-3.68)/.14)
        local hue=fortune:Lerp(accent,.24+.65*charge)
        if luck>=5 then
            hue=hue:Lerp(hex("ff52ce"),smooth((sec-1.42)/.55))
            hue=hue:Lerp(hex("24eaff"),smooth((sec-2.25)/.29))
        end
        if mutation==5 then hue=hue:Lerp(Color3.fromHSV((sec*.31)%1,.74,1),.26*charge) end
        local swell=.34*smooth((sec-.54)/.38)+.32*smooth((sec-1.28)/.37)+.34*smooth((sec-1.96)/.43)
        local windup=smooth((sec-3.42)/.28)*(1-flash)
        local grow=scale*(1+swell*(peak-1)+.054*beat+.045*math.sin(hold*math.pi*5)*charge-.15*windup+.085*flash)
        local stretch=V(1-squash*.48+.11*windup,1+squash-.19*windup,1-squash*.48+.11*windup)*grow
        local tilt=math.sin(sec*9.3)*(.17-.1*charge)+math.sin(sec*42)*.045*build*(1-windup)
        local lift=smooth((sec-1.8)/.85)*(exceptional and 1.48 or .68)
        local cf=CF(base+away*swell+V(0,2*stretch.Y+jump+lift+.34*math.max(0,1-sec*10),0))*
            A(0,.17*id+sec*.87+build*2.7,F.reduced and 0 or tilt)
        if not breakAt and sec>=2.44 and sec<3.69 and now>=nextFlare then
            nextFlare=now+(exceptional and .315 or .41)
            flare(cf.Position,grow*1.95,hue,false)
        end
        if not risen and sec>=2.45 then
            risen=true
            if audible then F.sound("air",.088,.97) end
        end
        last={cf,stretch,grow,hue}
        if not breakAt then
            for _,q in ref do
                local v=q[1]
                v.Size=q[2]*stretch
                v.CFrame=cf*CF(q[3]*stretch)*q[4]
                local heat=F.reduced and .35 or .82
                local blend=build*(v.Name=="Speckle" and .18 or .56)
                v.Color=q[5]:Lerp(hue,blend+(1-blend)*charge*heat):Lerp(hex("fffee8"),flash*heat)
                if charge>.72 and not F.reduced and v.Name=="Scale" then v.Material=Enum.Material.Neon end
            end
        end
        if build>0 then
            for i,star in orbit do
                local angle=sec*2.7+math.pi*2*i/#orbit
                local dir=V(math.sin(angle)*2.12,math.sin(angle*2+sec)*1.12,math.cos(angle)*2.12)
                local radius=(.065+math.sin(sec*9+i)*.037)*grow
                star.Size=V(radius,radius*1.55,radius)
                star.CFrame=CF(cf.Position+dir*grow)*A(.2,-angle,.785)
                star.Color=i%2==0 and hex("fff6cc") or fortune
                star.Transparency=math.max(1-build,flash)
            end
        end
        local glow=math.max(build*.9,charge)
        local seam=hex("552b25"):Lerp(hue:Lerp(hex("ffffff"),flash*.6),glow)
        for _,q in cracks do
            local open=math.clamp((sec-q[4])/.12,0,1)
            q[1].Size=q[3]*V(1+glow*.5,open,1)*math.min(stretch.X,stretch.Y)
            q[1].CFrame=cf*CF(q[2].Position*stretch)*q[2].Rotation
            q[1].Color=seam
            if glow>.15 and q[1].Material~=Enum.Material.Neon then q[1].Material=Enum.Material.Neon end
        end
        if not egg.Parent and not breakAt then egg.Parent=workspace end
        dot.Position=cf.Position+V(0,stretch.Y*2.15+1.09,0)
        if screen then
            local camera=workspace.CurrentCamera
            local projected=camera:WorldToViewportPoint(dot.Position)
            local view=camera.ViewportSize
            local center=camera:WorldToViewportPoint(cf.Position)
            text.Visible=center.Z>0 and center.X>0 and center.X<view.X
            text.AnchorPoint=Vector2.new(.5,.5)
            local width=math.min(163+stage*5,view.X*.65)
            text.Size=UDim2.fromOffset(width,math.min(32+build*5,view.Y*.075))
            text.Position=UDim2.fromOffset(math.clamp(projected.X,width/2,view.X-width/2),math.max(math.min(161,view.Y*.28),projected.Y))
        end
        if breakAt then text.Visible=false end
        light.Color=hue
        light.Range=12+intensity*2
        light.Brightness=F.reduced and 0 or build*(.62+intensity*.26)+flash*(1.9+intensity*.38)+beat*.37
        if charged then light.Brightness=F.reduced and 0 or (2.6+intensity*.45)*math.exp(-(sec-charged)*5.5) end
        gui.Size=UDim2.fromOffset(149+build*23,29+build*6)
        text.TextColor3=fortune:Lerp(hex("ffffff"),beat*.68)
        if not charged and now>=deadline-.155 then
            charged=sec
            crack(cf,stretch,grow,hue,power)
        end
        game:GetService("RunService").RenderStepped:Wait()
    end
    -- A skipped frame near the deadline must still break the shell, never just remove it.
    if not charged and last and egg.Parent then crack(last[1],last[2],last[3],last[4],power) end
    for _,star in orbit do star:Destroy() end
    for _,q in cracks do q[1]:Destroy() end
    if screen then F.hatchLabels[text]=nil screen:Destroy() end
    dot:Destroy()
    egg:Destroy()
end
function F.gain(amount,level)
    local root=p.Character and p.Character.PrimaryPart
    if not root then return end
    local obj=part(root.Position+workspace.CurrentCamera.CFrame.RightVector*(rand:NextNumber(2.2,3.8)*(rand:NextInteger(0,1)*2-1)),"ffffff")
    obj.Transparency=1
    local gui=Instance.new("BillboardGui",obj)
    gui.AlwaysOnTop=false
    gui.Size=UDim2.fromOffset(78,33)
    local icon=Instance.new("ImageLabel",gui)
    icon.BackgroundTransparency=1
    icon.Image=R.Library.Icons:GetAttribute("Speed")
    icon.ScaleType=Enum.ScaleType.Fit
    icon.Size=UDim2.fromScale(.39,1)
    local label=Instance.new("TextLabel",gui)
    label.Size=UDim2.fromScale(.61,.86)
    label.Position=UDim2.fromScale(.39,.07)
    label.Font=Enum.Font.FredokaOne
    label.BackgroundTransparency=1
    label.TextScaled=true
    label.TextColor3=hex(level>6 and "ffe825" or "62ffff")
    label.Text="+"..N.fmt(amount)
    local outline=Instance.new("UIStroke",label)
    outline.Thickness=3
    tween(gui,.23,{Size=UDim2.fromOffset(139+level*3,63)})
    tween(obj,1.17,{Position=obj.Position+V(0,5,0)})
    task.delay(.67,function()
        tween(icon,.42,{ImageTransparency=1})
        tween(label,.42,{TextTransparency=1})
        tween(outline,.42,{Transparency=1})
    end)
    Debris:AddItem(obj,1.18)
end
function F.upgrade(player,kind,slot)
    local pen=W.Pens:FindFirstChild(tostring(slot))
    local root=player.Character and player.Character.PrimaryPart
    if not root or not pen then return end
    local ranch=kind=="Ranch"
    local mill=kind=="Mill"
    local center=ranch and pen.Gate.Position or mill and pen.Mill.Belt.Position or root.Position
    if (center-workspace.CurrentCamera.CFrame.Position).Magnitude>115 then return end
    burst(center+V(0,2,0),"ffda35",33)
    if F.reduced or not (ranch or mill) then return end
    local cam=workspace.CurrentCamera
    local saved=cam.FieldOfView-(F.runFov or 0)
    if player==p then
        if ranch and (root.Position-center).Magnitude<33 and cam.CameraType==Enum.CameraType.Custom then
            local old=cam.CFrame
            local target=pen.Lawn.Position
            cam.CameraType=Enum.CameraType.Scriptable
            tween(cam,.34,{CFrame=CF(target+V(8,19,-33),target)})
            task.delay(1.13,function()
                if cam.CameraType~=Enum.CameraType.Scriptable then return end
                tween(cam,.27,{CFrame=old}).Completed:Wait()
                cam.CameraType=Enum.CameraType.Custom
            end)
        end
        F.zooming=true
        tween(cam,.22,{FieldOfView=saved-6})
        task.delay(.24,function()
            tween(cam,.53,{FieldOfView=saved}).Completed:Wait()
            F.zooming=false
        end)
    end
    task.wait(.11)
    local decor=pen:FindFirstChild("Decor")
    if not decor then return end
    for _,v in decor:GetDescendants() do
        if v:IsA("BasePart") and (v.Name=="Power")==mill then
            local cf=v.CFrame
            v.CFrame-=V(0,3.8,0)
            task.delay((cf.Position-center).Magnitude*.017,function()
                if not v.Parent then return end
                TS:Create(v,TweenInfo.new(.48,Enum.EasingStyle.Back),{CFrame=cf}):Play()
                if v.Name=="Socket" then burst(cf.Position+V(0,1.7,0),"72ff99",10) end
            end)
        end
    end
end
function F.alert(zone,caught)
    guards[zone]=os.clock()+(caught and .4 or .75)
end
local function clean(player)
    local a=actors[player]
    if not a then return end
    if a.top then a.top:Destroy() a.bottom:Destroy() end
    a.model:Destroy()
    if a.ik then a.ik:Destroy() end
    if a.left then a.left:Destroy() end
    actors[player]=nil
end
Players.PlayerRemoving:Connect(clean)
local function actor(player,root,h)
    local tier=player:GetAttribute("Tier") or 1
    local id=player:GetAttribute("Carry")
    local model=id and Models.clone(C.Animals[id][1]) or cutter(tier)
    local sizeId=player:GetAttribute("CarrySize") or 2
    local height=2.85*C.Sizes[sizeId][2]
    if id then
        model:ScaleTo(height/model:GetExtentsSize().Y)
        for _,part in model:GetDescendants() do
            if part:IsA("BasePart") and part.Name~="Bounds" then Models.finish(part,player:GetAttribute("Variant")) end
        end
    end
    if not id then model:ScaleTo(.70) end
    model.Parent=workspace
    local a={model=model,sizeId=sizeId,height=height,tier=tier,id=id,root=root,start=os.clock(),spin=0,rpm=0,untilTime=0}
    local upper=root.Parent:FindFirstChild("RightUpperArm")
    local hand=root.Parent:FindFirstChild("RightHand")
    if hand and upper then
        local target=Instance.new("Attachment",root)
        target.Position=id and V(.88,2.4,-.66) or V(1.52,-.37,-1.44)
        local ik=Instance.new("IKControl")
        ik.Type=Enum.IKControlType.Position
        ik.ChainRoot=upper
        ik.EndEffector=hand
        ik.Target=target
        ik.SmoothTime=id and .08 or .055
        if not id then
            local elbow=Instance.new("Attachment",root)
            elbow.Position=V(2,-1,.6)
            ik.Pole=elbow
            ik.Destroying:Connect(function() elbow:Destroy() end)
            a.wrist=hand
        end
        ik.Weight=id and .92 or 1
        a.handTarget=target
        ik.Parent=h
        a.ik=ik
        ik.Destroying:Connect(function() target:Destroy() end)
    end
    if id then
        local left=root.Parent:FindFirstChild("LeftUpperArm")
        local palm=root.Parent:FindFirstChild("LeftHand")
        if left and palm then
            local anchor=Instance.new("Attachment",root)
            anchor.Position=V(-.88,2.4,-.66)
            local ik=Instance.new("IKControl")
            ik.Type=Enum.IKControlType.Position
            ik.ChainRoot=left
            ik.EndEffector=palm
            ik.Target=anchor
            ik.Parent=h
            ik.Destroying:Connect(function() anchor:Destroy() end)
            a.left=ik
        end
        local variant=player:GetAttribute("Variant") or 1
        if variant>1 then
            local glow=Instance.new("Highlight",model)
            glow.FillColor=hex(C.Mutations[variant][3])
            glow.OutlineColor=glow.FillColor
            glow.FillTransparency=.5
            glow.DepthMode=Enum.HighlightDepthMode.Occluded
        end
    end
    a.trail=player:GetAttribute("Trail") or 0
    a.variant=player:GetAttribute("Variant")
    if a.trail>0 then
        local spec=C.Trails[a.trail]
        a.top=Instance.new("Attachment",root)
        a.bottom=Instance.new("Attachment",root)
        a.top.Position=V(0,.66,.55)
        a.bottom.Position=V(0,-1.23,.55)
        local tr=Instance.new("Trail",a.top)
        tr.Attachment0=a.top
        tr.Attachment1=a.bottom
        tr.LightEmission=.7
        tr.Lifetime=.32+a.trail*.07
        tr.FaceCamera=true
        tr.WidthScale=NumberSequence.new(1,0)
        tr.Transparency=NumberSequence.new(.2,1)
        local color=hex(spec[5])
        local seq={}
        for i=0,6 do
            local c=a.trail==6 and Color3.fromHSV(i/6,.86,1) or color:Lerp(hex("ffffff"),i%2*.6)
            table.insert(seq,ColorSequenceKeypoint.new(i/6,c))
        end
        tr.Color=ColorSequence.new(seq)
        if a.trail>=3 then S.particles(a.bottom,spec[5],4) end
    end
    actors[player]=a
    return a
end
local function updateActor(player,now,dt)
    local char=player.Character
    local root=char and char:FindFirstChild("HumanoidRootPart")
    local h=char and char:FindFirstChildOfClass("Humanoid")
    if not root or not h or h.Health<=0 then clean(player) return end
    local a=actors[player]
    if not a or a.root~=root or a.trail~=(player:GetAttribute("Trail") or 0) or a.variant~=player:GetAttribute("Variant") or a.sizeId~=(player:GetAttribute("CarrySize") or 2) or a.id~=player:GetAttribute("Carry") or a.tier~=(player:GetAttribute("Tier") or 1) then
        clean(player)
        a=actor(player,root,h)
    end
    local training=(player==p and F.localTraining or player~=p and player:GetAttribute("Training")==true) and not a.id
    if a.stowed~=training then
        a.stowed=training
        if a.ik then a.ik.Enabled=not training end
        if training then a.model.Parent=nil else a.model.Parent=workspace end
    end
    if training then return end
    local running=h.MoveDirection.Magnitude>.15
    local bob=math.sin(now*(running and 13 or 3))*(running and .13 or .045)
    local t=now-a.start
    if a.id then
        a.model:PivotTo(root.CFrame*CF(0,2.425+a.height*.5+bob,-.4)*A(0,math.sin(now*2)*.25,bob*.45))
        return
    end
    local stroke=a.pet and now-a.petStart
    if stroke and stroke<1.17 and a.pet.Parent and not running then
        local reach=root.CFrame:PointToObjectSpace(a.pet:GetPivot().Position)
        if reach.Magnitude<10 and a.handTarget then
            -- Only the right arm reaches. No body animation or root constraint.
            a.model.Parent=nil
            local weight=math.clamp(math.min(stroke,1.17-stroke)/.19,0,1)
            local target=V(math.clamp(reach.X*.55,.18,1.8),math.clamp(reach.Y+.45,-.66,.35)+.21*math.cos(stroke*15),-1.78)
            a.handTarget.Position=V(1.52,-.37,-1.44):Lerp(target,weight)
            return
        end
    end
    if a.pet then
        a.pet=nil
        a.model.Parent=workspace
        a.start=now
        t=0
    end
    local drilling=a.untilTime>now
    a.rpm+=((drilling and 1 or 0)-a.rpm)*(1-math.exp(-dt*(drilling and 13 or 6)))
    a.spin+=dt*a.rpm*(22+a.tier*9)
    local inspect=not running and not drilling and math.clamp(1-math.abs(t%10-8)*1.6,0,1) or 0
    local raise=math.max(0,1-t*4)^2
    local velocity=root.CFrame:VectorToObjectSpace(root.AssemblyLinearVelocity)
    local speed=math.clamp(Vector2.new(velocity.X,velocity.Z).Magnitude/28,0,1.35)
    a.stride=(a.stride or 0)+dt*(5+speed*6)
    a.run=(a.run or 0)+(speed-(a.run or 0))*(1-math.exp(-dt*9))
    local walk=a.run*(1-a.rpm*.85)
    local swing=math.sin(a.stride)*walk
    local rise=math.sin(a.stride*2-.5)*walk
    local hand=V(1.42+.1*walk+.057*swing,-.35+math.sin(t*2.8)*.047+.12*rise+inspect*.2-raise*.24,
        -1.08-.32*a.rpm+.18*swing+.09*inspect)
    local yaw,pitch=0,0
    if a.target and a.rpm>.01 then
        local d=root.CFrame:PointToObjectSpace(a.target)-hand
        pitch=math.clamp(math.atan2(d.Y-.8,math.max(1,Vector2.new(d.X,d.Z).Magnitude)),-.61,.14)
        yaw=math.clamp(math.atan2(-d.X,math.max(1,-d.Z)),-.27,.48)
    end
    local recoil=math.exp(-24*(now-(a.impact or -1)))
    if not F.reduced then hand+=V(0,math.sin(now*73)*a.rpm*.009,.135*recoil+math.cos(now*53)*a.rpm*.015) end
    if a.handTarget then a.handTarget.Position=hand end
    -- IK guides the pose. Bind the grip to the animated hand, including rig and stride offsets.
    local wrist=a.wrist and a.wrist.Position or root.CFrame*hand
    local follow=math.clamp(velocity.X*.004,-.12,.12)
    local grip=CF(wrist)*root.CFrame.Rotation*A(0,yaw*a.rpm+.075*inspect-.07*walk-follow,0)
        *A(-.102+pitch*a.rpm+.12*inspect-.27*raise-.07*walk+.058*rise+.015*math.sin(2.8*t-.7)+.035*recoil,
            -.018+.038*swing,-.09-.12*inspect-.065*swing)
    local pos=grip*CF(0,1.08*.70,-1.98*.70)
    a.model:PivotTo(pos)
    a.model.Rotor:PivotTo(pos*A(0,0,a.spin))
    if not a.fx then
        a.fx={}
        for _,e in a.model:GetDescendants() do
            if e.Name=="DrillFx" and (e:IsA("ParticleEmitter") or e:IsA("PointLight")) then table.insert(a.fx,e) end
        end
    end
    local sparks=drilling and a.rpm>.6
    for _,e in a.fx do
        if e:IsA("PointLight") then
            local glow=F.reduced and 0 or (e:GetAttribute("Base") or 1)*(.35+.9*a.rpm)
            if e.Brightness~=glow then e.Brightness=glow end
        else
            local rate=F.reduced and 0 or (sparks and 1 or e:GetAttribute("Idle") or 0)*(e:GetAttribute("Rate") or 0)
            if e.Rate~=rate then
                e.Rate=rate
                e.Enabled=rate>0
            end
        end
    end
    if player==p then
        if drilling then
            local tip=(pos*CF(0,0,-1.875)).Position
            local length=(tip-a.target).Magnitude
            if length>.6 then
                if not a.ray then
                    a.ray=part(tip,C.Drills[a.tier][4])
                    a.ray.Parent=a.model
                end
                a.ray.Size=V(.11,.11,length)
                a.ray.CFrame=CF(tip,a.target)*CF(0,0,-length*.5)
                a.ray.Transparency=.25
            elseif a.ray then a.ray.Transparency=1 end
        elseif a.ray then a.ray.Transparency=1 end
    end
end
local function register(m)
    if not m:IsA("Model") then return end
    Models.attach(m)
    if not m.Parent then return end
    local initial=m:GetPivot()
    poses[m]={base=initial,offset=rand:NextNumber(0,6),start=os.clock(),scale=m:GetScale()}
    if m.Parent==W.Hatchlings and (m:GetAttribute("Fresh") or not m:GetAttribute("Reserved")) and (initial.Position-workspace.CurrentCamera.CFrame.Position).Magnitude<82 then
        local spec=C.Animals[m:GetAttribute("Animal")]
        local mut=m:GetAttribute("Mutation")
        local grade=math.max(spec[4],mut>1 and mut+1 or 1)
        local tint=mut>1 and C.Mutations[mut][3] or C.Colors[grade]
        if m:GetAttribute("Fresh") and not F.reduced then
            local existing=m:FindFirstChildOfClass("Highlight")
            local glow=existing or Instance.new("Highlight",m)
            local target={FillColor=glow.FillColor,FillTransparency=existing and glow.FillTransparency or 1,
                OutlineColor=glow.OutlineColor,OutlineTransparency=existing and glow.OutlineTransparency or 1}
            glow.DepthMode=Enum.HighlightDepthMode.Occluded
            glow.FillColor=hex("fffdeb")
            glow.FillTransparency=.04
            glow.OutlineColor=hex(tint)
            glow.OutlineTransparency=0
            TS:Create(glow,TweenInfo.new(.43,Enum.EasingStyle.Sine),target):Play()
            if not existing then Debris:AddItem(glow,.46) end
            halo(initial.Position, -workspace.CurrentCamera.CFrame.LookVector,
                workspace.CurrentCamera.CFrame.RightVector,4.7+grade*.34,hex(tint),.52,false)
        end
        burst(initial.Position,tint,6*grade)
        if m:GetAttribute("Fresh") then reward(grade) end
        if grade>=5 then
            task.delay(.32,function() burst(initial.Position+V(0,1,0),"ffda62",29) end)
        end
    end
    m.Destroying:Once(function() poses[m]=nil end)
end
function F.pet(player,m)
    local pose=poses[m]
    if not pose then return end
    pose.petted=os.clock()
    burst(m:GetPivot().Position,"ff88c8",14)
    if player==p then F.sound("tap",.061,.92) end
    local a=actors[player]
    if a and not a.id and not a.stowed then
        a.petStart=os.clock()
        a.pet=m
    end
end
-- Replicated BasePose advances at the server simulation cadence. Buffer only
-- presentation samples, never the authoritative chase or catch position.
local pursuit=setmetatable({},{__mode="k"})
local function sampleGuardian(m,cf,moving,now,dt)
    local g=pursuit[m]
    if not g or now-g.seen>.3 or (cf.Position-g.last.Position).Magnitude>30 then
        g={last=cf,seen=now,queue={{now,cf}},draw=cf,phase=0,weight=0}
        pursuit[m]=g
    end
    g.seen=now
    local samples=g.queue
    if cf~=g.last then
        if now-samples[#samples][1]>.22 then
            samples={{now-.06,g.last}}
            g.queue=samples
        end
        table.insert(samples,{now,cf})
        g.last=cf
    end
    local drawTime=now-.085
    while #samples>2 and samples[2][1]<=drawTime do table.remove(samples,1) end
    local a,b=samples[1],samples[2]
    local target=a[2]
    if b then
        local u=math.clamp((drawTime-a[1])/math.max(.001,b[1]-a[1]),0,1)
        target=a[2]:Lerp(b[2],u)
    end
    local facing=g.draw.Rotation:Lerp(target.Rotation,1-math.exp(-14*dt))
    local pos=g.draw.Position:Lerp(target.Position,1-math.exp(-42*dt))
    g.draw=CF(pos)*facing
    g.weight+=((moving and 1 or 0)-g.weight)*(1-math.exp(-10*dt))
    g.phase+=dt*(2.4+g.weight*8.6)
    return g.draw,g.phase,g.weight
end
local function guardian(m)
    local outline=Instance.new("Highlight",m)
    outline.Name="Danger"
    outline.DepthMode=Enum.HighlightDepthMode.Occluded
    outline.FillTransparency=.85
    outline.OutlineColor=hex("ff6139")
    outline.Enabled=false
end
W.Guardians.ChildAdded:Connect(guardian)
for _,m in W.Guardians:GetChildren() do task.spawn(guardian,m) end
for _,name in {"Hatchlings","Residents"} do
    local f=W:WaitForChild(name)
    f.ChildAdded:Connect(register)
    f.ChildRemoved:Connect(function(m) poses[m]=nil end)
    for _,m in f:GetChildren() do task.spawn(register,m) end
end
-- Project a connected fracture network onto the two authored rock meshes.
-- Only damaged deposits allocate lines. All stages share the same junctions.
local function veins(m,shell,stage)
    local surfaces={}
    for _,v in shell:GetChildren() do
        if v.Name=="Resin" then table.insert(surfaces,v) end
    end
    if #surfaces==0 then return end
    local k=shell.Foot.Size.X/7.7
    local center=m:GetPivot().Position+V(0,2.85*k,0)
    local filter=RaycastParams.new()
    filter.FilterType=Enum.RaycastFilterType.Include
    filter.FilterDescendantsInstances=surfaces
    local function project(angle,elevation)
        local d=V(math.sin(angle),elevation,math.cos(angle)).Unit
        local hit=workspace:Raycast(center+d*7*k,-d*8*k,filter)
        if hit then return hit.Position+hit.Normal*.028*k end
    end
    local tree=shell:FindFirstChild("Veins") or Instance.new("Folder",shell)
    tree.Name="Veins"
    local oldStage=shell:GetAttribute("Fractures") or 0
    local function thickness(level) return k*(.063+.03*level) end
    for _,v in tree:GetChildren() do
        local w=v.Size.X*thickness(stage)/thickness(oldStage)
        v.Size=V(w,w,v.Size.Z)
    end
    local function line(a,b,width)
        if not a or not b or (a-b).Magnitude<.015 then return end
        local v=part(a,"392432")
        v.Name="Fissure"
        v.Material=Enum.Material.SmoothPlastic
        v.Parent=tree
        local thick=width*thickness(stage)
        v.Size=V(thick,thick,(a-b).Magnitude+thick*.6)
        v.CFrame=CF((a+b)*.5,b)
    end
    local function path(angle,width,points)
        local prev
        for i=1,#points,2 do
            local q=project(angle+points[i],points[i+1])
            if prev then line(prev,q,width*(1-.33*(i-3)/math.max(1,#points-4))) end
            prev=q
        end
    end
    for level=oldStage+1,stage do
        for side=0,3 do
            local a=side*math.pi/2+.24*m:GetAttribute("Kind")
            if level==1 then
                path(a,1,{-.13,.45,.04,.22,0,.03,.19,-.17})
                path(a,.63,{.04,.22,.24,.31,.33,.28})
            elseif level==2 then
                path(a,.86,{-.13,.45,-.08,.72,-.34,1.08,-.28,1.65})
                path(a,1,{.19,-.17,.09,-.45,.31,-.67,.24,-1.1})
                path(a,.68,{.09,-.45,-.12,-.38,-.24,-.5})
            else
                path(a,.93,{0,.03,-.21,.1,-.38,-.07,-.63,.02,-.78,-.18,
                    -1.02,-.1,-1.23,-.27,.19-math.pi/2,-.17})
                path(a,.76,{-.63,.02,-.68,.32,-.54,.56,-.68,.8})
                path(a,.6,{-.78,-.18,-.69,-.38,-.87,-.68})
            end
        end
    end
    for _,v in surfaces do
        local outer=v.Size.Y>7*k
        tween(v,.13,{Transparency=(outer and .19 or .62)+stage*(outer and .041 or .049)})
    end
    shell:SetAttribute("Fractures",stage)
end
local function fossil(m)
    if not m:GetAttribute("Kind") then return end
    local maximum=C.Rocks[m:GetAttribute("Kind")][3]
    local marker=m:WaitForChild("Marker",4)
    if not marker then return end
    local function crack()
        local hp=m:GetAttribute("HP")
        local ratio=N.ratio(hp,maximum)
        marker.Info.Bar.Value.Text=N.fmt(hp).." / "..N.fmt(maximum)
        tween(marker.Info.Bar.Fill,.13,{Size=UDim2.fromScale(ratio,1),BackgroundColor3=hex(ratio>.2 and "22baff" or "ff6654")})
        local stage=stageFor(hp,maximum)
        local shell=m:FindFirstChild("Shell")
        if shell and stage<4 and stage>(shell:GetAttribute("Fractures") or 0) then
            veins(m,shell,stage)
        end
    end
    m:GetAttributeChangedSignal("HP"):Connect(crack)
    crack()
    if m:GetAttribute("Born") and workspace:GetServerTimeNow()-m:GetAttribute("Born")<1 then
        local cf=m:GetPivot()
        burst(cf.Position+V(0,1.6,0),"ffea80",8)
        for i=1,20 do
            if not m.Parent then return end
            m:PivotTo(cf*CF(0,-5*(1-i/20)^2,0))
            task.wait(.02)
        end
    end
end
W.Fossils.ChildAdded:Connect(fossil)
for _,m in W.Fossils:GetChildren() do task.spawn(fossil,m) end
function F.step(dt)
    local now=os.clock()
    drill(now,dt)
    local camera=workspace.CurrentCamera
    for frame,hit in hits do
        if now>=hit.expires then
            hits[frame]=nil
            frame:Destroy()
        else
            local q,visible=camera:WorldToViewportPoint(hit.pos)
            frame.Visible=visible
            hit.scale.Scale=math.clamp(camera.ViewportSize.Y/720,.72,1.15)
            frame.Position=UDim2.fromOffset(q.X,q.Y)
        end
    end
    for _,player in Players:GetPlayers() do updateActor(player,now,dt) end
    for m,pose in poses do
        if not m.Parent then poses[m]=nil continue end
        if (workspace.CurrentCamera.CFrame.Position-pose.base.Position).Magnitude>100 then continue end
        local t=now+pose.offset
        if F.reduced~=pose.low then
            pose.low=F.reduced
            for _,fx in m:GetDescendants() do
                if fx:IsA("ParticleEmitter") or fx:IsA("PointLight") then fx.Enabled=not F.reduced end
            end
        end
        local age=now-pose.start
        local id=m:GetAttribute("Animal")
        local profile=C.Animals[id][5]
        local petAge=pose.petted and now-pose.petted or math.huge
        local petting=petAge<.7
        local happyAge=petAge>=.7 and petAge<1.5 and petAge-.7 or age
        local happy=not petting and happyAge<1.38
        local pace=happy and 10 or 3
        local hop=happy and math.abs(math.sin(happyAge*8))*.53 or 0
        local roll=.048*math.cos(t*2)
        local turn=math.sin(t*1.52)*.26
        local nod=.052*math.sin(t*pace)
        local flying=profile=="flutter" or profile=="flap"
        local flap=t*(profile=="flap" and 8 or 12)
        if profile=="float" or flying then
            hop+=.84+.35*math.sin(t*2.7)
            roll=.075*math.sin(t*2)
        elseif profile=="spring" or profile=="hop" then
            hop+=math.max(0,math.sin(t*4))^5*(profile=="spring" and .85 or .45)
        elseif profile=="clock" then
            turn=.27*math.tanh(math.sin(t*2)*5)
        elseif profile=="grump" then
            nod-=.16*math.max(0,math.sin(t*3))^4
        elseif profile=="wobble" or profile=="tilt" then
            roll=.19*math.sin(t*(profile=="tilt" and 1.53 or 4))
        elseif profile=="stomp" then
            hop+=math.abs(math.sin(t*3))*.22
            nod+=math.max(0,math.sin(t*1.3))^8*.24
        end
        if age<.5 then
            local growth=.2+.8*math.min(1,age*3)+.15*math.sin(age*math.pi*2)
            if m.Parent==W.Hatchlings and m:GetAttribute("Fresh") then
                growth=.58+.42*smooth(age/.19)+.13*math.sin(math.pi*smooth(age/.43))
            end
            m:ScaleTo(pose.scale*growth)
        elseif not pose.finished then m:ScaleTo(pose.scale) pose.finished=true end
        local center=pose.base
        local step=0
        if m:GetAttribute("Home") then
            local clock=workspace:GetServerTimeNow()
            local at,speed=Style.sample(m,clock)
            local dir=(m:GetAttribute("Look") or at)-at
            if Vector2.new(dir.X,dir.Z).Magnitude>.05 then
                local aim=math.atan2(dir.X,dir.Z)
                local angle=pose.angle or math.pi
                local delta=aim-angle
                pose.angle=angle+math.atan2(math.sin(delta),math.cos(delta))*(1-math.exp(-7*dt))
            end
            center=CF(at)*A(0,pose.angle or math.pi,0)
            local beat=t*(profile=="stomp" and 6 or profile=="hop" and 12 or 9)
            if not flying and profile~="float" then
                step=math.sin(beat)*.39*speed
                roll+=math.sin(beat)*.1*speed
                hop+=math.abs(math.sin(beat))*.19*speed
            end
            turn=turn*(1-.82*speed)+.38*math.sin(t*.73)*(1-speed)
            local greeting=clock-(m:GetAttribute("Greet") or 0)
            if greeting<1.6 then
                nod+=math.sin(greeting*9)*.3
                hop+=math.max(0,math.sin(greeting*5))*.44
            elseif happy then
                roll+=.17*math.sin(t*13)
            end
        end
        if petting then
            local lean=math.sin(math.pi*petAge/.7)
            nod+=.15*lean
            roll-=.13*lean
            hop-=.12*lean
        end
        m:PivotTo(center*CF(0,.1+math.sin(3*t)*.1+hop,0)*A(nod,turn,roll))
        Models.posePet(m,flying and math.sin(flap)*(petting and .10 or happy and .45 or .30) or 0,step)
        if not F.reduced and m:GetAttribute("Mutation")==5 and m:FindFirstChildOfClass("Highlight") then
            local glow=m:FindFirstChildOfClass("Highlight")
            glow.FillColor=Color3.fromHSV(now*.32%1,.78,1)
            glow.OutlineColor=glow.FillColor
        end
    end
    for _,m in W.Guardians:GetChildren() do
        local cf=m:GetAttribute("BasePose")
        if not cf then continue end
        -- A distant BasePose can belong to a model still drawn next to us.
        -- Finish active returns at any distance, then retire the visual cache.
        local state=m:GetAttribute("State")
        local distant=(workspace.CurrentCamera.CFrame.Position-cf.Position).Magnitude>180
        if distant and state=="Idle" and not pursuit[m] and m:GetPivot()==cf then continue end
        if not distant and m:GetAttribute("Sculpture") and not m:GetAttribute("Rendering") then
            m:SetAttribute("Rendering",true)
            task.spawn(Models.attach,m)
        end
        local alert=math.max(0,(guards[tonumber(m.Name)] or 0)-now)
        local moving=state=="Chase" or state=="Return" or state=="Recovery"
        local tag=m:FindFirstChild("Marker") and m.Marker:FindFirstChild("Info")
        if tag then
            local danger=state=="Chase" or state=="Alert" or state=="Attack"
            if m:FindFirstChild("Danger") then m.Danger.Enabled=danger end
            tag.Detail.Text=danger and string.upper(state).."!" or state=="Recovery" and "RESTING" or C.Zones[tonumber(m.Name)].name
            tag.Detail.TextColor3=hex(danger and "ff4c46" or "ffffff")
        end
        if distant and state=="Idle" then
            pursuit[m]=nil
            m:PivotTo(cf)
            continue
        end
        local t,stride
        cf,t,stride=sampleGuardian(m,cf,moving,now,dt)
        if m:GetAttribute("RigReady") then
            -- Authored Blender rig: the exported clips carry every pose, so the model is only placed here.
            local ok,events=pcall(Rig.update,m,dt,state,cf,F.reduced)
            if not ok then
                if not m:GetAttribute("RigError") then warn("Guardian rig update failed",events) end
                m:SetAttribute("RigError",tostring(events))
                events={}
            end
            if #events>0 then
                local near=1-math.clamp((workspace.CurrentCamera.CFrame.Position-cf.Position).Magnitude/140,0,1)
                for _,e in events do
                    if e=="StepL" or e=="StepR" then F.sound("breakRock",.09*near,.55+rand:NextNumber(0,.12))
                    elseif e=="Roar" then F.sound("alert",.26*near,.5)
                    elseif e=="Impact" then F.sound("crack",.3*near,.6) F.sound("breakRock",.22*near,.5) end
                end
            end
            m:PivotTo(cf)
            continue
        end
        local profile=C.Zones[tonumber(m.Name)].motion
        local bounce=(.5-.5*math.cos(2*t))*(.26+stride*.61)
        local sway=math.cos(t)*(.025+stride*.053)
        if profile=="float" then
            bounce=1.3+math.sin(now*2)*.82
        elseif profile=="hop" then
            bounce=math.max(0,math.sin(t))^2*(1+stride*1.4)
        elseif profile=="wobble" then
            sway*=2.6
        elseif profile=="clock" then
            sway=.095*math.tanh(math.sin(t)*5)
        elseif profile=="stomp" then
            bounce*=.72
        end
        local slam=state=="Attack" and math.sin(math.min(1,alert/.4)*math.pi) or 0
        m:PivotTo(cf*CF(0,bounce+math.sin(alert*4)*2-slam,slam*2.7)*A(slam*.7-alert*.55+stride*(.115+.038*math.sin(2*t)),math.sin(t)*.04,sway))
    end
end
return F
