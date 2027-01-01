local R=game.ReplicatedStorage
local C=require(R.Balance)
local S=require(R.Specimens)
local V,CF,A,hex=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromHex
local TS=game:GetService("TweenService")
local Debris=game:GetService("Debris")
local FX={}
local white=Color3.new(1,1,1)
local function smooth(t)
    t=math.clamp(t,0,1)
    return t*t*(3-2*t)
end
local function tween(obj,duration,props)
    TS:Create(obj,TweenInfo.new(duration,Enum.EasingStyle.Quad),props):Play()
end
-- One shared radial mask and one glint, both generated locally. Fall back to built-in textures.
local masks={}
local function texture(star)
    local key=star and "Glint" or "Sunburst"
    if masks[key] then return masks[key] end
    local n=star and 48 or 192
    local size=Vector2.new(n,n)
    local ok,img=pcall(function() return game.AssetService:CreateEditableImage({Size=size}) end)
    if not ok or not img then
        masks[key]=Content.fromUri("rbxasset://textures/particles/"..(star and "sparkles_main.dds" or "forcefield_glow_main.dds"))
        return masks[key]
    end
    local pixels=buffer.create(n*n*4)
    for y=0,n-1 do
        for x=0,n-1 do
            local dx,dy=(x+.5)*2/n-1,(y+.5)*2/n-1
            local r=math.sqrt(dx*dx+dy*dy)
            local a
            if star then
                a=1-smooth((math.abs(dx)^.65+math.abs(dy)^.65-.86)*8)
            else
                local blade=smooth((math.cos(math.atan2(dy,dx)*16)-.05)*9)
                local core=1-smooth((r-.21)/.62)
                a=(.82*blade*(1-smooth((r-.5)*2))+.72*core)*(1-smooth((r-.94)/.06))
            end
            buffer.writeu32(pixels,4*(y*n+x),0xffffff+math.round(255*math.min(a,1))*16777216)
        end
    end
    img:WritePixelsBuffer(Vector2.zero,size,pixels)
    masks[key]=Content.fromObject(img)
    return masks[key]
end
-- A rolling bank of overlapping, cel-shaded lobes. The lower edge dissolves
-- first so a cloud can skim the ground without a hard billboard seam.
local lobes={
    {-.62,.14,.33},{.6,.18,.34},{.29,-.13,.46},
    {-.25,-.2,.51},{.05,.2,.44},{-.44,.29,.26},{.48,.37,.22},
}
local function cloud(x,y)
    local value,alpha=1,0
    for _,q in lobes do
        local u,v=(x-q[1])/q[3],(y-q[2])/q[3]
        local r=u*u+v*v
        if r<1 then
            local shade=u*.38+v-.36*math.sqrt(1-r)
            value=1-.23*smooth((shade+.04)*15)-.16*smooth((shade-.5)*12)
            alpha=math.max(alpha,smooth((1-r)*12))
        end
    end
    return value,alpha*(1-smooth((y-.18)*2.1))
end
-- Broken, tapering brush strokes around the leading edge of the pressure wave.
local function sweep(x,y)
    local a=math.atan2(y,x)
    local r=math.sqrt(x*x+y*y)+.018*math.sin(9*a)+.014*math.sin(17*a)
    local edge=.82+.03*math.sin(23*a)
    local w=.075+.049*math.sin(5*a)+.038*math.sin(11*a)
    local band=math.max(0,w-math.abs(r-edge))
    local arc=.035*math.sin(3*a)-math.abs(r-.6-.07*math.sin(3*a+1))
    local flecks=.03*math.sin(21*a)-math.abs(r-.934)
    local spikes=.035*(r-.55)-math.abs(math.sin(7*a+.18*math.sin(3*a)))*.095
    return 1,smooth(math.max(band,arc,flecks,math.min(spikes,.99-r))*75)
end
local function bake(key,n,paint)
    local size=Vector2.new(n,n)
    local ok,img=pcall(function() return game.AssetService:CreateEditableImage({Size=size}) end)
    if not ok or not img then return end
    local pixels=buffer.create(n*n*4)
    for y=0,n-1 do
        for x=0,n-1 do
            local light,a=paint((x+.5)*2/n-1,(y+.5)*2/n-1)
            buffer.writeu32(pixels,4*(y*n+x),math.round(light*255)*65793+math.round(a*255)*16777216)
        end
    end
    img:WritePixelsBuffer(Vector2.zero,size,pixels)
    masks[key]=Content.fromObject(img)
end
function FX.warm()
    texture(true)
    texture(false)
    task.wait()
    bake("Dust",80,cloud)
    task.wait()
    bake("Sweep",160,sweep)
end
local function image(parent,star,color,scale)
    local img=Instance.new("ImageLabel")
    img.BackgroundTransparency=1
    img.AnchorPoint=Vector2.new(.5,.5)
    img.Position=UDim2.fromScale(.5,.5)
    img.Size=UDim2.fromScale(scale,scale)
    img.ImageContent=texture(star)
    img.ImageColor3=color
    img.Parent=parent
    return img
end
function FX.rays(host,radius,color,rank)
    local gui=Instance.new("BillboardGui")
    gui.Name="RevealLight"
    gui.Size=UDim2.fromScale(2*radius,2*radius)
    gui.LightInfluence=0
    gui.MaxDistance=96
    gui.StudsOffset=V(0,0,-radius*.22)
    gui.ClipsDescendants=false
    local rays=image(gui,false,color,1)
    local core=image(gui,false,color:Lerp(white,.65),.74)
    local spectrum,edge,outer
    if rank==15 then
        spectrum=FX.luckTag(rays)
        edge=FX.luckTag(core)
        outer=image(gui,false,white,1.1)
        FX.luckTag(outer).Rotation=90
    end
    local stars={}
    for i=1,(rank==15 and 20 or 12) do
        local star=image(gui,true,i%3==0 and color:Lerp(white,.4) or white,.07)
        star.Rotation=i*19%45-22
        stars[i]=star
    end
    gui.Parent=host
    return function(age,alpha,hue)
        local k=.94+.055*math.sin(4*age)
        rays.Rotation=age*24
        rays.Size=UDim2.fromScale(k,k)
        rays.ImageTransparency=1-alpha
        core.Rotation=age*24+1
        core.ImageTransparency=1-(spectrum and .49 or .87)*alpha
        if spectrum then
            spectrum.Rotation=age*68
            edge.Rotation=176+age*68
            outer.Rotation=-age*22
            outer.ImageTransparency=1-.23*alpha
        end
        if hue then rays.ImageColor3=hue core.ImageColor3=hue:Lerp(white,.6) end
        for i,s in stars do
            local t=(age*1.1+i*.347)%1
            local r=.27+t*.19
            local a=i*2.4+age*.25
            local size=(.05+.021*(i%3))*math.sin(t*math.pi)^1.55
            s.Position=UDim2.fromScale(.5+r*math.cos(a),.5+r*math.sin(a))
            s.Size=UDim2.fromScale(size,size)
            s.ImageTransparency=1-alpha
            if spectrum and i%2==0 then s.ImageColor3=Color3.fromHSV((i*.19+age*.16)%1,.62,1) end
        end
    end,gui
end
local function part(pos)
    local p=Instance.new("Part")
    p.Name="Reveal"
    p.Anchored=true
    p.CanCollide=false
    p.CanQuery=false
    p.CanTouch=false
    p.CastShadow=false
    p.Transparency=1
    p.Size=V(.1,.1,.1)
    p.Position=pos
    p.Parent=workspace
    return p
end
function FX.ring(pos,radius,color,life)
    local pivot=part(pos)
    local points={}
    for i=0,3 do
        local angle=i*math.pi*.5
        local a=Instance.new("Attachment",pivot)
        a.Axis=V(-math.sin(angle),0,math.cos(angle))
        local offset=V(math.cos(angle),0,math.sin(angle))*radius
        a.Position=offset*.24
        tween(a,life,{Position=offset})
        points[i]=a
    end
    for i=0,3 do
        local b=Instance.new("Beam")
        b.Attachment0=points[i]
        b.Attachment1=points[(i+1)%4]
        b.CurveSize0=radius*.1325
        b.CurveSize1=b.CurveSize0
        b.FaceCamera=true
        b.Segments=14
        b.LightEmission=.85
        b.LightInfluence=0
        b.Width0=radius*(i%2==0 and .083 or .046)
        b.Width1=.01
        b.Color=ColorSequence.new(white,color)
        b.Transparency=NumberSequence.new(.01,.45)
        b.Parent=pivot
        tween(b,life,{Width0=0,Width1=0,CurveSize0=radius*.5523,CurveSize1=radius*.5523})
    end
    tween(pivot,life,{CFrame=CF(pos)*A(0,2.1,0)})
    Debris:AddItem(pivot,life+.04)
end
local mobile=game:GetService("UserInputService").TouchEnabled
local rng=Random.new()
local function sprite(host,mask,color,offset)
    local gui=Instance.new("BillboardGui")
    gui.LightInfluence=0
    gui.MaxDistance=90
    gui.StudsOffsetWorldSpace=offset
    gui.ClipsDescendants=false
    gui.Size=UDim2.fromScale(.1,.1)
    local img=Instance.new("ImageLabel")
    img.BackgroundTransparency=1
    img.AnchorPoint=Vector2.one*.5
    img.Position=UDim2.fromScale(.5,.5)
    img.Size=UDim2.fromScale(1,1)
    img.ImageContent=mask
    img.ImageColor3=color
    img.Parent=gui
    gui.Parent=host
    return gui,img
end
local function scatter(gui,img,to,width,life,spin)
    local rise=life*.29
    tween(gui,life,{StudsOffsetWorldSpace=to})
    tween(gui,rise,{Size=UDim2.fromScale(width,width)})
    tween(img,life,{Rotation=spin})
    task.delay(rise,function()
        if not gui.Parent then return end
        local tail=TweenInfo.new(life-rise,Enum.EasingStyle.Quad,Enum.EasingDirection.In)
        TS:Create(img,tail,{ImageTransparency=1,Size=UDim2.fromScale(.16,.16)}):Play()
    end)
end
function FX.glints(center,color,count,grow)
    local pivot=part(center)
    local k=math.min(2.85,grow)
    count=math.min(count,mobile and 5 or 8)
    local phase=rng:NextNumber(0,6.28)
    for i=1,count do
        local angle=phase+6.283*i/count
        local dir=workspace.CurrentCamera.CFrame:VectorToWorldSpace(V(math.sin(angle),math.cos(angle),-.18))
        local gui,img=sprite(pivot,texture(true),i%2==0 and white or color:Lerp(white,.4),dir*1.35*k)
        scatter(gui,img,dir*rng:NextNumber(2.5,4.2)*k,rng:NextNumber(.52,1.14)*k,.43,42)
    end
    Debris:AddItem(pivot,.46)
end
local smoke=Content.fromUri("rbxasset://textures/particles/smoke_main.dds")
local function puff(host,color,from,to,width,life)
    local gui,img=sprite(host,masks.Dust or smoke,color,from)
    img.Rotation=rng:NextNumber(-12,12)
    img.ImageTransparency=.05
    scatter(gui,img,to,width,life,img.Rotation+(to.X<0 and -1 or 1)*rng:NextNumber(9,29))
end
function FX.dust(host,color,scale,normal,count)
    for i=1,count do
        local angle=6.283*i/count
        local dir=V(math.sin(angle),rng:NextNumber(.23,.94),math.cos(angle))
        local offset=(normal*.92+dir)*scale
        puff(host,color:Lerp(white,.86),offset*.12,offset,scale*rng:NextNumber(.86,1.41),.32)
    end
end
function FX.slam(pos,radius,color)
    local pivot=part(pos+V(0,.14,0))
    pivot.Name="ShellLanding"
    local phase=rng:NextNumber(0,6.28)
    pivot.CFrame*=A(0,phase,0)
    Debris:AddItem(pivot,.76)
    if masks.Sweep then
        local surface=Instance.new("SurfaceGui")
        surface.Face=Enum.NormalId.Top
        surface.CanvasSize=Vector2.new(256,256)
        surface.LightInfluence=0
        surface.Brightness=1.6
        surface.Parent=pivot
        local img=Instance.new("ImageLabel")
        img.BackgroundTransparency=1
        img.Size=UDim2.fromScale(1,1)
        img.ImageContent=masks.Sweep
        img.Parent=surface
        pivot.Size=V(.43,.01,.43)*radius
        tween(pivot,.48,{Size=V(2.3,.01,2.3)*radius,CFrame=pivot.CFrame*A(0,1.3,0)})
        TS:Create(img,TweenInfo.new(.48,Enum.EasingStyle.Quad,Enum.EasingDirection.In),{ImageTransparency=1}):Play()
    else
        FX.ring(pos+V(0,.2,0),radius,white,.48)
    end
    local count=mobile and 8 or 10
    for i=1,count do
        local angle=phase+6.283*i/count
        local dir=V(math.sin(angle),0,math.cos(angle))*radius
        local width=radius*rng:NextNumber(.58,.8)
        local to=dir*rng:NextNumber(.81,1.08)+V(0,width*.24,0)
        puff(pivot,hex("fffaf3"),dir*.17,to,width,rng:NextNumber(.51,.68))
    end
end
function FX.land(pos,radius)
    FX.ring(pos+V(0,.15,0),radius*1.65,hex("fff3dc"),.52)
    for i=1,14 do
        local a=2*math.pi*i/14
        local dir=V(math.sin(a),0,math.cos(a))
        local size=(.14+.15*(i%3))*radius
        local puff=part(pos+dir*radius*.6+V(0,.1,0))
        puff.Shape=Enum.PartType.Ball
        puff.Material=Enum.Material.SmoothPlastic
        puff.Color=hex("fff1d9")
        puff.Transparency=.18
        local life=.44+(i%4)*.06
        tween(puff,.14,{Size=V(1.25,1,1.25)*size})
        tween(puff,life,{Position=pos+dir*radius*(1.36+(i%2)*.34)+V(0,size*.52,0),Transparency=1})
        task.delay(.15,function() if puff.Parent then tween(puff,life-.15,{Size=V(.07,.07,.07)}) end end)
        Debris:AddItem(puff,life+.05)
    end
end
function FX.lift(age,height)
    local t=age/C.HatchLock
    local up=math.min(1,t/.28)
    local rise=1-(1-up)^3
    return height*rise*(1+.045*math.sin(t*math.pi*3))*(1-smooth((t-.69)/.31))
end
-- Short, tapered glints radiate out of the flash. All silhouettes share the same mask.
function FX.flash(center,radius,color)
    local p=part(center)
    local light=Instance.new("PointLight",p)
    light.Color=color
    light.Range=radius*1.35
    light.Brightness=3
    tween(light,.53,{Brightness=0})
    local gui=Instance.new("BillboardGui",p)
    gui.Size=UDim2.fromScale(radius*2,radius*2)
    gui.LightInfluence=0
    gui.StudsOffset=V(0,0,radius*.28)
    gui.ClipsDescendants=false
    for i=1,16 do
        local a=i*2.4
        local big=i%3==0
        local star=image(gui,true,big and color:Lerp(white,.42) or white,0)
        star.Rotation=i%4*12
        local d=big and .15 or .065
        tween(star,.16,{Size=UDim2.fromScale(d,d)})
        local r=.3+(i%5)*.064
        local life=.51+.05*(i%6)
        tween(star,life,{Position=UDim2.fromScale(.5+r*math.cos(a),.5+r*math.sin(a)),Rotation=star.Rotation+40})
        task.delay(.18,function() if star.Parent then tween(star,life-.18,{Size=UDim2.fromScale(0,0),ImageTransparency=.8}) end end)
        if i%2==0 then
            local ray=image(gui,true,white,0)
            ray.Rotation=i*22.5+14
            tween(ray,.1,{Size=UDim2.fromScale(.09,i%4==0 and 1.12 or .79)})
            task.delay(.1,function() if ray.Parent then tween(ray,.32,{ImageTransparency=1,Size=UDim2.fromScale(.006,1.22)}) end end)
        end
    end
    local e=S.particles(p,color:ToHex(),0)
    e.Speed=NumberRange.new(8,19)
    e.SpreadAngle=Vector2.new(180,180)
    e:Emit(25)
    Debris:AddItem(p,1.2)
end
-- A short expanding star field with a clear center for the rising animal.
function FX.revealStars(center,radius,tint,count)
    local host=part(center)
    local gui=Instance.new("BillboardGui",host)
    gui.Size=UDim2.fromScale(radius*2,radius*2)
    gui.LightInfluence=0
    gui.ClipsDescendants=false
    for i=1,count do
        local angle=i*2.4
        local x,y=math.cos(angle),math.sin(angle)
        local r=.34+.055*(i%5)
        local size=i%3==0 and .24 or .11
        local star=image(gui,true,i%4==0 and tint:Lerp(white,.65) or white,0)
        star.Position=UDim2.fromScale(.5+x*.14,.5+y*.14)
        star.Rotation=-14
        tween(star,.12,{Size=UDim2.fromScale(size,size)})
        local life=.48+.055*(i%5)
        tween(star,life,{Position=UDim2.fromScale(.5+x*r,.44+y*r),Rotation=18})
        task.delay(.15,function()
            if star.Parent then tween(star,life-.15,{Size=UDim2.fromScale(0,0),ImageTransparency=1}) end
        end)
    end
    game.Debris:AddItem(host,.8)
end

-- Spawn and sustained aura share one billboard. Keep permanent glints at 20 Hz.
function FX.egg(host,luck,k)
    local power=math.log(luck/25)/math.log(C.MaxLuck/25)
    local draw,gui=FX.rays(host,k*(4.35+power*2.35),white)
    local light=Instance.new("PointLight",host)
    light.Range=math.min(18,11*k)
    local last=-1
    return function(t,on,age)
        if gui.Enabled~=on then gui.Enabled=on light.Enabled=on end
        if not on or t-last<.05 then return end
        last=t
        local spawn=1-smooth((age-1.25)/.8)
        local hue=Color3.fromHSV((t*(.22+.12*power)+.34*(1-math.exp(-age*.7)))%1,.76,1)
        light.Color=hue
        light.Brightness=.6+power*.65+1.35*spawn
        draw(t,.45+power*.25+.28*spawn,hue)
    end
end
function FX.spawn(base,luck,k,sound)
    local power=math.log(luck/25)/math.log(C.MaxLuck/25)
    local color=hex("7efaff")
    FX.ring(base+V(0,.15,0),k*(6+4*power),color,.74)
    FX.flash(base+V(0,2.1*k,0),k*(5.2+power*4),color)
    sound("whoosh",.095+.05*power,1.12)
    sound("pluck",.074,1.08)
end
return FX
