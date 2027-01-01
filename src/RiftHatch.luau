-- Local, clock-driven presentation. The server already committed the reward.
local Rep=game.ReplicatedStorage
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local CAS=game:GetService("ContextActionService")
local player=game.Players.LocalPlayer
local C=require(Rep.Balance)
local N=require(Rep.Amount)
local Rig=require(Rep.Content.Rig)
local stand=require(Rep.RiftIncubator)
local FX=require(Rep.HatchFX)
local Motion=require(Rep.Motion)
local H=require(Rep.HudStyle)
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local sin,cos,pi,clamp=math.sin,math.cos,math.pi,math.clamp
local origin=CF(0,480,0)
local Hatch={}
local variation=0
local function unit(x) return clamp(x,0,1) end
local function ease(x)
    x=unit(x)
    return x*x*(3-2*x)
end
local function part(parent,name,size,cf,color,shape)
    local p=Instance.new("Part")
    p.Name=name
    p.Anchored=true
    p.CanCollide,p.CanTouch,p.CanQuery,p.CastShadow=false,false,false,false
    p.Size,p.CFrame,p.Color=size,cf,hex(color)
    p.Material=Enum.Material.Neon
    p.Shape=shape or Enum.PartType.Block
    p.Parent=parent
    return p
end
local function light(parent,color,range,power)
    local l=Instance.new("PointLight")
    l.Color,l.Range,l.Brightness=hex(color),range,power
    l.Parent=parent
    return l
end
local function beam(host,color)
    local a,b=Instance.new("Attachment",host),Instance.new("Attachment",host)
    local line=Instance.new("Beam")
    line.Attachment0,line.Attachment1=a,b
    line.Color=ColorSequence.new(hex("fff7ff"),hex(color))
    line.LightEmission,line.LightInfluence=1,0
    line.FaceCamera=true
    line.Segments=1
    line.Parent=host
    return line,a,b
end

-- Sweep branching fractures along the tapered crystal surface.
local function fractures(egg,small)
    local seams={}
    local function point(theta,y)
        local r=3.24*math.sqrt(1-y*y)*(1-.206*y)
        return V(r*sin(theta),3.824*y,r*cos(theta))
    end
    for i=1,small and 3 or 6 do
        local angle=(i-2)*pi/3
        local from=point(angle,-.84)
        for j=1,7 do
            local y=-.84+j*.247
            local t=angle+.13*sin(i*4+j*9)+.09*j
            local to=point(t,y)
            local function segment(p,q,delay)
                local l,a,b=beam(egg,j%3==0 and "82ffff" or "ffbcff")
                a.Position=p
                table.insert(seams,{l,b,p,q,delay})
            end
            segment(from,to,j*.078+(i%3)*.06)
            if j==3 or j==5 then segment(to,point(t-.39,y+.134),j*.078+.16) end
            from=to
        end
    end
    return function(k)
        for _,s in seams do
            local u=unit((k-s[5])*6)
            s[1].Enabled=u>0 and k<=1
            if u>0 and k<=1 then
                s[2].Position=s[3]:Lerp(s[4],u)
                s[1].Width0=(.036+.118*k)*u
                s[1].Width1=s[1].Width0*.56
            end
        end
    end
end

-- Curved streams wind up from the base, then unfurl outwards.
local function ribbons(host,count)
    local lines={}
    for i=1,count do
        local l,a,b=beam(host,i%2==0 and "56eaff" or "be48ff")
        l.Segments=14
        l.Width1=0
        lines[i]={l,a,b}
    end
    return function(t,k,burst,turn)
        for i,s in lines do
            local l,a,b=unpack(s)
            local phi=i*pi*2/count+t*1.6+turn*.47
            local r=5.8-k*2.7+burst*11
            local x,z=cos(phi),sin(phi)
            a.Position=V(x*r,-6+burst*6,z*r)
            a.Axis=V(-z,.56,x).Unit
            b.Position=V(-x*r*.72,1.3+2*sin(phi*.7)+burst*6,-z*r*.72)
            b.Axis=V(z,.62,-x).Unit
            l.CurveSize0,l.CurveSize1=r*1.8,r*1.42
            l.Width0=(.048+k*.25)*(1-burst)
            l.Enabled=burst<1
        end
    end
end

-- Loot emblems use the same snap, rim light and slow follow-through as a pet.
local function emblem(model,row)
    local boost=row.kind=="boost"
    local tint=boost and "69ffcb" or C.Mutations[row.id][3]
    local function band(y,r,w,col)
        local p=part(model,"Band",V(w,r,r),CF(0,y,0)*A(0,0,pi/2),col,Enum.PartType.Cylinder)
        p.Material=Enum.Material.Metal
        return p
    end
    if boost then
        for _,s in {-1,1} do
            band(s*2.24,3.98,.43,"ffb932")
            band(s*1.99,3.46,.17,"fff49c")
            for i=1,7 do
                local r=.19+.158*i
                local crystal=part(model,"Glass",V(r,.33,r)*1.62,CF(0,s*(.12+i*.24),0)*A(0,pi/4,0),
                    i%2==0 and "2bbcbb" or "76fceb")
                crystal.Material=Enum.Material.Glass
                crystal.Transparency=.36
            end
            band(s*1.7,2.1,.24,"19dcb9")
            band(s*1.48,1.64,.18,"7afff9")
        end
        for i=0,3 do
            part(model,"Post",V(.22,4.42,.22),A(0,pi*i/2+.78,0)*CF(0,0,1.68),"ffc341").Material=Enum.Material.Metal
        end
        band(0,.85,.25,"fff389")
        part(model,"Sand",V(.16,2.82,.16),CF(),"ffe064")
    else
        local jewel=part(model,"Essence",V(3.12,3.12,3.12),CF(0,-.26,0)*A(.58,.14,pi/4),tint)
        jewel.Material=Enum.Material.Glass
        jewel.Transparency=.24
        part(model,"Heart",V(2.16,2.16,2.16),jewel.CFrame,tint)
        band(1.56,1.78,.74,"492569")
        band(1.88,2.24,.3,"ffbf38")
        band(2.24,1.36,.5,"c3763b")
        band(-2.16,1.92,.34,"ffc65e")
        for i=0,3 do
            local cf=A(0,i*pi/2,0)*CF(0,-.16,2.04)*A(0,0,pi/4)
            part(model,"Socket",V(1.13,1.13,.22),cf,"ffbb40").Material=Enum.Material.Metal
            part(model,"Rune",V(.75,.75,.3),cf,"fff3fb")
        end
    end
    light(model.PrimaryPart,tint,10,1.65)
end

local function prepareReward(s)
    local row=s.row
    local m=Instance.new("Model")
    s.reward=m
    m.Name="Reward"
    local h=({[148]=7,[149]=6.5,[150]=8.2,[151]=6,[152]=9.2})[row.id] or 6
    m.PrimaryPart=part(m,"Bounds",V(1,h,1),CF(),"ffffff")
    m.PrimaryPart.Transparency=1
    local function ready()
        if s.done then m:Destroy() return end
        s.pieces={}
        for _,p in m:GetChildren() do
            if p:IsA("BasePart") and p~=m.PrimaryPart then
                table.insert(s.pieces,{p,p.Color,p.Material,p.Transparency})
            end
        end
        s.ready=true
    end
    if row.kind~="pet" then emblem(m,row) ready() return end
    m:SetAttribute("Sculpture",C.Animals[row.id][1])
    task.spawn(function()
        for attempt=1,3 do
            if s.done then m:Destroy() return end
            local ok=pcall(Rig.attach,m,false)
            if ok and Rig.state(m) then ready() return end
            task.wait(.18)
        end
        -- If the device cannot allocate the mesh, retain the real reward caption.
        m:Destroy()
        s.reward=nil
    end)
end

local function stage(s,host)
    local set=host:Clone()
    set.Name="Theater"
    set.Parent=s.scene
    set:PivotTo(origin*stand.frame:ToObjectSpace(host:GetPivot()))
    local layer=set:FindFirstChild("RiftMotion")
    local egg=layer and layer.RiftEgg or set.DormantEgg
    local rings,stones,body={},{},{}
    if layer then
        set.DormantPortal:Destroy()
        set.DormantEgg:Destroy()
        rings={layer.Orbit1,layer.Orbit2}
        for _,p in layer:GetChildren() do
            if p.Name=="Shard" then table.insert(stones,{p,p.CFrame}) end
        end
    else
        -- Lightweight geometry for the first seconds of streaming.
        for j=1,2 do
            local ring=Instance.new("Model",set)
            for i=1,20 do
                part(ring,"Segment",V(1.86,.31,.44),A(0,i*pi/10,0)*CF(0,0,5.94),i%5==0 and "58eaff" or "af53ff")
            end
            ring.WorldPivot=CF()
            rings[j]=ring
        end
        for i=1,6 do
            local cf=origin*CF(i%2==0 and -7 or 7,3+i*2,0)
            local p=part(set,"Shard",V(1,2,1),cf,"553282",Enum.PartType.Wedge)
            p.Material=Enum.Material.Slate
            table.insert(stones,{p,cf})
        end
    end
    for _,p in set:GetDescendants() do
        if p:IsA("BasePart") then
            p.CanCollide,p.CanTouch,p.CanQuery=false,false,false
            p.LocalTransparencyModifier=0
            if p~=egg then table.insert(body,p) end
        elseif p:IsA("SurfaceGui") then p.Enabled=false end
    end
    local flood=egg:FindFirstChildOfClass("PointLight") or light(egg,"cd57ff",15,2)
    local gate=layer and layer.Rift
    local gateSize=gate and gate.Size
    local seams=fractures(egg,s.small)
    local draw=ribbons(egg,s.reduced and 0 or s.small and 3 or 5)
    local base=origin*CF(0,10,1.3)
    local wall=part(s.scene,"Night",V(220,180,1),base*CF(0,0,-14),"100525")
    wall.Material=Enum.Material.SmoothPlastic
    for j=-1,1 do
        local node=part(s.scene,"Rim",Vector3.one,base*CF(j*10,0,-3),"ffffff")
        node.Transparency=1
        light(node,"b159ff",13,1.36)
    end
    local rays=part(s.scene,"Eclipse",Vector3.one,base*CF(0,0,-5),"ffffff")
    rays.Transparency=1
    local shine=not s.reduced and FX.rays(rays,s.dragon and 18 or 13,hex("bd4bff"),6)
    local center=light(rays,"ab53ff",14,2)
    local wash=Instance.new("ColorCorrectionEffect",s.cam)
    s.wash=wash
    wash.Name="EclipseGrade"
    local chunks={}
    for i=1,s.reduced and 4 or s.small and 9 or 15 do
        local a=i*2.4
        local size=1+i%4*.28
        local p=part(s.scene,"Crystal",V(.57,.98,.69)*size,base,i%5==0 and "43eaff" or i%3==0 and "df80ff" or "822cf5",Enum.PartType.Wedge)
        p.Transparency=1
        chunks[i]={p,V(cos(a),sin(a),sin(4*a)*.52)}
    end
    return function(t,k,turn,age,show)
        local burst=1-(1-unit(age/.49))^3
        local lift=ease(t/.24)*1.17+.59*k
        local strain=age<0 and (ease((t-.21)/.15)*(1+sin(t*7))*.12*k) or 0
        local jerk=(.085+.26*k)*sin(t*22)*k
        local lean=s.dir*(.16*sin(t*5)+jerk)
        local at=origin*CF(lean,9.24+lift+strain-.52*ease(1+age/.14),1.3)
        if age<0 then
            egg.CFrame=at*A(lean*.36,turn*.27,lean*.67)
            seams(k)
            flood.Brightness=s.reduced and 1 or 2+5*k^3
        elseif not s.broken then
            s.broken=true
            egg.Transparency=1
            seams(2)
            flood.Enabled=false
            if layer then
                for _,obj in layer.Fountain:GetChildren() do
                    if obj:IsA("Beam") or obj:IsA("ParticleEmitter") then obj.Enabled=false end
                end
            end
        end
        if age<.5 and not s.faded then
            draw(t,k,burst,turn)
            for j,m in rings do
                local sign=j==1 and 1 or -1
                local angle=sign*(turn+.44*t)
                m:PivotTo(at*CF(0,sign*(2.67+.52*sin(t*5)-k+burst*7),0)
                    *A(sign*.26*sin(t*4.4),0,.28+sign*.35*k*cos(t*4))*A(0,angle,0))
            end
            for i,d in stones do
                local v=d[2].Position
                d[1].CFrame=CF(v+V(sin(t*3+i)*k,k*(2.5+sin(i+t*3)),burst*2))*A(i+t*k,i+turn*.41,t*.65)
            end
            if gate then
                gate.Size=gateSize*V(1+k*.45+burst,1+k*.13,1)
                layer.Current.CFrame=gate.CFrame*CF(0,sin(t*3)*1.5,2)
                layer.Current.Transparency=.32+.23*sin(turn)
            end
        end
        if age>=0 and not s.faded then
            local fade=ease(age/.39)
            for _,p in body do p.LocalTransparencyModifier=fade end
            if fade==1 then set.Parent=nil s.faded=true end
        end
        if age>=0 and age<1 then
            for i,chunk in chunks do
                local p,d=unpack(chunk)
                local u=unit(age/(.49+.12*(i%4)))
                p.Transparency=u*u
                p.CFrame=at*CF(d*(2.46+(1-(1-u)^3)*(6+i%6))+V(0,4*u-8*u*u,0))*A(i+u*5,i+u*8,u*4)
            end
        elseif age>=1 and #chunks>0 then
            for _,c in chunks do c[1]:Destroy() end
            table.clear(chunks)
        end
        local intensity=age<0 and .1*k or .19+.72*math.exp(-age*2.7)+.043*sin(age*4)
        wash.Contrast=.04+.105*ease(age/.52)
        wash.Brightness=-.018-.028*ease(age/.52)
        if shine then shine(t,intensity) end
        center.Brightness=s.reduced and 1 or .84+intensity*3
        if show>=0 then center.Color=hex(s.dragon and "ac51ff" or "ac6dff") end
    end,set
end

local function reveal(s,age,show)
    if age<0 or not s.ready then return end
    local pet=s.reward
    local fly=ease(age/(s.dragon and .32 or .21))
    local snap=show>0 and math.exp(-show*6)*sin(show*11) or 0
    local yaw=({[148]=-.5,[149]=-.34,[150]=.48,[151]=-.55,[152]=.52})[s.row.id]
    local turn=yaw and yaw+(.11*sin(age*2)+.55*(1-fly))*s.dir or age*2.1+.44
    local depth=1.3+(fly-1)*(s.dragon and 10 or 5)+snap*2
    local y=10.4+(fly-1)*1.6+.27*sin(age*3)+snap
    local x=s.dragon and 1.18*fly or 0
    pet:PivotTo(origin*CF(x,y,depth)*A(.14,turn,0))
    if not pet.Parent then pet.Parent=s.scene end
    if yaw then Rig.pose(pet,"Idle",age*1.17+.68,s.reduced) end
    if s.dragon and not s.lit then
        local glow=ease((show+.13)/.36)
        for _,item in s.pieces do
            local p,color,material=unpack(item)
            local moon=p.Name:find("Moon")
            local head=p.Name=="Head_Glow"
            if moon or head then
                p.LocalTransparencyModifier=1-ease((age-(moon and .16 or .1))/.18)
            else
                p.Material=glow>.54 and material or Enum.Material.SmoothPlastic
                p.Color=hex("0d0417"):Lerp(color,glow)
            end
        end
        s.lit=glow==1
    end
end

local function overlay(s,name)
    local gui=s.gui
    gui.Name="RiftOpening"
    gui.DisplayOrder=32
    gui.IgnoreGuiInset=true
    gui.ResetOnSpawn=false
    local flash=Instance.new("Frame",gui)
    flash.Name="Shock"
    flash.Size=UDim2.fromScale(1,1)
    flash.BorderSizePixel=0
    flash.BackgroundColor3=hex("f7deff")
    flash.BackgroundTransparency=1
    local veil=Instance.new("Frame",gui)
    veil.Name="Transition"
    veil.Size=UDim2.fromScale(1,1)
    veil.BackgroundColor3=hex("0d0623")
    veil.BorderSizePixel=0
    veil.ZIndex=7
    local box=Instance.new("Frame",gui)
    box.Name="Caption"
    box.BackgroundTransparency=1
    box.AnchorPoint=Vector2.new(.5,1)
    box.Size=UDim2.fromScale(.94,.234)
    box.Visible=false
    local details=s.row.odds.."   •   "
    if s.row.kind=="pet" then
        details..="$"..N.fmt(s.row.rate).."/s"
    elseif s.row.kind=="item" then
        details..="×"..C.Mutations[s.row.id][2]/100 .." income"
    else details..="Income bonus active" end
    local function caption(key,title,y,h,max,tint)
        return H.text(box,key,title,UDim2.fromScale(.02,y),UDim2.fromScale(.96,h),max,hex(tint))
    end
    caption("Title",name,.015,.52,52,s.dragon and "ffdf89" or "fff4ff")
    caption("Details",details,.56,.31,31,"93fff1")
    local skip=H.action(gui,"Skip","Skip","purple",UDim2.new(1,-89,0,66),110,44,21,function() s.finish(true) end)
    skip.ZIndex=10
    return function(t,k,age,show)
        veil.BackgroundTransparency=math.min(ease(t/.14),ease((s.timing.duration-t)/.11))
        local peak=age>=0 and math.exp(-age*8) or ease(1+age/.075)
        if s.dragon and show>=0 then peak+=.58*math.exp(-show*6) end
        flash.BackgroundTransparency=1-peak*(s.reduced and .08 or .91)
        if show>=0 then
            box.Visible=true
            box.Position=UDim2.fromScale(.5,.96+.064*(1-ease(show/.19)))
        end
    end
end

local function camera(s,t,k,age,show)
    local view=s.cam.ViewportSize
    local aspect=math.max(.32,view.X/math.max(1,view.Y))
    local wide=({[148]=12,[149]=13,[150]=15,[151]=18,[152]=22.4})[s.row.id] or 10
    local land=ease((show+.08)/.42)
    local anticipation=ease(t/.2)
    local push=ease((t-.2)/(s.timing.impact-.2))
    local height=20-anticipation*4.2-push*4
    local width=16-anticipation*2.7-push*3
    if age>=0 then
        local hit=ease(age/.24)
        height+=(16.8-height)*hit
        if s.dragon then height=11.8+5.9*hit+.54*land end
        width+=(wide-width)*hit
        if s.dragon then width-=1.1*ease((age-.9)/.6) end
    end
    local fov=s.reduced and 40 or 42-anticipation*4+land*2
    local dist=math.max(height,width/aspect)*.5/math.tan(math.rad(fov)*.5)
    local angle=s.dir*(.29*(1-anticipation)+.094*sin(t*2.2)*(1-land)+land*.08*cos(t*1.35))
    local y=9.18+anticipation*1.12-(age>=0 and ease(age/.34)*1.34 or 0)
    local target=origin.Position+V(0,y,1.3)
    local pitch=-.11+.17*anticipation+.095*push-.11*land
    if s.reduced then angle,pitch=0,.04 end
    local eye=target+V(sin(angle),pitch,cos(angle))*dist
    local hit=math.max(0,age>=0 and math.exp(-age*11) or 0,s.dragon and show>=0 and math.exp(-show*8) or 0)
    local shake=s.reduced and 0 or (age<0 and .025*k or 0)+.22*hit
    s.cam.FieldOfView=fov
    s.cam.Focus=CF(target)
    s.cam.CFrame=CFrame.lookAt(eye,target)*CF(shake*sin(101*t),shake*cos(73*t),0)
end

local function sequence(s,host,name)
    local stageStep,set=stage(s,host)
    s.set=set
    local display=overlay(s,name)
    prepareReward(s)
    local impact,show=s.timing.impact,s.timing.reveal
    local cues={{0,"whoosh",.13,1.22},{impact-.13,"crack",.11,1.17},
        {impact,"impact",.23,.9},{show+.06,"pluck",.16,1.4},{show+.21,"coin",.06,1.35}}
    if s.dragon then table.insert(cues,{show,"boom",.17,1.1}) end
    local start
    return function()
        local now=os.clock()
        start=start or now
        local t=now-start
        if workspace.CurrentCamera~=s.cam or not s.gui.Parent or s.hum.Health<=0 or player.Character~=s.char then
            s.finish(false)
            return
        end
        if t>=s.timing.duration then s.finish(true) return end
        s.hum:Move(Vector3.zero)
        local age,shown=t-impact,t-show
        local v=unit(t/impact)
        local k=.34*ease(v*2)+.66*v*v*v
        local turn=s.dir*(v+2.6*v^3+1.6*ease(age/.26))
        camera(s,t,k,age,shown)
        stageStep(t,k,turn,age,shown)
        reveal(s,age,shown)
        display(t,k,age,shown)
        local remaining=s.timing.duration-t
        if remaining<.23 then
            for _,voice in s.sounds do
                if voice.Parent then voice.Volume=voice:GetAttribute("RiftLevel")*ease(remaining/.23) end
            end
        end
        for _,cue in cues do
            if t>=cue[1] and not cue.played then
                cue.played=true
                if t-cue[1]<.2 then
                    local ok,sound=pcall(Motion.sound,cue[2],cue[3],cue[4])
                    if ok and sound then
                        sound:SetAttribute("RiftLevel",sound.Volume)
                        table.insert(s.sounds,sound)
                    end
                end
            end
        end
    end
end

function Hatch.play(ui,row,name,complete)
    local char=player.Character
    local hum=char and char:FindFirstChildOfClass("Humanoid")
    local cam=workspace.CurrentCamera
    local hub=workspace.Expedition.Hub:FindFirstChild("Permanent")
    local host=hub and hub:FindFirstChild("RiftIncubator")
    if not hum or not cam or not host or ui.hatching then complete(false) return end
    variation=variation%3+1
    local s={row=row,timing=C.Rift.timing(row),dragon=row.kind=="pet" and row.id==C.Rift.dragon,
        small=Input.TouchEnabled or ui.reduced,reduced=ui.reduced,dir=({1,-1,.67})[variation],
        cam=cam,char=char,hum=hum,sounds={},scene=Instance.new("Folder"),gui=Instance.new("ScreenGui")}
    local saved={cam.CameraType,cam.CFrame,cam.FieldOfView,cam.Focus,ui.gui.Enabled}
    local touch=player.PlayerGui:FindFirstChild("TouchGui")
    local oldTouch=touch and touch.Enabled
    function s.finish(reopen)
        if s.done then return end
        s.done=true
        Run:UnbindFromRenderStep("RiftOpening")
        CAS:UnbindAction("RiftSkip")
        CAS:UnbindAction("RiftHold")
        if s.wash then s.wash:Destroy() end
        if s.set then s.set:Destroy() end
        if s.ready and s.reward then s.reward:Destroy() end
        s.scene:Destroy()
        s.gui:Destroy()
        for _,voice in s.sounds do voice:Destroy() end
        if cam.Parent then
            cam.CFrame,cam.FieldOfView,cam.Focus=saved[2],saved[3],saved[4]
            cam.CameraType=saved[1]
        end
        if touch and touch.Parent then touch.Enabled=oldTouch end
        ui.hatching=false
        ui.gui.Enabled=saved[5]
        complete(reopen)
    end
    local ok,err=pcall(function()
        ui.close()
        ui.hatching=true
        ui.gui.Enabled=false
        if touch then touch.Enabled=false end
        s.scene.Name="RiftOpening"
        local step=sequence(s,host,name)
        s.scene.Parent=workspace
        s.gui.Parent=player.PlayerGui
        cam.CameraType=Enum.CameraType.Scriptable
        CAS:BindActionAtPriority("RiftHold",function() return Enum.ContextActionResult.Sink end,false,3100,
            unpack(Enum.PlayerActions:GetEnumItems()))
        CAS:BindActionAtPriority("RiftSkip",function(_,state)
            if state==Enum.UserInputState.Begin then s.finish(true) end
            return Enum.ContextActionResult.Sink
        end,false,3200,Enum.KeyCode.Space,Enum.KeyCode.ButtonB,Enum.KeyCode.Return)
        Run:BindToRenderStep("RiftOpening",Enum.RenderPriority.Camera.Value+5,function()
            local good,why=pcall(step)
            if not good then warn("Rift opening",why) s.finish(true) end
        end)
        task.delay(s.timing.duration+1,function() if not s.done then s.finish(true) end end)
    end)
    if not ok then warn("Rift presentation unavailable",err) s.finish(true) end
end
return Hatch
