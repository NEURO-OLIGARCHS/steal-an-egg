local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local Players=game:GetService("Players")
local p=Players.LocalPlayer
local C=require(R.Balance)
local S=require(R.Specimens)
local Models=require(R.Content.Models)
local cutter=require(R.Cutter)
local W=workspace:WaitForChild("Expedition")
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local F={}
local N=require(R.Amount)
local rand=Random.new()
local function tween(obj,t,props)
    local anim=TS:Create(obj,TweenInfo.new(t,Enum.EasingStyle.Quad,Enum.EasingDirection.Out),props)
    anim:Play()
    return anim
end
function F.sound(key,volume,pitch)
    local sound=Instance.new("Sound")
    sound.SoundId="rbxassetid://"..C.Sounds[key]
    sound.Volume=volume or .28
    local eq=Instance.new("EqualizerSoundEffect",sound)
    eq.HighGain=-6
    sound.PlaybackSpeed=pitch or 1
    sound.Parent=game.SoundService
    sound:Play()
    Debris:AddItem(sound,9)
    return sound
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
local function chips(pos,count)
    for i=1,count do
        local size=rand:NextNumber(.14,.43)
        local rock=i%2==0
        local c=part(pos,rock and "786070" or "ffe76b",V(size,size,rock and size or .82))
        if rock then c.Material=Enum.Material.Slate end
        local dest=pos+V(rand:NextNumber(-3,3),rand:NextNumber(.8,3),rand:NextNumber(-3,3))
        c.CFrame=CF(pos,dest)
        tween(c,.2,{CFrame=CF(dest)*c.CFrame.Rotation})
        task.delay(.2,function() tween(c,.24,{Position=dest-V(0,3,0),Transparency=1}) end)
        Debris:AddItem(c,.46)
    end
    local dust=part(pos,"ffffff")
    dust.Transparency=1
    local e=Instance.new("ParticleEmitter",dust)
    e.Texture="rbxasset://textures/particles/smoke_main.dds"
    e.Lifetime=NumberRange.new(.3,.55)
    e.Rate=0
    e.Speed=NumberRange.new(2,7)
    e.Size=NumberSequence.new(.35,2.4)
    e.Transparency=NumberSequence.new(.45,1)
    e.Color=ColorSequence.new(hex("ffe3bc"))
    e.SpreadAngle=Vector2.new(90,90)
    e:Emit(4)
    Debris:AddItem(dust,1)
end
local actors={}
local guards={}
local poses={}
local motor=Instance.new("Sound",game.SoundService)
motor.SoundId="rbxassetid://"..C.Sounds.motor
motor.Looped=true
motor.Volume=.26
local kick=0
local boosts={}
function F.hasten(id,finish)
    boosts[id]={workspace:GetServerTimeNow(),finish}
    task.delay(2,function() boosts[id]=nil end)
end
function F.hit(player,pos,id,hp,damage,crit,luck,duration,power,revealTint,echo,deadline)
    if (workspace.CurrentCamera.CFrame.Position-pos).Magnitude>100 then return end
    local tint=C.Rocks[id][6]
    local actor=actors[player]
    if actor then actor.untilTime=os.clock()+.42 actor.target=pos end
    if player==p then
        kick=F.reduced and 0 or hp=="0" and .105 or .035
        local dot=part(pos+V(2.2,1,1.9),"ffffff")
        dot.Transparency=1
        local gui=Instance.new("BillboardGui",dot)
        gui.Size=UDim2.fromOffset(115,38)
        gui.AlwaysOnTop=false
        local number=Instance.new("TextLabel",gui)
        number.Size=UDim2.fromScale(1,1)
        number.BackgroundTransparency=1
        number.Font=Enum.Font.FredokaOne
        number.TextColor3=hex(crit and "ff7249" or "ffea66")
        number.TextScaled=true
        if echo then number.TextColor3=hex("62ffff") end
        number.Text=(echo and "ECHO -" or "-")..N.fmt(damage)..(crit and "!" or "")
        local border=Instance.new("UIStroke",number)
        border.Thickness=2
        tween(border,.5,{Transparency=1})
        tween(dot,.62,{Position=pos+V(rand:NextNumber(2.5,4.7),3.7,1)})
        tween(number,.58,{TextTransparency=1})
        Debris:AddItem(dot,.56)
    end
    if echo then
        burst(pos,"62ffff",8)
        F.sound("sparkle",.09,.77)
    end
    chips(pos,F.reduced and 2 or hp=="0" and 21 or 5)
    if hp~="0" then
        if crit then F.sound("crack",.065,1.08) end
        return
    end
    F.sound("breakRock",.2)
    F.sound("whoosh",.14)
    burst(pos,tint,16)
    local egg=S.egg(id)
    egg:PivotTo(CF(pos))
    egg.Parent=workspace
    local glow=Instance.new("Highlight",egg)
    glow.DepthMode=Enum.HighlightDepthMode.Occluded
    glow.FillColor=hex(tint)
    glow.FillTransparency=.84
    local dot=part(pos,tint)
    dot.Transparency=1
    local gui=Instance.new("BillboardGui",dot)
    gui.AlwaysOnTop=false
    local clover=Instance.new("ImageLabel",gui)
    clover.Image=R.Library.Icons:GetAttribute("NormalLuck")
    clover.BackgroundTransparency=1
    clover.Size=UDim2.fromScale(.25,1)
    clover.ScaleType=Enum.ScaleType.Fit
    local text=Instance.new("TextLabel",gui)
    text.Size=UDim2.fromScale(.75,1)
    text.Position=UDim2.fromScale(.25,0)
    text.BackgroundTransparency=1
    text.Font=Enum.Font.FredokaOne
    text.TextScaled=true
    text.Text=string.format("×%.2f Luck\n%.1f%% mutation",luck,luck*C.BaseOdds)
    Instance.new("UIStroke",text).Thickness=2.3
    F.sound("hatch",.11,.7)
    local cracks={}
    local start=deadline-duration
    local size=egg:GetExtentsSize()
    local ratio=3.5/size.Y*egg:GetScale()
    local light
    if power>0 and not F.reduced then
        light=Instance.new("PointLight",dot)
        light.Range=9+power
        light.Color=hex(revealTint)
        light.Brightness=0
    end
    local charged=false
    while true do
        local now=workspace:GetServerTimeNow()
        local boost=boosts[deadline]
        if now>=(boost and boost[2] or deadline) then break end
        local t=(now-start)/duration
        if boost then
            local initial=(boost[1]-start)/duration
            t=initial+(1-initial)*(now-boost[1])/(boost[2]-boost[1])
        end
        t=math.clamp(t,0,1)
        if light then
            light.Brightness=t*t*power*.95
            glow.FillColor=hex(tint):Lerp(hex(revealTint),t)
            glow.FillTransparency=.85-.1*power*t
        end
        if t>.7 and power>=2 and not charged then
            charged=true
            F.sound("sparkle",.12,.84+.06*power)
            burst(pos,revealTint,5*power)
        end
        local pulse=math.sin(t*math.pi)
        local cf=CF(pos+V(0,pulse*1.6+math.abs(math.sin(t*9))*.37,0))*A(0,t*6.28,math.sin(t*39)*t*(F.reduced and .08 or .32))
        local factor=1+t*.29+math.sin(t*18)*.075
        egg:ScaleTo(ratio*factor)
        egg:PivotTo(cf)
        glow.OutlineColor=F.reduced and hex(tint) or Color3.fromHSV((.23+t*.7)%1,.67,1)
        dot.Position=cf.Position+V(0,4.35,0)
        local k=math.clamp(workspace.CurrentCamera.ViewportSize.Y/650,.64,1)
        gui.Size=UDim2.fromOffset((195+pulse*35)*k,(50+pulse*12)*k)
        clover.Rotation=math.sin(t*10)*12
        text.TextColor3=hex("7bff51"):Lerp(hex("ffff75"),pulse)
        if t>.5 and #cracks<math.floor((t-.5)*17) then
            if #cracks==0 then F.sound("crack",.13,.85) end
            table.insert(cracks,part(pos,"fff5be",V(.1,.38,.115)))
        end
        for i,line in cracks do
            local y=(i-4.5)*.291
            local z=size.Z/size.Y*1.76*math.sqrt(1-(y/1.76)^2)
            line.CFrame=CF(cf.Position)*CF(((i%2)-.5)*.17*factor,y*factor,z*factor)*A(0,0,(-1)^i*.55)
        end
        game:GetService("RunService").RenderStepped:Wait()
    end
    for _,v in cracks do v:Destroy() end
    dot:Destroy()
    egg:Destroy()
    burst(pos,power>0 and revealTint or tint,18+power*7)
    F.sound("hatch",.21,1.1)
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
    local saved=cam.FieldOfView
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
        tween(cam,.22,{FieldOfView=saved-6})
        task.delay(.24,function() tween(cam,.53,{FieldOfView=saved}) end)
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
    if player==p then motor:Stop() end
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
        for _,part in model:GetChildren() do
            if part:IsA("BasePart") and part.Name~="Bounds" then Models.finish(part,player:GetAttribute("Variant")) end
        end
    end
    model.Parent=workspace
    local a={model=model,sizeId=sizeId,height=height,tier=tier,id=id,root=root,start=os.clock(),spin=0,rpm=0,untilTime=0}
    local upper=root.Parent:FindFirstChild("RightUpperArm")
    local hand=root.Parent:FindFirstChild("RightHand")
    if hand and upper then
        local target=Instance.new("Attachment",root)
        target.Position=id and V(.88,2.4,-.66) or V(1.13,-.48,-1.14)
        local ik=Instance.new("IKControl")
        ik.Type=Enum.IKControlType.Position
        ik.ChainRoot=upper
        ik.EndEffector=hand
        ik.Target=target
        ik.SmoothTime=.08
        ik.Weight=.92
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
    local training=player:GetAttribute("Training")==true and not a.id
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
    local drilling=a.untilTime>now
    a.rpm+=((drilling and 1 or 0)-a.rpm)*math.min(1,dt*9)
    a.spin+=dt*a.rpm*(22+a.tier*9)
    local inspect=not running and not drilling and math.clamp(1-math.abs(t%10-8)*1.6,0,1) or 0
    local pos=root.CFrame*CF(1.18,.54+bob+math.sin(now*81)*a.rpm*.038,-1.68+math.cos(now*67)*a.rpm*.07)
    if a.target and a.rpm>.03 then pos=pos:Lerp(CF(pos.Position,a.target),a.rpm) end
    pos*=A(.08+inspect*.5-math.max(0,1-t*3)*1.4,inspect*.32,-.1+inspect*1.6)
    a.model:PivotTo(pos)
    a.model.Rotor:PivotTo(pos*A(0,0,a.spin))
    if player==p then
        if drilling and not motor.IsPlaying then motor:Play() end
        motor.Volume=a.rpm*.19
        motor.PlaybackSpeed=.6+a.rpm*(.45+a.tier*.09)
        if a.rpm<.02 and motor.IsPlaying then motor:Stop() end
        if drilling then
            local tip=(pos*CF(0,0,-2.62)).Position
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
    if m.Parent==W.Hatchlings and not m:GetAttribute("Reserved") and (initial.Position-workspace.CurrentCamera.CFrame.Position).Magnitude<82 then
        local spec=C.Animals[m:GetAttribute("Animal")]
        local mut=m:GetAttribute("Mutation")
        local grade=math.max(spec[4],mut>1 and mut+1 or 1)
        local tint=mut>1 and C.Mutations[mut][3] or C.Colors[grade]
        burst(initial.Position,tint,6*grade)
        if grade>=3 then F.sound("rare",.14,1+grade*.035) end
        if grade>=5 then
            task.delay(.32,function() burst(initial.Position+V(0,1,0),"ffda62",29) F.sound("sparkle",.15) end)
        end
    end
    m.Destroying:Once(function() poses[m]=nil end)
end
function F.pet(player,m)
    local pose=poses[m]
    if not pose then return end
    pose.happy=os.clock()+1.4
    burst(m:GetPivot().Position,"ff88c8",14)
    if player==p then
        F.sound("pop",.15,1.3)
        local animator=p.Character and p.Character:FindFirstChildWhichIsA("Animator",true)
        if animator then
            local anim=Instance.new("Animation")
            anim.AnimationId="rbxassetid://78875992570919"
            local track=animator:LoadAnimation(anim)
            track.Priority=Enum.AnimationPriority.Action
            track:Play(.12)
            Debris:AddItem(anim,3)
            Debris:AddItem(track,4)
        end
    end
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
local function fossil(m)
    if not m:GetAttribute("Kind") then return end
    local maximum=C.Rocks[m:GetAttribute("Kind")][3]
    local marker=m:WaitForChild("Marker",4)
    if not marker then return end
    local function crack()
        local hp=m:GetAttribute("HP")
        local ratio=N.ratio(hp,maximum)
        marker.Info.Bar.Value.Text=N.fmt(hp).." / "..N.fmt(maximum).." HP"
        tween(marker.Info.Bar.Fill,.13,{Size=UDim2.fromScale(ratio,1),BackgroundColor3=hex(ratio>.4 and "7aff49" or "ff5238")})
        if ratio>=1 or not m:FindFirstChild("Shell") then return end
        local shell=m.Shell
        for _,v in shell:GetChildren() do
            if v.Name=="Shard" then
                local origin=v:GetAttribute("StartPosition") or v.Position
                if not v:GetAttribute("StartPosition") then v:SetAttribute("StartPosition",origin) end
                local delta=(origin-m:GetPivot().Position)*(.37*(1-ratio))
                tween(v,.11,{Position=origin+delta,Transparency=1-ratio})
            end
        end
        local stage=math.floor((1-ratio)*5)
        if stage>(m:GetAttribute("CrackStage") or 0) then
            m:SetAttribute("CrackStage",stage)
            for _,ore in shell:GetChildren() do
                if ore:IsA("MeshPart") then
                    local shrink=Vector3.new(.94,.82,.94)
                    tween(ore,.17,{Size=ore.Size*shrink,Color=ore.Color:Lerp(hex("45203d"),.23),Position=ore.Position-V(0,.12,0)})
                end
            end
            if (m:GetPivot().Position-workspace.CurrentCamera.CFrame.Position).Magnitude<37 then
                F.sound("crack",.08,1.12+stage*.045)
            end
            local cf=m:GetPivot()*A(0,stage*2,0)
            for i=1,5 do
                local line=part(cf.Position,"ffdc7f",V(.08,.52,.1))
                line.CFrame=cf*CF((i%2)*.18,.18+i*.39,shell:GetExtentsSize().Z*.38)*A(.16,0,(-1)^i*.5)
                line.Parent=shell
            end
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
    for _,player in Players:GetPlayers() do updateActor(player,now,dt) end
    if kick>.001 then
        workspace.CurrentCamera.CFrame*=CF(kick*math.sin(now*124),kick*math.cos(now*104),0)
        kick*=math.exp(-dt*20)
    end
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
        local happy=age<1.38 or (pose.happy or 0)>now
        local pace=happy and 10 or 3
        local hop=happy and math.abs(math.sin(age*8))*.72 or 0
        local roll=.048*math.cos(t*2)
        local turn=math.sin(t*1.52)*.26
        local nod=.052*math.sin(t*pace)
        if profile=="float" or profile=="flutter" or profile=="flap" then
            hop+=.84+.35*math.sin(t*2.7)
            roll=.14*math.sin(t*(profile=="flap" and 7 or 2))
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
        if age<.5 then m:ScaleTo(pose.scale*(.2+.8*math.min(1,age*3)+.15*math.sin(age*math.pi*2)))
        elseif not pose.finished then m:ScaleTo(pose.scale) pose.finished=true end
        m:PivotTo(pose.base*CF(0,.1+math.sin(3*t)*.1+hop,0)*A(nod,turn,roll))
        local gui=m:FindFirstChild("Marker") and m.Marker:FindFirstChild("Info")
        local expires=m:GetAttribute("Expires")
        if not F.reduced and m:GetAttribute("Mutation")==5 and m:FindFirstChildOfClass("Highlight") then
            local glow=m:FindFirstChildOfClass("Highlight")
            glow.FillColor=Color3.fromHSV(now*.32%1,.78,1)
            glow.OutlineColor=glow.FillColor
        end
        if gui and expires and gui:FindFirstChild("Time") then
            gui.Time.Text=math.max(0,math.ceil(expires-workspace:GetServerTimeNow())).."s"
        end
    end
    for _,m in W.Guardians:GetChildren() do
        local cf=m:GetAttribute("BasePose")
        if not cf or (workspace.CurrentCamera.CFrame.Position-cf.Position).Magnitude>180 then continue end
        if m:GetAttribute("Sculpture") and not m:GetAttribute("Rendering") then
            m:SetAttribute("Rendering",true)
            task.spawn(Models.attach,m)
        end
        local alert=math.max(0,(guards[tonumber(m.Name)] or 0)-now)
        local state=m:GetAttribute("State")
        local moving=state=="Chase" or state=="Return" or state=="Recovery"
        local tag=m:FindFirstChild("Marker") and m.Marker:FindFirstChild("Info")
        if tag then
            local danger=state=="Chase" or state=="Alert" or state=="Attack"
            if m:FindFirstChild("Danger") then m.Danger.Enabled=danger end
            tag.Detail.Text=danger and string.upper(state).."!" or state=="Recovery" and "RESTING" or C.Zones[tonumber(m.Name)].name
            tag.Detail.TextColor3=hex(danger and "ff4c46" or "ffffff")
        end
        local t=now*(moving and 11 or 2.4)
        local profile=C.Zones[tonumber(m.Name)].motion
        local bounce=math.abs(math.sin(t))*(moving and 1.4 or .26)
        local sway=math.cos(t)*(moving and .09 or .025)
        if profile=="float" then
            bounce=1.3+math.sin(now*2)*.82
        elseif profile=="hop" then
            bounce=math.max(0,math.sin(t))^2*(moving and 2.4 or 1)
        elseif profile=="wobble" then
            sway*=2.6
        elseif profile=="clock" then
            sway=.095*math.tanh(math.sin(t)*5)
        elseif profile=="stomp" then
            bounce*=.72
        end
        local slam=state=="Attack" and math.sin(math.min(1,alert/.4)*math.pi) or 0
        m:PivotTo(cf*CF(0,bounce+math.sin(alert*4)*2-slam,slam*2.7)*A(slam*.7-alert*.55,math.sin(t)*.04,sway))
    end
end
return F