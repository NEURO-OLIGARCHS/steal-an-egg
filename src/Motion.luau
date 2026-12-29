local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local Players=game:GetService("Players")
local p=Players.LocalPlayer
local C=require(R.Balance)
local S=require(R.Specimens)
local Style=require(R.RanchStyle)
local Models=require(R.Content.Models)
local MutationFX=require(R.Content.MutationFX)
local Rig=require(R.Content.Rig)
local Twinforge=require(R.Content.Twinforge)
local cutter=require(R.Cutter)
local W=workspace:WaitForChild("Expedition")
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local F={hatchLabels={}}
local K=require(R.UiKit)
local HUD=require(R.HudStyle)
local FX=require(R.HatchFX)
local Ore=require(R.OreVisuals)
local EventFX=require(R.EventFX)
task.defer(FX.warm)
local N=require(R.Amount)
local rand=Random.new()
F.lensOffset=Instance.new("NumberValue")
local function tween(obj,t,props)
    local anim=TS:Create(obj,TweenInfo.new(t,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),props)
    anim:Play()
    return anim
end
-- Movement is the only camera writer. Overlapping purchases never save an in-flight FOV.
local function punch(amount,attack,release)
    if F.reduced or F.zooming then return end
    F.zooming=true
    tween(F.lensOffset,attack,{Value=amount})
    task.delay(attack+.01,function()
        tween(F.lensOffset,release,{Value=0}).Completed:Wait()
        F.zooming=false
    end)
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
local lastBite,motorStage=0,0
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
    motor.PlaybackSpeed=.87+.018*motorStage-.105*math.exp(-23*(now-lastBite))+.012*math.sin(now*13)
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
        lastBite,motorStage=now,stage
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
local function chips(pos,count,tint,broken,k,floor,normal)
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
        local offset=(broken and direction or direction*.76+normal)*rand:NextNumber(.65,broken and 4.3 or 1.8)
        local rise=rand:NextNumber(.4,broken and 3.3 or 1.6)
        local up=math.sqrt(rise/55)
        local down=math.sqrt(math.max(.1,start.Y+rise-floor)/55)
        local peak=start+offset*(up/(up+down))+V(0,rise,0)
        local fall=CF(start+offset+V(0,floor-start.Y,0))*A(angle+4,2,angle)
        tween(shard,up,{CFrame=CF(peak)*A(angle+2,1.5,angle)})
        task.delay(up,function()
            if shard.Parent then
                TS:Create(shard,TweenInfo.new(down,Enum.EasingStyle.Quad,Enum.EasingDirection.In),
                    {CFrame=fall,Size=shard.Size*.17,Transparency=1}):Play()
            end
        end)
        Debris:AddItem(shard,up+down+.06)
    end
    local dust=part(pos,"ffffff")
    dust.Transparency=1
    FX.dust(dust,color,math.min(k,1.65)*(broken and 1.65 or count>=5 and 1.3 or .92),
        broken and Vector3.zero or normal,F.reduced and 1 or broken and 6 or 2)
    Debris:AddItem(dust,.4)
end
local actors={}
local guards={}
local poses={}
local eggFx={}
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
    local SHELL_X=egg:GetAttribute("Witchglass") and 1.44 or SHELL_X
    local reduced=F.reduced
    local rings,sectors=reduced and 3 or 5,reduced and 6 or 10
    local cupTheta,lidTheta=.3*math.pi,.76*math.pi
    local folder=Instance.new("Folder")
    folder.Name="Eggshell"
    local tones={}
    for _,v in egg:GetChildren() do
        if v.Name=="Scale" and not v:GetAttribute("Ocular") then table.insert(tones,{cf:PointToObjectSpace(v.Position).Y/stretch.Y,v.Color}) end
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
-- Casino-style luck celebration on the finder's screen. Purely cosmetic.
local LUCK_COLORS={"87eaa5","ffcf62","ffb962","65dcff","609fff","ba8aff","e775ff","ff69b0","ffd23a","ffffff"}
local function rainbowSequence(shift)
    local seq={}
    for i=0,6 do table.insert(seq,ColorSequenceKeypoint.new(i/6,Color3.fromHSV((i/6+shift)%1,.8,1))) end
    return ColorSequence.new(seq)
end
local function screenFlash(screen,color,strength)
    if F.reduced then strength*=.35 end
    local flash=Instance.new("Frame")
    flash.Size=UDim2.fromScale(1,1)
    flash.BorderSizePixel=0
    flash.BackgroundColor3=color
    flash.BackgroundTransparency=1-strength
    flash.ZIndex=1
    flash.Parent=screen
    local vignette=Instance.new("UIGradient",flash)
    vignette.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.5,.85),NumberSequenceKeypoint.new(1,0)})
    tween(flash,.38,{BackgroundTransparency=1})
    Debris:AddItem(flash,.4)
end
-- Successful extraction: a short bright flash, a gold ring at the feet and a light camera punch.
function F.secured()
    local root=p.Character and p.Character.PrimaryPart
    local screen=Instance.new("ScreenGui")
    screen.Name="SecuredFlash"
    screen.IgnoreGuiInset=true
    screen.ResetOnSpawn=false
    screen.DisplayOrder=4
    screen.Parent=p.PlayerGui
    Debris:AddItem(screen,.5)
    screenFlash(screen,hex("fff6d6"),.55)
    if not root then return end
    burst(root.Position,"ffd75a",F.reduced and 3 or 22)
    halo(root.Position-V(0,2.6,0),V(0,1,0),V(1,0,0),7,hex("ffe27a"),.55,true)
    punch(4,.08,.3)
end
-- Keep the x500 fountain above the reveal. The shared hatch handles audio and flash.
local function grandFinale(center,base,grow)
    local compact=game:GetService("UserInputService").TouchEnabled
    local P="rbxasset://textures/particles/"
    local holder=part(center,"ffffff",V(1,1,1))
    holder.Transparency=1
    Debris:AddItem(holder,2.4)
    local pillar=part(base,"fff2aa",V(46,1.3*grow,1.3*grow))
    pillar.Shape=Enum.PartType.Cylinder
    pillar.CFrame=CF(base+V(0,23,0))*A(0,0,math.pi/2)
    pillar.Transparency=.52
    tween(pillar,.42,{Transparency=1,Size=V(46,3*grow,3*grow)})
    Debris:AddItem(pillar,.45)
    local function emitter(texture,size,speed,life,accel,spread)
        local e=Instance.new("ParticleEmitter")
        e.Texture=P..texture
        e.Rate=0
        e.Speed=NumberRange.new(speed[1],speed[2])
        e.Lifetime=NumberRange.new(life[1],life[2])
        e.Acceleration=V(0,accel,0)
        e.SpreadAngle=Vector2.new(spread,spread)
        e.EmissionDirection=Enum.NormalId.Top
        e.LightEmission=.8
        e.LightInfluence=0
        e.Rotation=NumberRange.new(0,360)
        e.RotSpeed=NumberRange.new(-300,300)
        e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,size),NumberSequenceKeypoint.new(.8,size*.8),NumberSequenceKeypoint.new(1,0)})
        e.Color=rainbowSequence(0)
        e.Parent=holder
        return e
    end
    local cubes=emitter("SquareParticle.png",.62,{28,49},{.95,1.65},-42,30)
    local gold=emitter("sparkles_main.dds",1.3,{22,45},{.9,1.6},-38,42)
    gold.Color=ColorSequence.new(hex("fff2a0"),hex("ffb800"))
    task.spawn(function()
        for i=1,6 do
            if not holder.Parent then return end
            cubes:Emit(compact and 5 or 10)
            gold:Emit(compact and 4 or 8)
            task.wait(.095)
        end
    end)
    for i=1,(compact and 2 or 4) do
        task.delay(.15+i*.21,function()
            local a=i*2.4
            local at=center+V(12*math.cos(a),14+i*2,12*math.sin(a))
            local shell=part(at,"ffffff",V(.5,.5,.5))
            shell.Transparency=1
            local e=Instance.new("ParticleEmitter")
            e.Texture=P.."sparkles_main.dds"
            e.Rate=0
            e.Speed=NumberRange.new(19,26)
            e.Drag=2.5
            e.Lifetime=NumberRange.new(.85,1.3)
            e.Acceleration=V(0,-8,0)
            e.SpreadAngle=Vector2.new(180,180)
            e.LightEmission=1
            e.Size=NumberSequence.new(1.25,0)
            local hue=(i*.27)%1
            e.Color=ColorSequence.new(Color3.fromHSV(hue,.5,1),Color3.fromHSV((hue+.12)%1,.9,1))
            e.Parent=shell
            e:Emit(compact and 16 or 30)
            Debris:AddItem(shell,1.4)
        end)
    end
end
local hitSlot=0
local hits={}
local hitLayer=Instance.new("ScreenGui")
hitLayer.Name="DrillHits"
hitLayer.RootLocalizationTable=HUD.locale
hitLayer.IgnoreGuiInset=true
hitLayer.ResetOnSpawn=false
hitLayer.DisplayOrder=3
hitLayer.Parent=p.PlayerGui
-- Short camera shake through Humanoid.CameraOffset (keeps the default camera in control).
local shakeUntil,shakeStrength,shakeConn=0,0,nil
local function shake(strength,duration)
    if F.reduced then return end
    shakeStrength=math.max(shakeStrength,strength)
    shakeUntil=math.max(shakeUntil,os.clock()+duration)
    if shakeConn then return end
    shakeConn=game:GetService("RunService").RenderStepped:Connect(function()
        local h=p.Character and p.Character:FindFirstChildOfClass("Humanoid")
        local left=shakeUntil-os.clock()
        if left<=0 or not h then
            if h then h.CameraOffset=V() end
            shakeConn:Disconnect()
            shakeConn=nil
            shakeStrength=0
            return
        end
        local a=shakeStrength*math.min(1,left*8)
        h.CameraOffset=V(rand:NextNumber(-a,a),rand:NextNumber(-a,a)*.7,0)
    end)
end
local lastTick=0
-- A brief silhouette flash followed by tapered rays that clear the reward.
local function hatchImpact(center,base,radius,color,grade)
    local view=workspace.CurrentCamera.CFrame
    local anchor=part(center,"ffffff")
    anchor.Name="HatchImpact"
    anchor.Transparency=1
    anchor.CFrame=CF(center)*view.Rotation
    Debris:AddItem(anchor,1.25)
    local white=hex("fffdeb")
    local light=Instance.new("PointLight",anchor)
    light.Color=color
    light.Range=radius*1.35
    light.Brightness=1.6+grade*2
    tween(light,.26,{Brightness=0})

    local spokes=8+math.floor(grade*8)
    local phase=rand:NextNumber(0,6.28)
    for i=1,spokes do
        local angle=phase+6.283*i/spokes+rand:NextNumber(-.09,.09)
        local long=i%3==0
        local tip=V(math.cos(angle),math.sin(angle),0)*radius*(long and 1.45 or rand:NextNumber(.65,1.12))
        local ray,a,b=ribbon(anchor,long and white or color,radius*(long and .095 or .045),.03)
        ray.Segments=1
        a.Position=tip*.08
        b.Position=tip*.22
        tween(b,.19,{Position=tip})
        tween(a,long and .52 or .34,{Position=tip*.98})
        tween(ray,long and .55 or .37,{Width0=0})
    end
    local floorPoint=base+V(0,.29,0)
    halo(floorPoint,Vector3.yAxis,Vector3.xAxis,radius*1.32,white,.43,true)
    if grade>=.38 then
        task.delay(.105,function()
            halo(floorPoint,Vector3.yAxis,Vector3.xAxis,radius*1.68,color,.69,true)
            halo(center,-view.LookVector,view.RightVector,radius*.92,color,.51,false)
        end)
    end
    local sparks=S.particles(anchor,color:ToHex(),0)
    sparks.LightInfluence=0
    sparks.LightEmission=1
    sparks.Color=ColorSequence.new(white,color)
    sparks.Lifetime=NumberRange.new(.52,1.08)
    sparks.Speed=NumberRange.new(radius*1.35,radius*2.7)
    sparks.SpreadAngle=Vector2.new(180,180)
    sparks.Drag=3
    sparks.Acceleration=V(0,-12,0)
    sparks.Size=NumberSequence.new({
        NumberSequenceKeypoint.new(0,.16),
        NumberSequenceKeypoint.new(.18,.65+grade*.55),
        NumberSequenceKeypoint.new(1,0),
    })
    sparks:Emit(18+math.floor(grade*34))
end

local cameraOwner
local function luckRow(gui,number,y,h)
    local row=K.create("Frame",gui,{Name="Luck",BackgroundTransparency=1,Size=UDim2.fromScale(1,h),
        Position=UDim2.fromScale(0,y),ZIndex=6})
    local clover=K.create("ImageLabel",row,{Name="Clover",Image="rbxassetid://83040598127035",
        AnchorPoint=Vector2.new(1,.5),Size=UDim2.fromScale(1,1.08),BackgroundTransparency=1,ZIndex=6})
    K.create("UIAspectRatioConstraint",clover,{DominantAxis=Enum.DominantAxis.Height})
    local value=K.caption(K.text(row,{Name="Multiplier",Text="x"..number,ZIndex=6}),.115)
    value.AutoLocalize=false
    local word=K.caption(K.text(row,{Name="Caption",Text="Luck",ZIndex=6}),.115)
    K.captionPair(value,word,.44,.17,clover)
    return row,value,word
end
-- Only actively changing labels need decimal interpolation. Keep exact strings
-- at both ends, including deposits whose HP exceeds floating point precision.
local draining={}
local function showDamage(bar,from,hp,maximum)
    local ratio=math.clamp(N.ratio(hp,maximum),0,1)
    local color=hex(ratio>.2 and "22baff" or "ff6654")
    local target=UDim2.fromScale(ratio,1)
    local suffix=" / "..N.fmt(maximum)
    local fill=bar.Fill
    local trail=bar:FindFirstChild("Damage")
    if not from or not N.less(hp,from) or not bar.Visible or F.reduced then
        draining[bar]=nil
        fill.Size=target
        fill.BackgroundColor3=color
        if trail then trail.Size=target end
        bar.Value.Text=N.fmt(hp)..suffix
        return
    end
    if not trail then
        trail=fill:Clone()
        trail.Name="Damage"
        trail.BackgroundColor3=hex("ffcc72")
        trail.Parent=bar
        fill.ZIndex=2
    end
    tween(fill,.135,{Size=target,BackgroundColor3=color})
    tween(trail,.31,{Size=target})
    local current=draining[bar] and draining[bar].shown or from
    draining[bar]={at=os.clock(),shown=current,from=current,loss=N.sub(current,hp),hp=hp,suffix=suffix}
end
-- The server removes the model on the lethal tick. Retain the last visible
-- bar geometry only, so a streamed-out stone cannot trigger a false break.
local tracked={}
local function finishBar(pos,id)
    if not tracked.template or tracked.id~=id or (tracked.pos-pos).Magnitude>1 or os.clock()-tracked.at>.32 then return end
    local pivot=part(tracked.anchor,"ffffff")
    pivot.Name="LastHit"
    pivot.Transparency=1
    local gui=Instance.new("BillboardGui")
    gui.Size=tracked.size
    gui.StudsOffset=tracked.offset
    gui.LightInfluence=0
    gui.AlwaysOnTop=true
    local bar=tracked.template:Clone()
    bar.Visible=true
    bar.Parent=gui
    gui.Parent=pivot
    showDamage(bar,nil,tracked.hp,tracked.maximum)
    showDamage(bar,tracked.hp,"0",tracked.maximum)
    Debris:AddItem(pivot,.27)
    tracked.id=nil
end
function F.hit(player,pos,id,hp,damage,crit,luck,duration,power,revealTint,echo,deadline,size,mutation,rarity,eggSize,maw,special,twin)
    if player~=p and (workspace.CurrentCamera.CFrame.Position-pos).Magnitude>100 then return end
    local tint=C.Rocks[id][6]
    local k=(1+(C.Rocks[id][2]-1)*.056)*C.sizesFor(id)[eggSize][3]*1.15
    local actor=actors[player]
    local point=pos
    local normal=Vector3.zAxis
    if actor then
        local delta=actor.root.Position-pos
        if delta.Magnitude>.1 then
            normal=delta.Unit
            point=pos+normal*(2.85*k)
        end
        actor.untilTime=os.clock()+.31
        actor.impact=os.clock()
        actor.target=point
    end
    local maximum=C.eggHP(id,eggSize)
    if tracked.id==id and (tracked.pos-pos).Magnitude<1 then maximum=tracked.maximum end
    local stage=stageFor(hp,maximum)
    local skin=special and Ore.skin(special,C.Rocks[id][7])
    local advanced=stage>0 and (stage==4 or stage>stageFor(N.add(hp,damage),maximum))
    if actor then actor.force=crit and 1.55 or stage==4 and 1.4 or advanced and 1.16 or .85 end
    local audible=contact(player,point,stage,advanced)
    -- Contact punch: the nearest dressed egg squashes briefly, harder on a crit.
    for _,fx in eggFx do
        if fx.egg.Parent and ((fx.egg:GetPivot().Position-pos)*V(1,0,1)).Magnitude<3.5 then
            fx.hitAt=os.clock()
            fx.hitCrit=crit
            break
        end
    end
    if player==p and not F.reduced then
        -- Every local hit throws a few chips from the contact point and ticks (drilling reference).
        if not advanced then chips(point,crit and 6 or 3,tint,false,k,pos.Y-2,normal) end
        if os.clock()-lastTick>.07 then
            lastTick=os.clock()
            F.sound("tap",crit and .09 or advanced and .068 or .05,1.05+stage*.055+rand:NextNumber(-.04,.04))
        end
    end
    if crit and not F.reduced then
        flare(point,1.9*k,hex("ffb02b"),true)
        burst(point,"ffd35a",18)
        halo(point,(workspace.CurrentCamera.CFrame.Position-point).Unit,workspace.CurrentCamera.CFrame.RightVector,3.4*k,hex("fff1a8"),.32,false)
        if player==p then shake(.22,.16) end
    end
    if crit and audible then F.sound("impact",player==p and .2 or .09,1.32) end
    if crit and player==p then punch(-2.2,.05,.16) end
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
        number.Size=UDim2.fromOffset((echo or crit) and 196 or 116,crit and 56 or 32)
        number.BackgroundTransparency=1
        number.FontFace=HUD.font
        number.TextColor3=hex("ffffff")
        number.TextScaled=true
        number.Text=(crit and "CRIT -" or echo and "ECHO -" or "-")..N.fmt(damage)..(crit and "!" or "")
        if crit then
            local g=Instance.new("UIGradient",number)
            g.Rotation=90
            g.Color=ColorSequence.new(hex("fff27a"),hex("ff7a1f"))
        end
        local border=Instance.new("UIStroke",number)
        border.Color=HUD.ink
        border.Thickness=crit and 3.6 or 2.9
        local pop=Instance.new("UIScale",number)
        pop.Scale=crit and 1.7 or .52
        TS:Create(pop,TweenInfo.new(crit and .2 or .135,Enum.EasingStyle.Back),{Scale=1}):Play()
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
        chips(origin,F.reduced and 2 or stage==4 and 16 or 4+stage,tint,stage==4,k,pos.Y-2,normal)
        if stage==4 then
            flare(origin,math.min(3.35,2.4*k),hex(tint):Lerp(hex("b8faff"),.62),false)
        end
    end
    if hp~="0" then return end
    if player==p then finishBar(pos,id) end
    -- The hatch uses the baked voxel egg when it is ready, otherwise the part egg.
    local meshes=require(R.EggMesh)
    local egg=skin and Ore.shell(skin) or Ore.shell(id,maw) or (not Ore.has(id) and meshes.build(id)) or require(R.EggArt).egg(id)
    if egg.Name=="EggMesh" then
        -- A long hatch can outlive the last deposit's release delay.
        meshes.acquire(id)
        egg.Destroying:Once(function() meshes.release(id) end)
        egg.Name="Egg"
    end
    local witch=egg:GetAttribute("Witchglass")
    local SHELL_X=witch and 1.44 or SHELL_X
    local base=pos-V(0,2,0)
    local scale=k
    local sizeRank=C.sizeRank(size)
    local giant=sizeRank>=4
    local peak=giant and math.min(3.1,2.6+power*.055+math.log(luck,2)*.05+(mutation>1 and .18 or 0)) or sizeRank>=2 and 1.84 or 1.44
    local accent=hex(revealTint)
    -- One label counts up to the preselected server result. Intermediate
    -- numbers are animation frames and never trigger additional draws.
    local palette=LUCK_COLORS
    local stage,lastTick,lastSound=1,-1,-1
    local exceptional=luck>=25
    -- From x100 the hatch plays the full jackpot treatment; x500 adds the grand finale.
    local mega=luck>=100
    local boost=mega and 3 or 0
    local nextFlare,risen=0,false
    if exceptional then peak=math.max(peak,math.min(2.85,(luck>=C.MaxLuck and 2.45 or 2.14)/scale)) end
    local steps=C.luckStep(luck)-1
    local rainbowStep=C.luckStep(50)
    local climbTime=math.min(2.15,1.05+.11*steps)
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
    for _,v in egg:GetChildren() do table.insert(ref,{v,v.Size,v.Position,v.CFrame.Rotation,v.Color,v:GetAttribute("Ocular")}) end
    local dot=part(pos,tint)
    dot.Transparency=1
    local screen,gui
    if player==p then
        screen=Instance.new("ScreenGui")
        screen.IgnoreGuiInset=true
        screen.Name="HatchLuck"
        screen.DisplayOrder=3
        screen.ResetOnSpawn=false
        screen.Parent=p.PlayerGui
        gui=Instance.new("Frame",screen)
        gui.AnchorPoint=Vector2.new(.5,.5)
        gui.BackgroundTransparency=1
        gui.Visible=false
        gui.ZIndex=6
    else
        gui=Instance.new("BillboardGui",dot)
        gui.AlwaysOnTop=true
        gui.LightInfluence=0
        gui.MaxDistance=140
    end
    gui.Name="HatchLuck"
    gui.RootLocalizationTable=HUD.locale
    -- Keep the rolling number close to the egg and reserve the second line for milestone calls.
    local text,multiplier,luckWord=luckRow(gui,"1.00",0,.51)
    local tierText=Instance.new("TextLabel",gui)
    tierText.AnchorPoint=Vector2.new(.5,0)
    tierText.Position=UDim2.fromScale(.5,.56)
    tierText.Size=UDim2.fromScale(.9,.42)
    tierText.BackgroundTransparency=1
    K.caption(tierText)
    tierText.Text=""
    tierText.TextColor3=hex("ffffff")
    tierText.ZIndex=6
    local tierGradient=Instance.new("UIGradient",tierText)
    tierGradient.Rotation=90
    local tierPop=Instance.new("UIScale",tierText)
    local textGradient=Instance.new("UIGradient",multiplier)
    textGradient.Rotation=90
    local wordGradient=textGradient:Clone()
    wordGradient.Parent=luckWord
    local light=Instance.new("PointLight",dot)
    light.Range=12
    light.Brightness=0
    local start=deadline-duration
    local pulse=Instance.new("UIScale",text)
    text.AnchorPoint=Vector2.new(.5,.5)
    text.Position=UDim2.fromScale(.5,.255)
    -- Camera shake for the finder: strength follows the luck stage and spikes on each step.
    local shake,kick=0,0
    local grade=math.clamp(math.max(((rarity or 1)-1)/5,power*.16,steps*.1),0,1)
    -- Vertex paint multiplies Part.Color. Add light over the painted surface
    -- during the charge, keeping its relief and the original shard palette.
    local shellLight
    if (exceptional or grade>=.6) and not F.reduced then
        shellLight=Instance.new("Highlight")
        shellLight.Name="ShellCharge"
        shellLight.DepthMode=Enum.HighlightDepthMode.Occluded
        shellLight.FillTransparency=1
        shellLight.OutlineTransparency=1
        shellLight.Adornee=egg
        shellLight.Parent=dot
    end
    local shakeName="ExpeditionHatchShake"
    local cameraActive=screen and not F.reduced
    local impactTime
    local previousFrame=workspace:GetServerTimeNow()
    if cameraActive then
        if cameraOwner then game:GetService("RunService"):UnbindFromRenderStep(shakeName) end
        cameraOwner=dot
        -- Humanoid.CameraOffset is reapplied by the camera module each frame, so the shake never accumulates.
        game:GetService("RunService"):BindToRenderStep(shakeName,Enum.RenderPriority.Camera.Value-1,function()
            local h=p.Character and p.Character:FindFirstChildOfClass("Humanoid")
            if not h then return end
            local t=os.clock()
            local age=impactTime and t-impactTime or 0
            local impulse=impactTime and math.exp(-age*8)*(1+grade*1.6) or 0
            local amplitude=math.min(2.7,shake+kick+impulse)
            local recoil=impulse*math.cos(age*20)
            h.CameraOffset=V(math.noise(t*28,1)*amplitude*.44,
                math.noise(t*32,7)*amplitude*.32+recoil*.13,recoil*.34)
        end)
    end
    if audible and player==p and luck>=25 then
        task.delay(math.max(0,duration-2.3),function() F.sound("riser",mega and .22 or .14,1) end)
    end
    local nextBeat,nextPop=1,1
    local beats={.14,.65,1.13,1.59}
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
        if shellLight then shellLight:Destroy() shellLight=nil end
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
        if not F.reduced then
            impactTime=os.clock()
            local color=hex(C.Colors[rarity or 1]):Lerp(hue,.38)
            hatchImpact(center,base,(5.8+grade*4.8)*math.sqrt(grow),color,grade)
        end
        halo(base+V(0,.23,0),V(0,1,0),V(1,0,0),7.2*math.sqrt(grow),glow,.72,true)
        burst(center,hue:ToHex(),17+power*4)
        if exceptional and not F.reduced then
            local level=math.log(luck/25)/math.log(C.MaxLuck/25)
            FX.flash(center,9+level*5,glow)
            FX.ring(base+V(0,.27,0),9+level*6,glow,.87)
            if screen then screenFlash(screen,glow,.14+level*.12) end
            if luck>=C.MaxLuck then grandFinale(center,base,grow) end
        end
        if audible then
            F.sound("crack",.13,giant and .8 or rand:NextNumber(.94,1.02))
            F.sound("crack2",.11,rand:NextNumber(.95,1.08))
            F.sound("impact",.22,mega and .62 or .8)
            if player==p then
                if luck>=8 or mutation>1 then task.delay(.12,function() F.sound("win",mega and .28 or .17,1) end) end
                if mega then
                    F.sound("slotJackpot",.3,1)
                    task.delay(.35,function() F.sound("coinRain",.22,1) end)
                end
            end
        end
    end
    local counterStart=workspace:GetServerTimeNow()
    climbTime=math.clamp(deadline-counterStart-.7,.15,climbTime)
    while true do
        local now=workspace:GetServerTimeNow()
        if now>=deadline then break end
        -- Extra time for exceptional rolls is spent holding the charged silhouette.
        local elapsed=math.max(0,now-start)
        local sec=elapsed<2.45 and elapsed or 2.45+(elapsed-2.45)*1.55/(duration-2.45)
        local previous=stage
        local countElapsed=now-counterStart
        local progress=math.clamp((countElapsed-.24)/climbTime,0,1)
        local rolling=luck>1 and countElapsed>=.11
        local shown=1
        if rolling then shown=luck^progress end
        while C.Luck[stage+1] and shown>=C.Luck[stage+1][1] do stage+=1 end
        local number=progress>=1 and string.format("%.2f",luck) or string.format("%.2f",math.floor(shown*100)/100)
        local caption="x"..number
        if multiplier.Text~=caption then multiplier.Text=caption end
        if stage~=previous then
            local value=C.Luck[stage][1]
            lastTick=sec
            lastChange=sec
            fortune=hex(palette[stage])
            textGradient.Color=stage>=rainbowStep and rainbowSequence(0) or ColorSequence.new(hex("ffffff"),fortune)
            wordGradient.Color=textGradient.Color
            local k=stage-1
            if audible and player==p then
                -- Slot-machine tick that climbs in pitch with every luck step.
                F.sound("slotTick",.16+k*.012,.82+k*.07)
                if k==4 then F.sound("slotRun",.2,1) end
                if k>=3 then F.sound("coin",.035+k*.003,.9+k*.05) end
                if k>=7 then F.sound("pluck",.07+k*.004,.9+k*.07) F.sound("swoosh",.09,1.2+k*.03) end
            end
            -- Keep the counter clear. Step glints originate on the shell.
            if not F.reduced and last then
                FX.glints(last[1].Position,fortune,math.min(14,4+k),last[3])
            end
            if screen and not F.reduced then
                screenFlash(screen,fortune,math.min(.19,.035+k*.016))
                punch(-1.2-k*.23,.07,.24)
            end
            kick=math.min(3,.6+k*.35)
            local name=C.LuckNames[value]
            if name then
                tierText.Text=name
                tierGradient.Color=stage>=rainbowStep and rainbowSequence(0) or ColorSequence.new(hex("ffffff"),fortune)
                tierPop.Scale=.2
                TS:Create(tierPop,TweenInfo.new(.3,Enum.EasingStyle.Back),{Scale=1}):Play()
            end
            if exceptional and stage==steps+1 and last and not F.reduced then
                halo(base+V(0,.25,0),V(0,1,0),V(1,0,0),8*math.sqrt(scale),fortune,.56,true)
                flare(last[1].Position,last[3]*1.75,fortune,false)
            end
        end
        if stage>=rainbowStep then
            textGradient.Color=rainbowSequence(sec*.6)
            wordGradient.Color=textGradient.Color
        end
        local beat=math.max(0,1-(sec-lastChange)/.31)
        local tickPulse=math.max(0,1-(sec-lastTick)/.095)
        pulse.Scale=1+(F.reduced and 0 or (.32+(exceptional and .16 or 0))*math.sin(beat*math.pi)+.065*tickPulse)
        local intensity=math.max((stage-1)*.6,power*math.clamp((sec-1.82)/1.48,0,1))
        if nextBeat<=3 and sec>=beats[nextBeat] then
            if not F.reduced and sec-beats[nextBeat]<.24 then
                local radius=math.min(10,(5.65+nextBeat*.6+grade*1.42)*math.sqrt(scale))
                FX.slam(base+away*smooth((sec-.54)/1.8),radius,fortune)
                halo(base+V(0,.23,0),Vector3.yAxis,Vector3.xAxis,radius*.92,hex("fffdfa"),.34,true)
                kick=math.max(kick,.44+grade*.34)
            end
            if audible then
                if nextBeat==1 then
                    F.sound("air",.052,1.28)
                else
                    local pitch=.83+nextBeat*.04+rand:NextNumber(-.02,.02)
                    F.sound("impact",.24+grade*.06,pitch)
                    strike(rubble,.069+grade*.027,1.32-.09*nextBeat)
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
        for i=1,3 do
            local u=(sec-beats[i])/(beats[i+1]-beats[i])
            if u>=0 and u<1 then
                local flight=math.clamp((u-.11)/.89,0,1)
                jump=4*flight*(1-flight)*(2.82-i*.46+grade*.49)*math.sqrt(scale)
                squash=.16*math.sin(2*math.pi*flight)*math.sin(math.pi*flight)
                    -.29*(1-smooth(u/.26))-.29*smooth((u-.88)/.12)
            end
        end
        if sec<beats[1] then
            squash=-.29*smooth(sec/beats[1])
        elseif sec>=beats[4] then
            squash=-.29*(1-smooth((sec-beats[4])/.18))
        end
        local build=smooth((sec-.64)/2.16)
        local charge=smooth((sec-2.28)/.52)
        local hold=math.clamp((sec-2.75)/1.07,0,1)
        local flash=smooth((sec-3.68)/.14)
        local hue=fortune:Lerp(accent,.24+.65*charge)
        if luck>=8 then
            hue=hue:Lerp(hex("ff52ce"),smooth((sec-1.42)/.55))
            hue=hue:Lerp(hex("24eaff"),smooth((sec-2.25)/.29))
        end
        if mutation==5 then hue=hue:Lerp(Color3.fromHSV((sec*.31)%1,.74,1),.26*charge) end
        local swell=.34*smooth((sec-.54)/.38)+.32*smooth((sec-1.28)/.37)+.34*smooth((sec-1.96)/.43)
        local windup=smooth((sec-3.42)/.28)*(1-flash)
        if not F.reduced then
            squash+=flash*.18-windup*.09
            jump+=flash*(.38+grade*.36)*scale
        end
        local grow=scale*(1+swell*(peak-1)+.054*beat+.045*math.sin(hold*math.pi*5)*charge-.15*windup+.085*flash)
        local stretch=V(1-squash*.48+.11*windup,1+squash-.19*windup,1-squash*.48+.11*windup)*grow
        -- Keep the rotated eyelids concentric with the globe throughout the lift.
        if witch then stretch=Vector3.one*grow end
        local tilt=math.sin((sec-.14)*6.32)*(.25-.18*build)+math.sin(sec*42)*.045*build*(1-windup)
        local lift=smooth((sec-1.8)/.85)*(exceptional and 1.48 or .68)
        -- Jitter grows with luck: from x8 the egg rattles, from x50 it convulses.
        local fx=math.min(#C.Luck,stage+boost)
        local rattle=F.reduced and 0 or math.clamp((fx-3)/7,0,1)*(.35+.65*build)+math.min(1,kick*.25)
        shake=rattle*(.5+charge)
        kick=math.max(0,kick-4.8*(now-previousFrame))
        previousFrame=now
        local jitter=V(math.sin(sec*54),.5*math.sin(sec*43),math.cos(sec*38))*rattle*.105*scale
        local cf=CF(base+away*swell+jitter+V(0,2*stretch.Y+jump+lift+.34*math.max(0,1-sec*10),0))*
            A(math.cos(sec*33)*rattle*.075,.17*id+sec*.87+build*2.7+hold*grade*4,(F.reduced and 0 or tilt)+math.sin(sec*49)*rattle*.1)
        if exceptional and not F.reduced then
            -- Gold, coral, ice blue and pink before the last hot white pulse.
            local cycle=hex("ffdb43"):Lerp(hex("ff544c"),smooth((sec-1.82)/.32))
                :Lerp(hex("28caff"),smooth((sec-2.22)/.31)):Lerp(hex("ff44dd"),smooth((sec-2.87)/.31))
                :Lerp(hex("ffea53"),smooth((sec-3.38)/.3))
            hue=hue:Lerp(cycle,smooth((sec-1.33)/.49)*.94)
        end
        if not breakAt and sec>=2.44 and sec<3.69 and now>=nextFlare then
            nextFlare=now+(exceptional and .315 or .41)
            flare(cf.Position,grow*1.95,hue,false)
            if exceptional and not F.reduced then FX.glints(cf.Position,hue,12,grow) end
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
                if q[6] then continue end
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
        if shellLight then
            local glow=smooth((sec-1.42)/.62)
            shellLight.FillColor=hue:Lerp(hex("fffce8"),flash)
            shellLight.OutlineColor=hue:Lerp(hex("ffffff"),.73)
            shellLight.FillTransparency=1-glow*(.42+.18*charge+.25*flash)
            shellLight.OutlineTransparency=1-glow*(.71+.21*charge)
        end
        -- Above the egg, but slid down its axis when the top would leave the screen.
        local top=cf.Position+V(0,stretch.Y*1.72+.65,0)
        if screen then
            local cam=workspace.CurrentCamera
            local limit=cam.ViewportSize.Y*.2
            local vp=cam:WorldToViewportPoint(top)
            if vp.Z>0 and vp.Y<limit then
                local lo,hi=0,stretch.Y*4.3
                for _=1,8 do
                    local mid=(lo+hi)/2
                    if cam:WorldToViewportPoint(top-V(0,mid,0)).Y<limit then lo=mid else hi=mid end
                end
                top-=V(0,hi,0)
            end
        end
        dot.Position=top
        if breakAt then text.Visible=false tierText.Visible=false end
        light.Color=hue
        light.Range=12+intensity*2
        light.Brightness=F.reduced and 0 or build*(.62+intensity*.26)+flash*(1.9+intensity*.38)+beat*.37
        if charged then light.Brightness=F.reduced and 0 or (2.6+intensity*.45)*math.exp(-(sec-charged)*5.5) end
        local cam=workspace.CurrentCamera
        local labelScale=math.clamp(math.min(cam.ViewportSize.X,cam.ViewportSize.Y)/680,.62,1)
        gui.Size=UDim2.fromOffset((screen and 286 or 238)*labelScale,(screen and 44 or 38)*labelScale)
        local point,visible=cam:WorldToViewportPoint(top)
        if screen then
            gui.Position=UDim2.fromOffset(point.X,point.Y)
            gui.Visible=visible
        end
        F.hatchLabels[text]=visible and text.Visible and point or nil
        if stage>=rainbowStep then tierGradient.Color=rainbowSequence(sec*.8) end
        multiplier.TextColor3=stage>=rainbowStep and hex("ffffff") or fortune:Lerp(hex("ffffff"),beat*.68)
        luckWord.TextColor3=multiplier.TextColor3
        if not charged and now>=deadline-.155 then
            charged=sec
            crack(cf,stretch,grow,hue,power)
        end
        game:GetService("RunService").RenderStepped:Wait()
    end
    -- A skipped frame near the deadline must still break the shell, never just remove it.
    if not charged and last and egg.Parent then crack(last[1],last[2],last[3],last[4],power) end
    if cameraActive then
        shake,kick=0,0
        task.delay(.32,function()
            if cameraOwner~=dot then return end
            cameraOwner=nil
            game:GetService("RunService"):UnbindFromRenderStep(shakeName)
            local h=p.Character and p.Character:FindFirstChildOfClass("Humanoid")
            if h then h.CameraOffset=V() end
        end)
    end
    for _,star in orbit do star:Destroy() end
    for _,q in cracks do q[1]:Destroy() end
    F.hatchLabels[text]=nil
    if screen then
        screen:Destroy()
        F.result(size,mutation,rarity,luck)
    end
    if twin then EventFX.twin(pos) end
    dot:Destroy()
    egg:Destroy()
end
-- Post-break cue for the finder. Size, mutation and rarity are read from the pet
-- itself (aura and the shared world label), never from screen banners.
function F.result(size,mutation,rarity,luck)
    local mutated=mutation and mutation>1
    if C.sizeRank(size)>=4 or (mutated and C.Mutations[mutation][6]>=6) or luck>=250 then
        F.sound("pluck",.09,1.2)
        task.delay(.18,function() F.sound("coin",.05,1.3) end)
    end
end
-- Playtest stage 6: one stacking Speed tally above the runner instead of a new popup every second.
-- Each gain adds to the total and pulses it; the colour climbs with the treadmill level; it fades
-- out once training pauses.
local tally={total="0",last=0,id=0}
function F.setTallyHidden(hidden)
    tally.hidden=hidden
    if tally.gui and tally.gui.Parent then tally.gui.Enabled=not hidden end
end
local function tallyColor(level)
    return hex(level>=13 and "ff7ad9" or level>=9 and "ffe825" or level>=5 and "7aff54" or "62ffff")
end
function F.gain(amount,level)
    local char=p.Character
    local head=char and (char:FindFirstChild("Head") or char.PrimaryPart)
    if not head then return end
    local now=os.clock()
    local g=tally.gui
    if not g or not g.Parent or g.Adornee~=head or now-tally.last>1.8 then
        if g then g:Destroy() end
        g=Instance.new("BillboardGui")
        g.Name="SpeedTally"
        g.Enabled=not tally.hidden
        g.RootLocalizationTable=HUD.locale
        g.Adornee=head
        g.Size=UDim2.fromOffset(200,56)
        g.StudsOffset=V(0,3.4,0)
        g.AlwaysOnTop=true
        g.LightInfluence=0
        local icon=Instance.new("ImageLabel",g)
        icon.Name="Icon"
        icon.BackgroundTransparency=1
        icon.Image=HUD.icons.Speed
        icon.ScaleType=Enum.ScaleType.Fit
        icon.Size=UDim2.fromScale(.26,.9)
        icon.Position=UDim2.fromScale(0,.05)
        local label=Instance.new("TextLabel",g)
        label.Name="Value"
        label.Size=UDim2.fromScale(.74,.9)
        label.Position=UDim2.fromScale(.26,.05)
        label.FontFace=HUD.font
        label.BackgroundTransparency=1
        label.TextScaled=true
        label.TextXAlignment=Enum.TextXAlignment.Left
        local outline=Instance.new("UIStroke",label)
        outline.Thickness=3
        outline.Color=HUD.ink
        Instance.new("UIScale",g).Name="Pop"
        g.Parent=p:FindFirstChildOfClass("PlayerGui")
        tally.gui=g
        tally.total="0"
    end
    tally.total=N.add(tally.total,tostring(amount))
    tally.last=now
    tally.id+=1
    local id=tally.id
    local label=g.Value
    label.Text="+"..N.fmt(tally.total).." Speed"
    label.TextColor3=tallyColor(level or 1)
    label.TextTransparency=0
    label.UIStroke.Transparency=0
    g.Icon.ImageTransparency=0
    local pop=g:FindFirstChild("Pop",true)
    if pop then
        pop.Scale=1.28
        tween(pop,.22,{Scale=1})
    end
    task.delay(1.8,function()
        if tally.id~=id or not g.Parent then return end
        tween(label,.35,{TextTransparency=1})
        tween(label.UIStroke,.35,{Transparency=1})
        tween(g.Icon,.35,{ImageTransparency=1})
        task.delay(.36,function() if tally.id==id then g:Destroy() end end)
    end)
end
local rest={}
local function resting(v)
    local cf=rest[v] or v.CFrame
    rest[v]=cf
    return cf
end
local function settle(v,cf,info)
    if not v.Parent then rest[v]=nil return end
    local move=TS:Create(v,info,{CFrame=cf})
    move.Completed:Once(function(state) if state==Enum.PlaybackState.Completed then rest[v]=nil end end)
    move:Play()
end
function F.upgrade(player,kind,slot)
    local pen=W.Pens:FindFirstChild(tostring(slot))
    local root=player.Character and player.Character.PrimaryPart
    if not root or not pen then return end
    local ranch=kind=="Ranch"
    local mill=kind=="Mill"
    local gate=pen:FindFirstChild("Gate")
    local treadmill=pen:FindFirstChild("Mill")
    local belt=treadmill and treadmill:FindFirstChild("Belt")
    if ranch and not gate or mill and not belt then return end
    local center=ranch and gate.Position or mill and belt.Position or root.Position
    if (center-workspace.CurrentCamera.CFrame.Position).Magnitude>115 then return end
    burst(center+V(0,2,0),"ffda35",33)
    halo(center-V(0,ranch and 0 or 2.5,0),V(0,1,0),V(1,0,0),ranch and 14 or 8,hex("ffda35"),.6,true)
    if player==p then F.sound("win",.12,1.12) end
    if ranch then
        -- Ranch upgrade (playtest stage 3): the new fence colour sweeps out from the
        -- gate as a bounce wave, lanterns and bushes grow in, and a level plate rises.
        task.wait(.05)
        local board=pen:FindFirstChild("RanchBoard")
        if not board or not gate.Parent then return end
        local level=board:GetAttribute("Level") or 1
        local plate=part(center+V(0,7,0),"ffffff")
        plate.Transparency=1
        local gui=Instance.new("BillboardGui",plate)
        gui.Size=UDim2.fromOffset(260,74)
        gui.RootLocalizationTable=HUD.locale
        gui.LightInfluence=0
        gui.MaxDistance=140
        for i,line in {{"RANCH LV "..level,"ffe27a",0,.6},{(C.RanchSlots[level] or 0).." pet slots","9fe26f",.58,.42}} do
            local t=Instance.new("TextLabel",gui)
            t.BackgroundTransparency=1
            t.Position=UDim2.fromScale(0,line[3])
            t.Size=UDim2.fromScale(1,line[4])
            t.FontFace=HUD.font
            t.TextScaled=true
            t.Text=line[1]
            t.TextColor3=hex(line[2])
            local s=Instance.new("UIStroke",t)
            s.Thickness=3
            s.Color=HUD.ink
            task.delay(2,function() tween(t,.4,{TextTransparency=1}) tween(s,.4,{Transparency=1}) end)
        end
        local pop=Instance.new("UIScale",gui:FindFirstChildOfClass("TextLabel"))
        pop.Scale=.3
        TS:Create(pop,TweenInfo.new(.35,Enum.EasingStyle.Back),{Scale=1}):Play()
        tween(plate,2.4,{Position=plate.Position+V(0,3,0)})
        Debris:AddItem(plate,2.5)
        if F.reduced then return end
        local parts={}
        for _,v in pen:GetChildren() do
            if v.Name=="Rail" or v.Name=="Trim" or v.Name=="Cap" then table.insert(parts,v)
            elseif v.Name=="fence1" then
                for _,q in v:GetChildren() do if q:IsA("BasePart") then table.insert(parts,q) end end
            end
        end
        for n,v in parts do
            local cf=resting(v)
            task.delay((cf.Position-center).Magnitude*.011,function()
                if not v.Parent then rest[v]=nil return end
                v.CFrame=cf+V(0,1.3,0)
                settle(v,cf,TweenInfo.new(.45,Enum.EasingStyle.Bounce))
                if n%9==0 then burst(cf.Position+V(0,1.6,0),"ffe27a",4) end
            end)
        end
        local decor=pen:FindFirstChild("Decor")
        if decor then
            for _,v in decor:GetDescendants() do
                if v:IsA("BasePart") and v.Name~="Power" and not v:FindFirstAncestor("Treadmill") then
                    local cf=v.CFrame
                    v.CFrame=cf-V(0,3,0)
                    task.delay(.15+(cf.Position-center).Magnitude*.013,function()
                        if v.Parent then TS:Create(v,TweenInfo.new(.5,Enum.EasingStyle.Back),{CFrame=cf}):Play() end
                    end)
                end
            end
        end
        return
    end
    if player==p then
        if mill then punch(-6,.22,.53) else punch(-5,.1,.35) end
    end
    if F.reduced or not mill then return end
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
-- Shared client art. Only the server's equipped rank selects a look.
local motifs={"Glint","Glint","Glint","Star","StarSun","Glint","Star","Glint","MoonDusk","Star",
    "Ring","FlameFire","FlameVoid","Ring","SnowIce","BlossomPink","FlakeIce","Glint","StarSun","FlameFire"}
local spectra={
    [7]={"ff375f","ff9c22","ffef3d","37ff69","21daff","546aff","e033ff"},
    [8]={"ffffff","ff153c","550017","ff2033","ff9a94","dc0023"},
    [9]={"ffffff","413b57","131025","a59fde","242238"},
    [10]={"f3a5ff","685aff","200b60","3288ff","df2bff"},
    [11]={"c4ffff","4bbfff","ffffff","287aca"},
    [12]={"fff85a","ff591c","68102c","ff3800","220d29"},
    [17]={"ffffff","68faff","99aaff","ffbbfc","80eaff"},
    [18]={"fcff91","5cff92","15ffdf","547aff","e936ff"},
    [19]={"fffcca","ffe230","ff7e02","7f2213"},
    [20]={"fffed5","ffed32","ff700c","f21e17","511334","221637"},
}
local function equipTrail(a,root)
    local rank=a.trail
    local item=C.Trails[rank]
    local body,tail=hex(item[5]),hex(item[7])
    local keys={}
    local colors=spectra[rank] or {"ffffff",item[5],item[5],item[7]}
    for i,c in colors do
        table.insert(keys,ColorSequenceKeypoint.new((i-1)/(#colors-1),hex(c)))
    end
    a.anchors={}
    a.ribbons={}
    local function anchor(x,y)
        local at=Instance.new("Attachment")
        at.Position=V(x,y,.76)
        at.Parent=root
        table.insert(a.anchors,at)
        return at
    end
    local function ribbon(x,y,width,seq,glow)
        local tr=Instance.new("Trail")
        tr.Name="RunnerTrail"
        tr.Attachment0=anchor(x,y+width*.5)
        tr.Attachment1=anchor(x,y-width*.5)
        tr.FaceCamera=true
        tr.Color=seq
        tr.LightEmission=glow
        tr.LightInfluence=0
        tr.WidthScale=NumberSequence.new(1,.04)
        tr.Transparency=NumberSequence.new(.13,1)
        tr.MinLength=.22
        tr.MaxLength=42
        tr.Parent=tr.Attachment0
        table.insert(a.ribbons,tr)
        return tr
    end
    local laser=rank==8
    local main=ribbon(0,-.38,laser and .42 or 1.65,ColorSequence.new(keys),.32)
    local edge=ColorSequence.new(body:Lerp(hex("ffffff"),.68),tail)
    ribbon(-.48,.5,.18,edge,.85)
    if rank>=7 then
        ribbon(.48,-1.22,laser and .21 or .32,edge,.76)
    end
    local e=S.particles(main.Attachment1,item[5],rank<7 and 5 or 13)
    e.Texture="rbxassetid://"..MutationFX.art[motifs[rank]]
    e.Lifetime=NumberRange.new(.23,.48)
    e.Color=ColorSequence.new(hex("ffffff"),body)
    e.Speed=NumberRange.new(2,7)
    e.SpreadAngle=Vector2.new(75,75)
    e.RotSpeed=NumberRange.new(-95,95)
    e.LightInfluence=0
    e.LightEmission=.38
    a.sparks=e
end
local function trailStep(a,h,training)
    local speed=h.WalkSpeed
    if speed~=a.ribbonSpeed or a.reduced~=F.reduced then
        a.ribbonSpeed=speed
        a.reduced=F.reduced
        for i,tr in a.ribbons do
            tr.Enabled=i==1 or not F.reduced
            local length=F.reduced and 15 or 28+a.trail*.55
            tr.Lifetime=math.clamp(length/math.max(speed,1),.064,.48)*(1-(i-1)*.14)
        end
    end
    local active=not training and not F.reduced and h.MoveDirection.Magnitude>.1
    if a.sparks.Enabled~=active then a.sparks.Enabled=active end
end
local function clean(player)
    local a=actors[player]
    if not a then return end
    if a.anchors then for _,at in a.anchors do at:Destroy() end end
    a.model:Destroy()
    if a.ik then a.ik:Destroy() end
    if a.left then a.left:Destroy() end
    actors[player]=nil
end
Players.PlayerRemoving:Connect(clean)
local equipping={}
local function actor(player,root,h)
    local tier=player:GetAttribute("Tier") or 1
    local id=player:GetAttribute("Carry")
    -- A cold pet bake can yield across frames or a character stream-out.
    local model
    if id then
        equipping[player]=true
        local ok,result=pcall(Models.clone,C.Animals[id][1],nil,player:GetAttribute("Variant"))
        equipping[player]=nil
        if not ok then
            warn("Carry model unavailable",id,result)
            equipping[player]=true
            task.delay(.5,function() equipping[player]=nil end)
            return
        end
        model=result
        if not Models.visible(model) then
            model:Destroy()
            equipping[player]=true
            task.delay(.5,function() equipping[player]=nil end)
            return
        end
    else
        model=cutter(tier)
    end
    if not player.Parent or not root.Parent or root.Parent~=player.Character or id~=player:GetAttribute("Carry") then
        model:Destroy()
        return
    end
    local sizeId=player:GetAttribute("CarrySize") or 2
    local height=2.85*C.carryScale(sizeId,id)
    if id then
        model:ScaleTo(height/model:GetExtentsSize().Y)
        for _,part in model:GetDescendants() do
            if part:IsA("BasePart") then Models.finish(part,player:GetAttribute("Variant")) end
        end
        model:SetAttribute("Mutation",player:GetAttribute("Variant"))
        Models.dress(model)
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
    end
    a.trail=player:GetAttribute("Trail") or 0
    a.variant=player:GetAttribute("Variant")
    if a.trail>0 then equipTrail(a,root) end
    actors[player]=a
    return a
end
local function updateActor(player,now,dt)
    if equipping[player] then return end
    local char=player.Character
    local root=char and char:FindFirstChild("HumanoidRootPart")
    local h=char and char:FindFirstChildOfClass("Humanoid")
    if not root or not h or h.Health<=0 then clean(player) return end
    local a=actors[player]
    if player~=p and a and a.root==root and (root.Position-workspace.CurrentCamera.CFrame.Position).Magnitude>180 then
        local _,visible=workspace.CurrentCamera:WorldToViewportPoint(root.Position)
        if not visible and now<(a.nextFar or 0) then
            a.skipped=(a.skipped or 0)+dt
            return
        end
        a.nextFar=now+.1
    end
    if a and a.skipped then dt+=a.skipped a.skipped=nil end
    if not a or a.root~=root or a.trail~=(player:GetAttribute("Trail") or 0) or a.variant~=player:GetAttribute("Variant") or a.sizeId~=(player:GetAttribute("CarrySize") or 2) or a.id~=player:GetAttribute("Carry") or a.tier~=(player:GetAttribute("Tier") or 1) then
        clean(player)
        if player:GetAttribute("Carry") then
            -- A cold sculpt can take multiple frames. Keep the render callback non-yielding.
            task.spawn(actor,player,root,h)
            return
        end
        a=actor(player,root,h)
        if not a then return end
    end
    local training=(player==p and F.localTraining or player~=p and player:GetAttribute("Training")==true) and not a.id
    if a.ribbons then trailStep(a,h,training) end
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
    -- Fast kick, recoil through the wrist, then a smaller push back into the cut.
    local age=now-(a.impact or -1)
    local recoil=0
    if not F.reduced then
        if age<.19 then
            recoil=(a.force or 1)*math.sin(age*33+.32)*math.exp(-11*age)*(1-math.max(0,(age-.15)/.04))
        end
        hand+=V(-.045*recoil,.092*recoil+math.sin(now*73)*a.rpm*.014,.46*recoil+math.cos(now*53)*a.rpm*.022)
    end
    if a.handTarget then a.handTarget.Position=hand end
    -- IK guides the pose. Bind the grip to the animated hand, including rig and stride offsets.
    local wrist=a.wrist and a.wrist.Position or root.CFrame*hand
    local follow=math.clamp(velocity.X*.004,-.12,.12)
    local grip=CF(wrist)*root.CFrame.Rotation*A(0,yaw*a.rpm+.075*inspect-.07*walk-follow,0)
        *A(-.102+pitch*a.rpm+.12*inspect-.27*raise-.07*walk+.058*rise+.015*math.sin(2.8*t-.7)+.125*recoil,
            -.018+.038*swing,-.09-.12*inspect-.065*swing-.064*recoil)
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
        -- Contact glow on the egg surface (replaces the old neon bar from tip to egg):
        -- a light, a soft flicker and sparks thrown back toward the drill.
        local tint=hex(C.Drills[a.tier][4])
        if a.contact and not a.contact.Parent then a.contact=nil end
        if drilling and not a.contact then
            local c=part(a.target,"ffffff",V(.2,.2,.2))
            c.Name="DrillContact"
            c.Transparency=1
            local light=Instance.new("PointLight",c)
            light.Range=7
            light.Shadows=false
            local glow=Instance.new("ParticleEmitter",c)
            glow.Name="Glow"
            glow.Texture="rbxasset://textures/particles/forcefield_glow_main.dds"
            glow.LightEmission=1
            glow.LightInfluence=0
            glow.LockedToPart=true
            glow.Speed=NumberRange.new(0)
            glow.Lifetime=NumberRange.new(.12,.2)
            glow.Rate=30
            glow.Size=NumberSequence.new(1.3,.6)
            glow.Transparency=NumberSequence.new(.2,1)
            local sparks=Instance.new("ParticleEmitter",c)
            sparks.Name="Sparks"
            sparks.Texture="rbxasset://textures/particles/sparkles_main.dds"
            sparks.LightEmission=1
            sparks.LightInfluence=0
            sparks.Speed=NumberRange.new(7,14)
            sparks.SpreadAngle=Vector2.new(38,38)
            sparks.Acceleration=V(0,-30,0)
            sparks.Lifetime=NumberRange.new(.18,.36)
            sparks.Rate=28
            sparks.Size=NumberSequence.new(.28,0)
            c.Parent=a.model
            a.contact=c
            a.contactParts={light=light,glow=glow,sparks=sparks}
        end
        local c=a.contact
        if c then
            local on=drilling and a.rpm>.2 and not F.reduced
            local q=a.contactParts
            if on then
                local tip=(pos*CF(0,0,-1.875)).Position
                local back=tip-a.target
                c.CFrame=CF(a.target,a.target+(back.Magnitude>.05 and back.Unit or V(0,1,0)))*A(math.pi/2,0,0)
                q.light.Color=tint
                q.light.Brightness=1.1+.36*math.sin(now*40)+math.max(0,recoil)*2
                if q.last~=a.impact then
                    q.last=a.impact
                    q.sparks:Emit(4)
                end
                q.glow.Color=ColorSequence.new(hex("ffffff"),tint)
                q.sparks.Color=ColorSequence.new(hex("fff6d8"),tint)
            end
            if q.glow.Enabled~=on then
                q.glow.Enabled=on
                q.sparks.Enabled=on
                q.light.Enabled=on
            end
        end
    end
end
-- Match the server's pickup window, including time spent streaming or baking a pet.
local registering={}
local function register(m,retry)
    if not m:IsA("Model") or not m.Parent or poses[m] or registering[m] then return end
    local spec=C.Animals[m:GetAttribute("Animal")]
    if not spec then return end
    local rarity=spec[4]
    local info=m:FindFirstChild("Marker") and m.Marker:FindFirstChild("Info")
    if info and rarity~=C.Rift.tier then K.rarity(info.Title,rarity) end
    local ticket={}
    registering[m]=ticket
    local ok,err=pcall(Models.attach,m,true)
    if registering[m]~=ticket then return end
    if not ok then warn("Pet attach failed",m.Name,err) end
    if not m.Parent then registering[m]=nil return end
    if not ok or not Models.visible(m) then
        -- A transient allocation failure must not leave only the invisible bounds.
        task.delay(retry or .6,function()
            if registering[m]~=ticket then return end
            registering[m]=nil
            register(m,math.min(6,(retry or .6)*2))
        end)
        return
    end
    registering[m]=nil
    Models.dress(m)
    local initial=m:GetPivot()
    local fresh=m.Parent==W.Hatchlings and m:GetAttribute("Fresh")
    local left=fresh and (m:GetAttribute("Locked") or 0)-workspace:GetServerTimeNow() or 0
    local age=fresh and math.clamp(C.HatchLock-left,0,C.HatchLock) or 0
    local pose={base=initial,offset=rand:NextNumber(0,6),start=os.clock()-age,scale=m:GetScale()}
    poses[m]=pose
    if left<=0 or (initial.Position-workspace.CurrentCamera.CFrame.Position).Magnitude>=95 then return end
    if age<.55 then reward(C.petGrade(rarity)) end
    if F.reduced then return end
    local host=m:FindFirstChild("Bounds") or m.PrimaryPart or m:FindFirstChildWhichIsA("BasePart")
    if not host then return end
    local height=math.max(1,(initial.Position.Y-C.floorY(initial.Position.Z))*2)
    local radius=math.clamp(height*(1.12+math.min(rarity,6)*.054),3.7,22)
    local tint=hex(C.Colors[rarity])
    pose.hatch=true
    pose.height=math.clamp(height*.56,2.4,6)
    pose.dust=math.clamp(height*.6,2.2,8)
    pose.rays,pose.light=FX.rays(host,radius,tint,rarity)
    Debris:AddItem(pose.light,left+.08)
    if age<.32 then
        local existing=m:FindFirstChildOfClass("Highlight")
        local glow=existing or Instance.new("Highlight",m)
        local target={FillColor=glow.FillColor,FillTransparency=existing and glow.FillTransparency or 1,
            OutlineColor=glow.OutlineColor,OutlineTransparency=existing and glow.OutlineTransparency or 1}
        glow.DepthMode=Enum.HighlightDepthMode.Occluded
        glow.FillColor=hex("fffdeb")
        glow.FillTransparency=.06
        glow.OutlineColor=tint
        glow.OutlineTransparency=0
        TS:Create(glow,TweenInfo.new(.3,Enum.EasingStyle.Sine),target):Play()
        if not existing then Debris:AddItem(glow,.35) end
        FX.flash(initial.Position,math.min(15,radius*1.35),tint)
        FX.ring(initial.Position,math.min(14,radius*1.25),tint,.62)
    end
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
-- Tilt over the stance length so front and rear feet roll through grade changes together.
local function volcanicPose(cf,L)
    local z=cf.Position.Z
    local half=3.12*L.s
    local front,back=C.floorY(z+half),C.floorY(z-half)
    local pitch=math.atan2(back-front,2*half)
    local pivot=L.data.joints[1].pivot
    local center=V(cf.Position.X,(front+back)*.5,cf.Position.Z)
    return CF(center)*A(pitch,0,0)*cf.Rotation*CF(-V(unpack(pivot))*L.s)
end

-- Footprints and glow of the rigged guardians that patrol. steps are the contact phases of the Walk clip.
local TRACKS={
    Pyrotusk={name="PyrotuskTrack",texture="rbxasset://textures/particles/fire_main.dds",hot="ff690d",cold="671017",
        spark={"ffdd53","ff3605"},size=1.5,core="ff5011",anchor="TailTip",tint={"ff6850","fff7cf"},
        -- Four staggered phases in animations/mammoth.py.
        steps={Palm_L=0,Palm_R=.5,Foot_L=.71,Foot_R=.21}},
    -- Lateral sequence in animations/elephant.py.
    Jadecolossus={name="JadeTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="ffc93c",cold="1f8a60",
        spark={"ffe68a","2bff8e"},size=.9,core="ffc65a",anchor="Back",tint={"b4c8bc","ffffff"},
        steps={Foot_L=0,Palm_L=.25,Foot_R=.5,Palm_R=.75}},
    Crowntyrant={name="EmberTrack",texture="rbxasset://textures/particles/fire_main.dds",hot="ffb02e",cold="3f7a2c",
        spark={"ffd45a","ff6a1c"},size=.9,core="ffb04a",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Foot_R=.5}},
    Morelmonarch={name="SporeTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="5ffff0",cold="1f8f9c",
        spark={"5ffff0","ff86cf"},size=.8,core="6ffbf0",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Foot_R=.5}},
    Marshmallow={name="JamTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="ff8fb4",cold="c8486e",
        spark={"fff0d0","ff8fb4"},size=0.8,core="ff9ec8",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Foot_R=.02}},
    Longspring={name="OilTrack",texture="rbxasset://textures/particles/smoke_main.dds",hot="ffb33d",cold="5a4a3c",
        spark={"ffe0a0","8a8070"},size=1.1,core="ff9a4a",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Foot_R=.5}},
    Solstice={name="StarTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="fff0a0",cold="3ba2ea",
        spark={"fff0a0","9af3e0"},size=0.9,core="cfe0ff",anchor="Back",tint={"c6c6c6","ffffff"},
        steps={}},
    Sunshell={name="SunTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="ffc13a",cold="b0561c",
        spark={"ffe08a","35ffdc"},size=0.8,core="ffbf4a",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={ClawA_L=0,ClawB_R=0,ClawC_L=0,ClawA_R=.5,ClawB_L=.5,ClawC_R=.5}},
    Frostmaw={name="IceTrack",texture="rbxasset://textures/particles/smoke_main.dds",hot="bff0ff",cold="4f9fd0",
        spark={"ffffff","9fe6ff"},size=1.2,core="4fe6ff",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Foot_R=.5}},
    Regent={name="GoldTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="ffd98a",cold="bfb3d6",
        spark={"fff3c4","5fd6ff"},size=0.9,core="ffe2a0",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Palm_L=.25,Foot_R=.5,Palm_R=.75}},
    Overcharge={name="VoltTrack",texture="rbxasset://textures/particles/sparkles_main.dds",hot="28f0ff",cold="5a2fd0",
        spark={"ffe03a","28f0ff"},size=1,core="45e6ff",anchor="Gem",tint={"c6c6c6","ffffff"},
        steps={Foot_L=0,Palm_R=.06,Foot_R=.5,Palm_L=.56}},
}
local function firePrint(foot,scale,look)
    look=look or TRACKS.Pyrotusk
    local p=foot.Position
    local slope=(C.floorY(p.Z-1)-C.floorY(p.Z+1))*.5
    local frame=CF(p.X,C.floorY(p.Z)+.1,p.Z)*A(math.atan(slope),0,0)
    local disc=Instance.new("Part")
    disc.Name=look.name
    disc.Shape=Enum.PartType.Cylinder
    disc.Anchored=true
    disc.CanCollide=false
    disc.CanQuery=false
    disc.CanTouch=false
    disc.CastShadow=false
    disc.Material=Enum.Material.Neon
    disc.Color=hex(look.hot)
    disc.Size=V(.07,2.14*scale,2.36*scale)
    disc.CFrame=frame*A(0,0,math.pi/2)
    disc.Parent=workspace
    local flame=Instance.new("ParticleEmitter")
    flame.Texture=look.texture
    flame.Color=ColorSequence.new(hex(look.spark[1]),hex(look.spark[2]))
    flame.LightEmission=1
    flame.LightInfluence=0
    flame.EmissionDirection=Enum.NormalId.Right
    flame.Rate=0
    flame.Lifetime=NumberRange.new(.48,.91)
    flame.Speed=NumberRange.new(1.7,3.8)
    flame.Size=NumberSequence.new(look.size*scale,0)
    flame.RotSpeed=NumberRange.new(-22,22)
    flame.Parent=disc
    flame:Emit(7)
    tween(disc,2.35,{Color=hex(look.cold),Transparency=1})
    Debris:AddItem(disc,2.4)
end

local function lavaSteps(L,look,state,now,distance)
    if not L.lava then
        L.lava={}
        for _,part in L.pieces do
            if part.Name:sub(-5)=="_Glow" then table.insert(L.lava,part) end
        end
        local light=Instance.new("PointLight")
        light.Name="MoltenCore"
        light.Range=10
        light.Color=hex(look.core)
        light.Shadows=false
        light.Parent=L.anchors[look.anchor]
        L.core=light
    end
    local pulse=.5+.5*math.sin(now*3.1)
    L.core.Enabled=not F.reduced and distance<110
    L.core.Brightness=1.5+1.6*pulse
    local tint=hex(look.tint[1]):Lerp(hex(look.tint[2]),pulse)
    for _,part in L.lava do part.Color=tint end
    local prev=L.lastPrintPhase
    L.lastPrintPhase=L.phase
    if not prev or F.reduced or distance>125 or L.speed<2 or state~="Patrol" then return end
    for bone,phase in look.steps do
        if (phase-prev)%1>0 and (phase-prev)%1<=(L.phase-prev)%1 then
            firePrint(L.motors[bone].Part1,L.s,look)
        end
    end
end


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
-- The face and its translated difficulty have separate sizing and outlines.
local function dressDifficulty(m,tag)
    if tag:GetAttribute("Dressed") then return end
    tag:SetAttribute("Dressed",true)
    local row=C.difficulty(m:GetAttribute("Zone") or tonumber(m.Name) or 1)
    local face=K.caption(tag.Title,.058,hex("140e14"))
    face.Position=UDim2.fromScale(0,0)
    face.Size=UDim2.fromScale(1,.54)
    K.face(face,row[2])
    local tint=hex(row[3])
    local ink=tint:Lerp(Color3.new(),.73)
    local detail=K.caption(tag.Detail,.079,ink)
    detail.AnchorPoint=Vector2.new(.5,.5)
    detail.Position=UDim2.fromScale(.5,.78)
    detail.Size=UDim2.fromScale(1,.4)
    detail.FontFace=K.difficultyFont
    detail.Text=row[1]
    detail.TextColor3=K.white
    local shade=detail:Clone()
    shade.Name="Shadow"
    shade.Position=UDim2.fromScale(.5,.797)
    shade.TextColor3=ink
    shade.Parent=tag
    detail.ZIndex=2
    K.create("UIGradient",detail,{Rotation=90,Color=ColorSequence.new(tint:Lerp(K.white,.14),tint)})
    Instance.new("UIScale",detail).Name="Beat"
    Instance.new("UIScale",shade).Name="Beat"
end
local distantTicks={}
local function retireGuardian(m)
    distantTicks[m]=nil
    pursuit[m]=nil
    Models.detach(m)
    m:SetAttribute("Rendering",nil)
end
W.Guardians.ChildRemoved:Connect(function(m)
    retireGuardian(m)
    local danger=m:FindFirstChild("Danger")
    if danger then danger:Destroy() end
    local glow=m:FindFirstChild("ChaseGlow",true)
    if glow then glow:Destroy() end
end)
-- Fast runners cross a whole biome in a second. Prepare immutable rig
-- templates during late-game training, one at a time, without spawning actors.
task.spawn(function()
    for i=4,#C.Zones do
        repeat task.wait(1) until p:GetAttribute("Training") and not N.less(p:GetAttribute("Speed") or "0","100000000000000")
        local m=W.Guardians:FindFirstChild(tostring(i))
        local key=m and m:GetAttribute("Sculpture")
        if key and R.Content.Rigs:FindFirstChild(key) and not Rig.ready(key) then
            Rig.warm(key,nil,true)
        end
    end
end)
local function guardian(m)
    if m:FindFirstChild("Danger") then return end
    local outline=Instance.new("Highlight",m)
    outline.Name="Danger"
    outline.Adornee=m
    outline.DepthMode=Enum.HighlightDepthMode.AlwaysOnTop
    outline.FillColor=hex("ff101b")
    outline.FillTransparency=.63
    outline.OutlineColor=hex("ff1924")
    outline.OutlineTransparency=0
    outline.Enabled=false
    local bounds=m:FindFirstChild("Bounds")
    if bounds then
        local glow=Instance.new("PointLight")
        glow.Name="ChaseGlow"
        glow.Color=hex("ff1020")
        glow.Brightness=2.4
        glow.Range=math.clamp(bounds.Size.Y*1.25,14,30)
        glow.Enabled=false
        glow.Parent=bounds
    end
end
W.Guardians.ChildAdded:Connect(guardian)
for _,m in W.Guardians:GetChildren() do task.spawn(guardian,m) end
for _,name in {"Hatchlings","Residents"} do
    local f=W:WaitForChild(name)
    f.ChildAdded:Connect(register)
    f.ChildRemoved:Connect(function(m)
        registering[m]=nil
        poses[m]=nil
        if m:GetAttribute("Sculpture") then Models.detach(m) end
    end)
    for _,m in f:GetChildren() do task.spawn(register,m) end
end
-- Project a connected fracture network onto the two authored rock meshes.
-- Only damaged deposits allocate lines. All stages share the same junctions.
local function veins(m,shell,stage)
    local egg=m:FindFirstChild("Egg")
    local surfaces={}
    for _,v in (egg or shell):GetChildren() do
        if v.Name=="Scale" or v.Name=="Resin" then table.insert(surfaces,v) end
    end
    if #surfaces==0 then return end
    local k=(shell:GetAttribute("Scale") or shell.Foot.Size.X/7.7)*m:GetScale()
    local center=egg and egg:GetPivot().Position or m:GetPivot().Position+V(0,2.85*k,0)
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
        if v.Name~="Resin" then continue end
        local outer=v.Size.Y>7*k
        tween(v,.13,{Transparency=(outer and .19 or .62)+stage*(outer and .041 or .049)})
    end
    shell:SetAttribute("Fractures",stage)
end
-- Client-only deposit dressing. Nearby eggs swap their server parts for a baked voxel mesh
-- (EggMesh) and gain a shimmering aura bubble, orbiting light orbs with swoosh trails, a
-- spinning ground ring, theme particles and a white outline on the closest few.
-- Far eggs keep only their static glow; every animated piece pauses beyond 95 studs.
local deposits={}
local EggArt=require(R.EggArt)
local EggMesh=require(R.EggMesh)
local PARTICLE="rbxasset://textures/particles/"
-- texture, tint index or hex, rising speed, acceleration Y, rate, size, light emission
local THEME_FX={
    jungle={"SquareParticle.png","6dcb41",2.5,-.6,5,.32,.5},
    valley={"forcefield_glow_main.dds",4,1.6,.8,6,.55,1},
    plush={"sparkles_main.dds","ff8fc8",1.8,.2,7,.6,.8},
    cursed={"fire_main.dds",4,2.6,2.5,9,.9,1},
    factory={"fire_sparks_main.dds","ffb347",5,-6,12,.45,1},
    celestial={"sparkles_main.dds","fff2a0",1.6,.4,9,.8,1},
    savanna={"fire_sparks_main.dds","ffd84a",3.5,2,10,.4,1},
    frost={"sparkles_main.dds","ffffff",1.2,-1.6,10,.5,.9},
    marble={"sparkles_main.dds","ffd75a",1.4,.3,8,.55,1},
    neon={"SquareParticle.png",4,3.5,1.5,10,.28,1},
    vault={"SquareParticle.png","ffd24a",2.4,-2.5,7,.3,.8},
    event={"sparkles_main.dds",4,2,.5,10,.7,1},
    jackpot={"sparkles_main.dds","ffffff",3,.8,24,1,1},
}
local function anchorPart(name,parent,size)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.CastShadow=false
    p.Transparency=1
    p.Size=size or V(.1,.1,.1)
    p.Parent=parent
    return p
end
local function orbitRing(parent,radius,color,width)
    local pivot=anchorPart("EggRing",parent)
    local beams={}
    for i=0,3 do
        local angle=i*math.pi/2
        local x=V(math.cos(angle),0,math.sin(angle))
        local y=V(-x.Z,0,x.X)
        local a,b=Instance.new("Attachment",pivot),Instance.new("Attachment",pivot)
        a.Position=x*radius
        b.Position=y*radius
        a.Axis=y
        b.Axis=-x
        a.SecondaryAxis=V(0,1,0)
        b.SecondaryAxis=V(0,1,0)
        local beam=Instance.new("Beam")
        beam.Attachment0=a
        beam.Attachment1=b
        beam.CurveSize0=radius*.552
        beam.CurveSize1=radius*.552
        beam.Segments=12
        beam.Width0=width
        beam.Width1=width*.35
        beam.FaceCamera=true
        beam.LightEmission=1
        beam.LightInfluence=0
        beam.Color=ColorSequence.new(color:Lerp(hex("ffffff"),.35),color)
        beam.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(1,.7)})
        beam.Parent=pivot
        table.insert(beams,beam)
    end
    return pivot,beams
end
local function emitter(parent,spec,accent,k)
    local e=Instance.new("ParticleEmitter")
    e.Texture=PARTICLE..spec[1]
    spec={spec[1],spec[2],spec[3],spec[4],spec[5]*1.5,spec[6]*1.3,spec[7]}
    local tint=type(spec[2])=="number" and accent or hex(spec[2])
    e.Color=ColorSequence.new(hex("ffffff"),tint)
    e.LightEmission=spec[7]
    e.LightInfluence=0
    e.Lifetime=NumberRange.new(1,1.8)
    e.Speed=NumberRange.new(spec[3]*.6,spec[3])
    e.Acceleration=V(0,spec[4],0)
    e.SpreadAngle=Vector2.new(25,25)
    e.Rate=spec[5]
    e.Rotation=NumberRange.new(0,360)
    e.RotSpeed=NumberRange.new(-120,120)
    e.Size=NumberSequence.new({NumberSequenceKeypoint.new(0,0),NumberSequenceKeypoint.new(.25,spec[6]*k),NumberSequenceKeypoint.new(1,0)})
    e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.1),NumberSequenceKeypoint.new(.8,.3),NumberSequenceKeypoint.new(1,1)})
    e.Shape=Enum.ParticleEmitterShape.Sphere
    e.ShapeStyle=Enum.ParticleEmitterShapeStyle.Surface
    e.ShapeInOut=Enum.ParticleEmitterShapeInOut.Outward
    e.Parent=parent
    return e
end
local function dressEgg(m,egg)
    local kind=m:GetAttribute("Kind")
    local pal=EggArt.palette(kind)
    local theme=EggArt.theme(kind)
    local tier=C.petGrade(C.Rocks[kind][2])
    -- Replication does not keep child order, so measure the narrowest shell layer (0.72 x 2).
    local narrow=math.huge
    for _,v in egg:GetChildren() do
        if v.Name=="Scale" then narrow=math.min(narrow,v.Size.X) end
    end
    local k=narrow<math.huge and narrow/1.44 or 1
    -- Theme colour stays on the wisps; the aura reads rarity, and grows with it.
    local themeTint=hex(pal[4])
    local accent=hex(C.Colors[math.clamp(tier,1,#C.Colors)])
    local luck=m:GetAttribute("LuckBoost")
    local lucky=luck and luck>=25
    local fx={egg=egg,k=k,rings={},beams={},emitters={},orbs={},on=true,seed=rand:NextNumber(0,6),accent=accent,glow={},rainbow=lucky}
    eggFx[m]=fx
    if tier>=2 or lucky then
        local ground,beams=orbitRing(m,2.6*k,accent,(.18+tier*.05)*k)
        table.insert(fx.rings,{pivot=ground,tilt=0,speed=1.2,bob=0,ground=true})
        for _,b in beams do table.insert(fx.beams,b) end
    end
    -- Orbiting light orbs leave curved swoosh trails: none below Rare, one per tier above.
    for i=1,lucky and math.min(5,C.luckStep(luck)-4) or math.max(0,tier-2) do
        local orb=anchorPart("EggOrb",m,V(.58,.58,.58)*k)
        orb.Shape=Enum.PartType.Ball
        orb.Material=Enum.Material.Neon
        orb.Color=hex("ffffff"):Lerp(accent,.25)
        orb.Transparency=0
        local a0,a1=Instance.new("Attachment",orb),Instance.new("Attachment",orb)
        a0.Position=V(0,.42,0)*k
        a1.Position=V(0,-.42,0)*k
        local trail=Instance.new("Trail")
        trail.Attachment0=a0
        trail.Attachment1=a1
        trail.Lifetime=.6
        trail.LightEmission=1
        trail.LightInfluence=0
        trail.FaceCamera=true
        trail.WidthScale=NumberSequence.new(1,.1)
        trail.Color=ColorSequence.new(hex("ffffff"),accent)
        trail.Transparency=NumberSequence.new(0,1)
        trail.Parent=orb
        local glowE=Instance.new("ParticleEmitter")
        glowE.Texture=PARTICLE.."forcefield_glow_main.dds"
        glowE.Color=ColorSequence.new(accent)
        glowE.LightEmission=1
        glowE.Lifetime=NumberRange.new(.25)
        glowE.Rate=14
        glowE.Speed=NumberRange.new(0)
        glowE.Size=NumberSequence.new(1.1*k,0)
        glowE.LockedToPart=true
        glowE.Parent=orb
        table.insert(fx.orbs,{part=orb,trail=trail,radius=(2.25+(i%3)*.25)*k,tilt=math.sin(i*2.3)*.8,speed=(i%2==0 and -1 or 1)*(1.6+(i%3)*.6),phase=i*2.1})
        table.insert(fx.emitters,glowE)
    end
    local core=anchorPart("EggWisps",m,V(1,1,1)*k)
    core.CFrame=egg:GetPivot()
    fx.core=core
    if lucky then
        fx.aura=FX.egg(core,luck,k)
        fx.born=os.clock()-math.max(0,workspace:GetServerTimeNow()-(m:GetAttribute("Born") or 0))
    end
    table.insert(fx.emitters,emitter(core,THEME_FX[theme] or THEME_FX.event,themeTint,k))
    if tier>=3 or lucky then
        local bubbles=emitter(core,{"forcefield_glow_main.dds",4,1.1,.6,tier,1.1,.7},accent,k)
        table.insert(fx.emitters,bubbles)
    end
    -- Ground vortex and a pulsing shockwave ring lying flat under the egg.
    local base=anchorPart("EggBase",m,V(.2,.2,.2))
    base.CFrame=CF(egg:GetPivot().Position-V(0,1.6*k,0))
    fx.base=base
    local function flat(texture,rate,life,size0,size1,rot)
        local e=Instance.new("ParticleEmitter")
        e.Texture=PARTICLE..texture
        e.Color=ColorSequence.new(accent:Lerp(hex("ffffff"),.3),accent)
        e.LightEmission=1
        e.LightInfluence=0
        e.Orientation=Enum.ParticleOrientation.VelocityPerpendicular
        e.EmissionDirection=Enum.NormalId.Top
        e.Speed=NumberRange.new(.05)
        e.SpreadAngle=Vector2.new(0,0)
        e.Lifetime=NumberRange.new(life)
        e.Rate=rate
        e.Rotation=NumberRange.new(0,360)
        e.RotSpeed=NumberRange.new(rot,rot)
        e.Size=NumberSequence.new(size0*k,size1*k)
        e.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.2),NumberSequenceKeypoint.new(.6,.4),NumberSequenceKeypoint.new(1,1)})
        e.Parent=base
        table.insert(fx.emitters,e)
    end
    if tier>=4 or lucky then flat("forcefield_vortex_main.dds",1.6,1.4,3.4,3.9,140) end
    if tier>=3 or lucky then flat("explosion01_shockwave_main.dds",.4+tier*.06,1.3,1.5,4.6,0) end
    fx.kind=kind
    fx.m=m
    return fx
end
-- The baked voxel mesh only lives while the egg is near; far eggs fall back to the part egg.
local function swapIn(fx)
    if fx.loading or fx.mesh or os.clock()<(fx.retry or 0) then return end
    fx.loading=true
    task.defer(function()
        if eggFx[fx.m]~=fx then return end
        local ok=EggMesh.acquire(fx.kind)
        fx.loading=false
        if not ok then fx.retry=os.clock()+.18 return end
        fx.acquired=true
        local m,egg=fx.m,fx.egg
        local model=eggFx[m]==fx and m.Parent and egg.Parent and EggMesh.build(fx.kind)
        if not model then
            fx.acquired=false
            EggMesh.release(fx.kind)
            return
        end
        model:ScaleTo(fx.k)
        model:PivotTo(egg:GetPivot())
        for _,v in egg:GetDescendants() do
            if v:IsA("BasePart") then v.LocalTransparencyModifier=1 end
        end
        model.Parent=m
        fx.mesh=model
        table.clear(fx.glow)
        for _,q in model:GetChildren() do
            if q.Name=="Body" then fx.body=q elseif q.Name=="Glow" then table.insert(fx.glow,q) end
        end
    end)
end
local function swapOut(fx)
    if not fx.mesh then return end
    fx.mesh:Destroy()
    fx.mesh=nil
    fx.body=nil
    table.clear(fx.glow)
    for _,v in fx.egg:GetDescendants() do
        if v:IsA("BasePart") then v.LocalTransparencyModifier=0 end
    end
    if fx.acquired then fx.acquired=false EggMesh.release(fx.kind) end
end
local function undress(m,fx)
    eggFx[m]=nil
    swapOut(fx)
    for _,ring in fx.rings do ring.pivot:Destroy() end
    for _,orb in fx.orbs do orb.part:Destroy() end
    fx.core:Destroy()
    fx.base:Destroy()
end
local function releaseOre(deposit)
    if deposit.aura then deposit.aura:Destroy() deposit.aura=nil end
    Ore.release(deposit.ore)
    for _,p in deposit.hidden do p.LocalTransparencyModifier=0 end
    deposit.ore,deposit.hidden=nil,nil
end
W.Fossils.ChildRemoved:Connect(function(m)
    local deposit=deposits[m]
    deposits[m]=nil
    if deposit and deposit.connection then deposit.connection:Disconnect() end
    if deposit and deposit.special then deposit.special:Disconnect() end
    if deposit and deposit.ore then releaseOre(deposit) end
    if eggFx[m] then undress(m,eggFx[m]) end
    if deposit and m:GetAttribute("ShellPose") then deposit.egg:Destroy() end
end)
-- ExpeditionClient keeps the caption at this height and in front of its own egg.
local function liftLabel(m,deposit)
    local info=m:FindFirstChild("Marker") and m.Marker:FindFirstChild("Info")
    if not info then return end
    info:SetAttribute("Reach",deposit.ore.artReach)
    info:SetAttribute("Lift",m:GetPivot().Y+deposit.ore.artTop+.7-m.Marker.Position.Y)
end
local outlines={}
local updateHooks={}
local white=hex("ffffff")
local function updateEggs(now,travel)
    local cam=workspace.CurrentCamera.CFrame.Position
    -- Don't start a cold bake if the shell will leave range before it can
    -- finish. Already resident meshes and exact part previews remain visible.
    local forecast=cam+travel*math.clamp(travel.Magnitude/360,.5,1.3)
    local near={}
    local created=false
    for m,deposit in deposits do
        if deposit.concept then
            local distance=(deposit.center-cam).Magnitude
            local key=deposit.look
            local near,far=Ore.range(key)
            if distance>far then
                if deposit.ore then releaseOre(deposit) end
                if deposit.painted~=key then updateHooks.paint(deposit,m,key) end
                deposit.since=nil
                continue
            end
            local ready=Ore.ready(key,m:GetAttribute("Maw"),(deposit.center-forecast).Magnitude>far)
            if deposit.light and not deposit.ore and distance<near then
                deposit.since=deposit.since or now
                if now-deposit.since>12 then updateHooks.fallback(m,deposit) end
            end
            -- The old look stays until the new mesh is baked, so a stone never blinks out.
            if deposit.ore and deposit.key~=key and ready and not created then
                releaseOre(deposit)
                if distance<140 and not F.reduced and m:GetAttribute("Special") then EventFX.awaken(deposit.center,m:GetAttribute("Special")) end
            end
            if not deposit.ore and not created and distance<near and m.Parent and ready then
                created=true
                deposit.ore=Ore.attach(m,deposit.ratio)
                deposit.key=key
                local special=m:GetAttribute("Special")
                if special then deposit.aura=EventFX.special(deposit.ore.model,special,m) end
                liftLabel(m,deposit)
                deposit.hidden={}
                for _,p in deposit.egg:GetDescendants() do
                    if p:IsA("BasePart") then
                        p.LocalTransparencyModifier=1
                        table.insert(deposit.hidden,p)
                    end
                end
            end
            if deposit.ore then
                Ore.step(deposit.ore,m,now,distance,F.reduced)
                if deposit.aura then deposit.aura:step(now,distance,F.reduced) end
            end
            continue
        end
        local fx=eggFx[m]
        if not fx then
            if created or (deposit.center-cam).Magnitude>=175 or not m.Parent or not deposit.egg.Parent then continue end
            created=true
            fx=dressEgg(m,deposit.egg)
        end
        local center=fx.egg:GetPivot().Position
        local d=(center-cam).Magnitude
        if d>225 then undress(m,fx) continue end
        if d<175 and ((center-forecast).Magnitude<225 or EggMesh.ready(fx.kind)) then swapIn(fx) end
        local on=d<95 and not F.reduced
        if fx.aura then fx.aura(now,on,now-fx.born) end
        if on~=fx.on then
            fx.on=on
            for _,b in fx.beams do b.Enabled=on end
            for _,e in fx.emitters do e.Enabled=on end
            for _,o in fx.orbs do o.part.Transparency=on and 0 or 1 o.trail.Enabled=on end
        end
        if on then
            local t=now+fx.seed
            local k=fx.k
            for _,r in fx.rings do
                r.pivot.CFrame=CF(center-V(0,1.75*k,0))*A(0,t*r.speed,0)
            end
            for _,o in fx.orbs do
                local a=t*o.speed+o.phase
                local local_=V(math.cos(a)*o.radius,math.sin(a*2)*.35*k,math.sin(a)*o.radius)
                o.part.CFrame=CF(center+(CFrame.Angles(o.tilt,0,o.tilt*.5)*local_))
            end
            local pulse=.5+.5*math.sin(t*2.2)
            if fx.rainbow then fx.accent=Color3.fromHSV((t*.18)%1,.75,1) end
            fx.core.CFrame=CF(center)
            if fx.body then fx.body.Color=white:Lerp(fx.accent,.07+.08*pulse) end
            if fx.mesh and fx.hitAt then
                local e=(now-fx.hitAt)/.22
                if e<1 then
                    -- Squash then a small overshoot, so every hit reads as a springy impact.
                    local squash=(fx.hitCrit and .2 or .09)*math.sin(e*math.pi)*(1-e*.4)
                    local rebound=e>.55 and (fx.hitCrit and .06 or .03)*math.sin((e-.55)/.45*math.pi) or 0
                    fx.mesh:ScaleTo(k*(1-squash+rebound))
                else
                    fx.mesh:ScaleTo(k)
                    fx.hitAt=nil
                end
            end
            for i,g in fx.glow do
                local hue=(t*.08+i*.1)%1
                g.Color=white:Lerp(Color3.fromHSV(hue,.35,1),.35*pulse)
            end
            if d<46 then table.insert(near,{m,d}) end
        end
    end
    table.sort(near,function(a,b) return a[2]<b[2] end)
    local keep={}
    for i=1,math.min(5,#near) do keep[near[i][1]]=true end
    for m,h in outlines do
        if not keep[m] or not m.Parent then h:Destroy() outlines[m]=nil end
    end
    for m in keep do
        if outlines[m] then outlines[m].Adornee=eggFx[m].mesh or eggFx[m].egg end
        if not outlines[m] then
            local h=Instance.new("Highlight")
            h.Name="EggOutline"
            h.FillTransparency=1
            h.OutlineColor=white
            h.OutlineTransparency=.05
            -- AlwaysOnTop so the glass bubble does not hide the outline; only the closest five get one.
            h.DepthMode=Enum.HighlightDepthMode.AlwaysOnTop
            h.Adornee=eggFx[m].mesh or eggFx[m].egg
            h.Parent=m
            outlines[m]=h
        end
    end
end
-- Highlights draw over billboards, so authored eggs rely on the caption and HP bar.
-- One rounded, outlined arrow for the floor trail and the floating destination.
local guideMask
function F.guideArrow(parent)
    if guideMask==nil then
        local size=Vector2.new(96,96)
        local ok,img=pcall(function() return game.AssetService:CreateEditableImage({Size=size}) end)
        guideMask=false
        if ok and img then
            local pixels=buffer.create(96*96*4)
            for y=0,95 do
                for x=0,95 do
                    local u=math.abs(x-47.5)
                    -- Signed distances to the triangular head and rectangular stem.
                    local d=math.min(math.max((u*.99+10-y)*.71,y-49),math.max(u-19,40-y,y-85))
                    local edge=math.clamp((d-1)*.52,0,1)
                    local alpha=math.clamp(7.5-d,0,1)
                    local r=math.round(150+105*edge)
                    local g=math.round(60+195*edge)
                    buffer.writeu32(pixels,4*(96*y+x),r+256*g+16711680+16777216*math.round(255*alpha))
                end
            end
            img:WritePixelsBuffer(Vector2.zero,size,pixels)
            guideMask=Content.fromObject(img)
        end
    end
    local icon=Instance.new("ImageLabel")
    icon.BackgroundTransparency=1
    icon.Size=UDim2.fromScale(1,1)
    if guideMask then
        icon.ImageContent=guideMask
    else
        local fallback=Instance.new("TextLabel")
        fallback.BackgroundTransparency=1
        fallback.Size=icon.Size
        fallback.Text="⬆"
        fallback.TextScaled=true
        fallback.TextColor3=hex("963CFF")
        fallback.TextStrokeColor3=hex("ffffff")
        fallback.TextStrokeTransparency=0
        fallback.Parent=icon
    end
    icon.Parent=parent
    return icon
end
function F.guideTarget(m)
    local deposit=deposits[m]
    return deposit and deposit.ore and deposit.ore.model or m
end
function F.outline(m)
    local deposit=deposits[m]
    if deposit and deposit.hp and deposit.bar.Visible and deposit.bar.Parent then
        local info=deposit.bar.Parent
        if not tracked.template then tracked.template=deposit.bar:Clone() end
        tracked.anchor=info.Parent.Position+info.StudsOffsetWorldSpace
        tracked.size,tracked.offset=info.Size,info.StudsOffset
        tracked.pos,tracked.id=m:GetPivot().Position+V(0,2,0),m:GetAttribute("Kind")
        tracked.hp,tracked.maximum,tracked.at=deposit.hp,deposit.maximum,os.clock()
    end
    return not (deposit and deposit.ore) and m or nil
end
local previews={}
-- Far away a deposit is a tinted silhouette of four parts. The authored mesh takes over nearby.
-- The detailed part preview only returns when meshes cannot be baked at all.
local silhouette
local function outline(m,key)
    if not silhouette then
        silhouette=Instance.new("Model")
        silhouette.Name="Egg"
        silhouette.WorldPivot=CFrame.identity
        for _,row in {{"Shell",V(4.1,5.3,4.1),V(0,3.85,0),"Sphere"},{"Base",V(6,1.1,6),V(0,.55,0),"Cylinder"},{"Glow",V(4.6,.3,4.6),V(0,1.2,0),"Cylinder"}} do
            local p=Instance.new("Part")
            p.Name=row[1]
            p.Anchored=true
            p.CanCollide=false
            p.CanQuery=false
            p.CanTouch=false
            p.CastShadow=row[1]=="Shell"
            p.Material=row[1]=="Glow" and Enum.Material.Neon or Enum.Material.SmoothPlastic
            local round=row[4]=="Cylinder"
            p.Size=round and V(row[2].Y,row[2].X,row[2].Z) or row[2]
            p.CFrame=CF(row[3])*(round and A(0,0,math.pi/2) or CF())
            if round then p.Shape=Enum.PartType.Cylinder else Instance.new("SpecialMesh",p).MeshType=Enum.MeshType.Sphere end
            p.Parent=silhouette
        end
    end
    local egg=silhouette:Clone()
    egg:ScaleTo(C.sizesFor(m:GetAttribute("Kind"))[m:GetAttribute("EggSize")][3])
    egg:PivotTo(m:GetPivot())
    egg.Parent=m
    return egg
end
local function paint(deposit,m,key)
    deposit.painted=key
    if not deposit.light then return end
    local hue,gleam=Ore.tint(key,m:GetAttribute("Kind"))
    deposit.egg.Shell.Color=hue
    deposit.egg.Base.Color=hue:Lerp(hex("4a4038"),.72)
    deposit.egg.Glow.Color=gleam
end
-- Meshes are unavailable on this device: show the detailed parts instead of the silhouette.
local function fallback(m,deposit)
    local kind=m:GetAttribute("Kind")
    if not previews[kind] then previews[kind]=EggArt.egg(kind) end
    deposit.egg:Destroy()
    deposit.light=nil
    deposit.egg=previews[kind]:Clone()
    deposit.egg:ScaleTo(m:GetAttribute("ShellScale"))
    deposit.egg:PivotTo(m:GetPivot()*m:GetAttribute("ShellPose"))
    deposit.egg.Parent=m
end
updateHooks.paint,updateHooks.fallback=paint,fallback
local function fossil(m)
    local kind=m:GetAttribute("Kind")
    if not kind or m.Parent~=W.Fossils or deposits[m] then return end
    local maximum=m:GetAttribute("MaxHP") or C.eggHP(kind,m:GetAttribute("EggSize"))
    local marker=m:FindFirstChild("Marker")
    if not marker then return end
    local pose=m:GetAttribute("ShellPose")
    local egg=m:FindFirstChild("Egg")
    local light=pose and Ore.has(kind)
    if light then
        egg=egg or outline(m)
    elseif pose then
        if not previews[kind] then previews[kind]=EggArt.egg(kind) end
        egg=previews[kind]:Clone()
        egg:ScaleTo(m:GetAttribute("ShellScale"))
        egg:PivotTo(m:GetPivot()*pose)
        egg.Parent=m
    end
    if not egg then return end
    local deposit={egg=egg,light=light,center=egg:GetPivot().Position+(light and V(0,3.4,0) or V()),concept=Ore.has(kind),look=Ore.key(m)}
    deposits[m]=deposit
    paint(deposit,m,deposit.look)
    deposit.special=m:GetAttributeChangedSignal("Special"):Connect(function()
        if deposits[m]~=deposit then return end
        deposit.look=Ore.key(m)
        if not deposit.ore then paint(deposit,m,deposit.look) end
    end)
    local function crack()
        if deposits[m]~=deposit or not marker.Parent or not marker:FindFirstChild("Info") then return end
        local hp=m:GetAttribute("HP")
        if not hp then return end
        maximum=m:GetAttribute("MaxHP") or maximum
        local ratio=N.ratio(hp,maximum)
        deposit.bar=marker.Info.Bar
        showDamage(deposit.bar,deposit.hp,hp,maximum)
        deposit.hp,deposit.maximum=hp,maximum
        if deposit.concept then
            deposit.ratio=math.clamp(ratio,0,1)
            if deposit.ore then deposit.ore.target=deposit.ratio end
            return
        end
        local stage=stageFor(hp,maximum)
        local shell=m:FindFirstChild("Shell")
        if shell and stage<4 and stage>(shell:GetAttribute("Fractures") or 0) then
            veins(m,shell,stage)
        end
    end
    deposit.connection=m:GetAttributeChangedSignal("HP"):Connect(crack)
    crack()
    local info=marker.Info
    K.caption(info.Title)
    K.caption(info.Detail,.115)
    K.caption(info.Bar.Value)
    -- Keep all four rows inside the billboard, including the optional luck and HP rows.
    info.Title.Position=UDim2.fromScale(0,.275)
    info.Title.Size=UDim2.fromScale(1,.245)
    info.Detail.Size=UDim2.fromScale(1,.26)
    info.Detail.Position=UDim2.fromScale(0,.525)
    info.Bar.Size=UDim2.fromScale(.51,.18)
    info.Bar.Position=UDim2.fromScale(.245,.79)
    info.ClipsDescendants=false
    local luck=m:GetAttribute("LuckBoost")
    if luck and luck>=25 then
        local number=C.luckMultiplier(luck)
        local _,value,word=luckRow(info,number,0,.285)
        FX.luckTag(value)
        FX.luckTag(word)
        info.MaxDistance=140
    end
    K.rarity(info.Detail,C.eggTier(kind,m:GetAttribute("EggSize")),true)
    local born=m:GetAttribute("Born")
    local cf=m:GetPivot()
    if not born or workspace:GetServerTimeNow()-born>1 or (cf.Position-workspace.CurrentCamera.CFrame.Position).Magnitude>95 then return end
    if F.reduced then return end
    if luck and luck>=25 then
        FX.spawn(cf.Position,luck,C.EggSizes[m:GetAttribute("EggSize")][3],F.sound)
    else
        burst(cf.Position+V(0,1.6,0),"ffea80",8)
    end
    local life=luck and .58 or .4
    local start=os.clock()
    repeat
        if deposits[m]~=deposit or m.Parent~=W.Fossils then return end
        local u=math.min(1,(os.clock()-start)/life)
        local bounce=luck and math.sin(math.pi*u)*.64 or 0
        m:PivotTo(cf*CF(0,-5*(1-u)^3+bounce,0))
        if u==1 then break end
        game:GetService("RunService").RenderStepped:Wait()
    until false
end
-- Atomic deposits arrive in clusters. Materialize the closest first and
-- spread the preview clones across frames, including on the way back.
local waiting={}
local function enqueue(m)
    if m.Parent~=W.Fossils or deposits[m] or waiting[m] then return end
    -- Give streamed ore a visible shell immediately, before the caption/mesh queue.
    local id=m:GetAttribute("Kind")
    if id and m:GetAttribute("ShellPose") and Ore.has(id) and not m:FindFirstChild("Egg") then
        local egg=outline(m)
        paint({egg=egg,light=true},m,Ore.key(m))
        waiting[m]=egg
    else
        waiting[m]=true
    end
end
W.Fossils.ChildAdded:Connect(enqueue)
W.Fossils.ChildRemoved:Connect(function(m)
    local shell=waiting[m]
    waiting[m]=nil
    if shell and shell~=true then shell:Destroy() end
end)
for _,m in W.Fossils:GetChildren() do enqueue(m) end
local function nextFossil(camera)
    local closest,best=nil,math.huge
    for m in waiting do
        local d=(m:GetPivot().Position-camera).Magnitude
        if d<best then best,closest=d,m end
    end
    if closest then
        waiting[closest]=nil
        task.spawn(fossil,closest)
        return true
    end
end
local practice=require(R.SakuraPractice)(W,F.sound,FX)
local riftStep=require(R.RiftIncubator).start(W)
local EventClock=require(R.Content.EventClock)
EventFX.init(W,{sound=F.sound,shake=shake})
F.meteors=EventFX.meteors
local mood,nextMood
local function eventMood(now,dt,at)
    if not nextMood or now>=nextMood then
        nextMood=now+.25
        local event=EventClock.active()
        local key=event and event.id..event.starts
        if key~=mood then
            mood=key
            EventFX.setEvent(event and event.id,event and event.starts,event and event.ends)
        end
    end
    EventFX.step(now,dt,at,at.Z<0 and C.zoneAt(at.Z) or 0,F.reduced)
end
function F.step(dt)
    local now=os.clock()
    MutationFX.reduced=F.reduced
    practice(dt,workspace.CurrentCamera,F.reduced)
    riftStep(now,workspace.CurrentCamera,F.reduced)
    drill(now,dt)
    local camera=workspace.CurrentCamera
    local root=p.Character and p.Character:FindFirstChild("HumanoidRootPart")
    local travel=root and root.AssemblyLinearVelocity or V()
    -- At sprint speed multiple atomic deposits can enter on the same frame.
    for _=1,math.clamp(math.ceil(math.abs(travel.Z)*dt/12),2,6) do
        if not nextFossil(camera.CFrame.Position) then break end
    end
    updateEggs(now,travel)
    eventMood(now,dt,camera.CFrame.Position)
    for bar,state in draining do
        if not bar.Parent then draining[bar]=nil continue end
        local u=math.clamp((now-state.at)/.135,0,1)
        local value=u==1 and state.hp or N.sub(state.from,N.scale(state.loss,math.floor(1000*u*(2-u)),1000))
        if value~=state.shown then
            state.shown=value
            bar.Value.Text=N.fmt(value)..state.suffix
        end
        if u==1 then draining[bar]=nil end
    end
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
        if (workspace.CurrentCamera.CFrame.Position-pose.base.Position).Magnitude>100 then
            if pose.hatch and now-pose.start>C.HatchLock then pose.hatch,pose.light,pose.rays=false,nil,nil end
            continue
        end
        local t=now+pose.offset
        if F.reduced~=pose.low then
            pose.low=F.reduced
            for _,fx in m:GetDescendants() do
                if fx:IsA("ParticleEmitter") or fx:IsA("PointLight") then fx.Enabled=not F.reduced end
            end
        end
        local age=now-pose.start
        local id=m:GetAttribute("Animal")
        if C.Rift.pets[id] and m:GetAttribute("RigReady") then
            local at,speed=Style.sample(m,workspace:GetServerTimeNow())
            at=at or pose.base.Position
            local dir=(m:GetAttribute("Look") or at)-at
            local yaw=pose.angle or math.pi
            if Vector2.new(dir.X,dir.Z).Magnitude>.05 then
                local delta=math.atan2(dir.X,dir.Z)-yaw
                yaw+=math.atan2(math.sin(delta),math.cos(delta))*(1-math.exp(-7*dt))
            end
            pose.angle=yaw
            local center=m:GetAttribute("RiftCenter")
            if center then
                local pad=m:GetAttribute("RiftPad")
                at=V(math.clamp(at.X,center.X-33+pad,center.X+33-pad),at.Y,math.clamp(at.Z,center.Z-28+pad,center.Z+28-pad))
            end
            m:PivotTo(CF(at)*A(0,yaw,0))
            Rig.pose(m,speed>.1 and "Walk" or "Idle",age,F.reduced)
            continue
        end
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
        if age<.5 and not F.reduced then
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
        if pose.hatch then
            local elapsed=age-C.HatchLock
            local blend=smooth(elapsed/.28)
            hop=hop*blend+FX.lift(age,pose.height)+.21*math.sin(math.pi*blend)
            roll*=.4+.6*blend
            turn=turn*(.35+.65*blend)-.5*(1-smooth(age/.47))
            if pose.light and pose.light.Parent then
                pose.light.Enabled=not F.reduced
                if not F.reduced then pose.rays(age,1-smooth((age/C.HatchLock-.72)/.28)) end
            end
            if elapsed>=0 and pose.dust then
                if not F.reduced and elapsed<.22 then
                    FX.land(V(center.X,C.floorY(center.Z),center.Z),pose.dust)
                    F.sound("impact",.09,1.25)
                end
                pose.dust=nil
                pose.rays,pose.light=nil,nil
            end
            if blend>=1 then pose.hatch=false end
        end
        if petting then
            local lean=math.sin(math.pi*petAge/.7)
            nod+=.15*lean
            roll-=.13*lean
            hop-=.12*lean
        end
        m:PivotTo(center*CF(0,.1+math.sin(3*t)*.1+hop,0)*A(nod,turn,roll))
        -- "sway" only moves the side sections slowly, such as Medusa's snakes. The body stays on the ground.
        Models.posePet(m,profile=="sway" and math.sin(t*2.2)*.13 or flying and math.sin(flap)*(petting and .10 or happy and .45 or .30) or 0,step)
    end
    -- At high speed start the next bake ahead of the camera, keeping the
    -- release margin behind it. Never move gameplay bounds for prefetch.
    local lead=math.clamp(travel.Z*1.7,-850,850)
    -- The first three posts are closer together than a single cold loading window.
    if root and root.Position.Z>0 then lead=math.min(lead,-350) end
    local origin=camera.CFrame.Position
    for _,m in W.Guardians:GetChildren() do
        local cf=m:GetAttribute("BasePose")
        if not cf then continue end
        -- A distant BasePose can belong to a model still drawn next to us.
        -- Finish active returns at any distance, then retire the visual cache.
        local state=m:GetAttribute("State")
        local distance=(camera.CFrame.Position-cf.Position).Magnitude
        local distant=distance>180
        local danger=state=="Chase" or state=="Alert" or state=="Attack"
        local highlight=m:FindFirstChild("Danger")
        if highlight and highlight.Enabled~=danger then
            highlight.Enabled=danger
            local glow=m:FindFirstChild("ChaseGlow",true)
            if glow then glow.Enabled=danger end
        end
        -- Persistent server bounds are at the post. Never cull the moving pursuit rig.
        local along=math.clamp(cf.Z-origin.Z,math.min(0,lead),math.max(0,lead))
        local range=danger and 0 or (origin+V(0,0,along)-cf.Position).Magnitude
        if range>400 and m:GetAttribute("Rendering") then
            retireGuardian(m)
            m:PivotTo(cf)
        end
        if range<325 and m:GetAttribute("Sculpture") and not m:GetAttribute("Rendering") then
            m:PivotTo(cf)
            m:SetAttribute("Rendering",true)
            task.defer(function()
                if not m.Parent or not m:GetAttribute("Rendering") then return end
                local ok,err=pcall(Models.attach,m,true)
                if not m:GetAttribute("Rendering") then Models.detach(m) return end
                if not ok then
                    m:SetAttribute("RigBuilt",nil)
                    warn("Guardian attach failed",m.Name,err)
                end
                if not m:FindFirstChild("Sculpt") and not m:GetAttribute("RigReady") then
                    task.delay(.65,function() m:SetAttribute("Rendering",nil) end)
                end
            end)
        end
        if distant and not pursuit[m] and not m:GetAttribute("Rendering") then continue end
        -- Throttle distant patrol poses only. Active chases remain per-frame.
        local poseDt=dt
        if distance>270 and state=="Patrol" then
            poseDt+=(distantTicks[m] or 0)
            if poseDt<.05 then distantTicks[m]=poseDt continue end
        end
        distantTicks[m]=nil
        local alert=math.max(0,(guards[tonumber(m.Name)] or 0)-now)
        local moving=state=="Patrol" or state=="Chase" or state=="Return" or state=="Recovery"
        local tag=m:FindFirstChild("Marker") and m.Marker:FindFirstChild("Info")
        if tag then
            dressDifficulty(m,tag)
            local beat=tag.Detail:FindFirstChild("Beat")
            if beat then
                beat.Scale=danger and 1+.08*math.abs(math.sin(now*9)) or 1
                tag.Shadow.Beat.Scale=beat.Scale
            end
        end
        if distant and state=="Idle" then
            pursuit[m]=nil
            if m:GetPivot()~=cf then m:PivotTo(cf) end
            continue
        end
        local t,stride
        cf,t,stride=sampleGuardian(m,cf,moving,now,dt)
        if m:GetAttribute("Sculpture")=="Twinforge" then
            if m:FindFirstChild("Sculpt") then
                m:PivotTo(cf)
                Twinforge.update(m,cf,state,poseDt,now,stride,not F.reduced and distance<125 and firePrint or nil)
            end
            continue
        end
        if m:GetAttribute("RigReady") then
            -- Authored Blender rig: the exported clips carry every pose, so the model is only placed here.
            local look=TRACKS[m:GetAttribute("Sculpture")]
            local tusk=look and Rig.state(m)
            if tusk and look==TRACKS.Pyrotusk then cf=volcanicPose(cf,tusk) end
            -- Guardians are silent by design, so the returned step, roar and impact events carry no audio.
            local ok,err=pcall(Rig.update,m,poseDt,state,cf,F.reduced)
            if not ok then
                if not m:GetAttribute("RigError") then warn("Guardian rig update failed",err) end
                m:SetAttribute("RigError",tostring(err))
            end
            m:PivotTo(cf)
            if tusk and ok then lavaSteps(tusk,look,state,now,distance) end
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
