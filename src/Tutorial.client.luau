-- First-session guide. The server owns the step (player attribute Tutorial, advanced by real actions in
-- Ranch tutorial()). This script only points: it finds the live goal of the step and marks it with a 3D
-- arrow and a soft spotlight, or with a glow on the HUD element. ExpeditionClient reads U.goal
-- {caption,pos} and draws the ground ribbon and the short caption. Nothing here blocks input.
-- Live joins replicate in stages. Wait for the initial snapshot before indexing the map.
if not game:IsLoaded() then game.Loaded:Wait() end
local R=game.ReplicatedStorage
local Run=game:GetService("RunService")
local Input=game:GetService("UserInputService")
local Http=game:GetService("HttpService")
local p=game.Players.LocalPlayer
local C=require(R:WaitForChild("Balance"))
local N=require(R:WaitForChild("Amount"))
local K=require(R:WaitForChild("UiKit"))
local HUD=require(R.HudStyle)
local U=require(R:WaitForChild("Interface"))
local F=require(R:WaitForChild("Motion"))
local W=workspace:WaitForChild("Expedition")
local V,CF,hex=Vector3.new,CFrame.new,Color3.fromHex
local create=K.create
local steps=C.Tutorial.steps
local violet=hex("963CFF")
local function attr(k) return p:GetAttribute(k) end
while attr("Tutorial")==nil or attr("Pen")==nil do task.wait(.2) end
local function rootPart()
    local char=p.Character
    return char and char:FindFirstChild("HumanoidRootPart")
end
local gui=create("ScreenGui",p.PlayerGui,{Name="Guide",ResetOnSpawn=false,DisplayOrder=6,ZIndexBehavior=Enum.ZIndexBehavior.Sibling})
gui.RootLocalizationTable=HUD.locale
local pen=W.Pens:WaitForChild(tostring(attr("Pen")))
local function guided() return attr("Tutorial")<=#steps end

-- Newcomers get one short camera settle over the first biome. It follows the runner, any input ends it.
local function settle()
    local cam=workspace.CurrentCamera
    local rate=1/2.4
    local function hurry() rate=6 end
    local conn=Input.InputBegan:Connect(hurry)
    local t=0
    cam.CameraType=Enum.CameraType.Scriptable
    while t<1 do
        t=math.min(1,t+Run.PreRender:Wait()*rate)
        local root=rootPart()
        if not root then break end
        if root.AssemblyLinearVelocity.Magnitude>6 then hurry() end
        local a=1-(1-t)^3
        local focus=root.Position+V(0,1.5,0)
        cam.CFrame=CFrame.lookAt(focus+V(0,30,24),focus+V(0,0,-44)):Lerp(CFrame.lookAt(focus+V(0,7.5,14.2),focus),a)
    end
    conn:Disconnect()
    cam.CameraType=Enum.CameraType.Custom
end

-- A flat landing pool, with the same silhouette as the moving trail above it.
local function destination()
    local spot=create("Part",nil,{Name="GuideSpot",Anchored=true,CanCollide=false,CanQuery=false,CanTouch=false,
        CastShadow=false,Transparency=1,Size=V(10,.04,10)})
    local floor=create("SurfaceGui",spot,{Face=Enum.NormalId.Top,CanvasSize=Vector2.new(160,160),LightInfluence=0})
    local pool=create("Frame",floor,{AnchorPoint=Vector2.one*.5,Position=UDim2.fromScale(.5,.5),
        BackgroundColor3=violet,BackgroundTransparency=.34,BorderSizePixel=0})
    create("UICorner",pool,{CornerRadius=UDim.new(1,0)})
    local rim=K.stroke(pool,hex("ffffff"),5)
    local board=create("Frame",gui,{Name="GuideArrow",BackgroundTransparency=1,Visible=false,AnchorPoint=Vector2.one*.5})
    local arrow=F.guideArrow(board)
    arrow.Rotation=180
    return spot,pool,rim,board,arrow
end

-- HUD glow: a rounded frame around the button, soft rings outside it and the same arrow beside it.
local ring=create("Frame",gui,{Name="Spotlight",BackgroundTransparency=1,AnchorPoint=Vector2.new(.5,.5),Visible=false})
K.corner(ring,18)
local ringScale=create("UIScale",ring,{})
K.stroke(ring,hex("ffffff"),7)
local rim=create("Frame",ring,{BackgroundTransparency=1,Size=UDim2.fromScale(1,1)})
K.corner(rim,18)
K.stroke(rim,violet,4)
for i=1,5 do
    local soft=create("Frame",ring,{BackgroundTransparency=1,Size=UDim2.fromScale(1,1)})
    K.corner(soft,18)
    K.stroke(soft,violet,4+i*5).Transparency=.82
end
local pointer=create("Frame",gui,{Name="Pointer",BackgroundTransparency=1,AnchorPoint=Vector2.one*.5,Visible=false})
F.guideArrow(pointer).Rotation=180

-- Live goals. Each returns {pos,top,floor,model,gui,side,progress,step}: pos is the target of the ribbon, top the
-- height of the arrow, floor the height of the glow, model an outline, gui the HUD element to light up and
-- step the caption when it is not the current one.
local egg
local function eligible(m)
    local owner=m:GetAttribute("OwnerId")
    return m.Parent==W.Fossils and m:GetAttribute("Zone")==1 and (not owner or owner==p.UserId)
        and m:GetAttribute("HP")~="0" and m:FindFirstChild("Marker")~=nil
end
local function crack(pos)
    if U.mining and eligible(U.mining) then egg=U.mining end
    if not egg or not eligible(egg) then
        local best=math.huge
        egg=nil
        for _,m in W.Fossils:GetChildren() do
            if not eligible(m) then continue end
            -- The starter site waits right behind the red line with the lightest shell.
            local d=(m:GetPivot().Position-pos).Magnitude-(m:GetAttribute("Starter") and 200 or 0)+(m:GetAttribute("Special") and 90 or 0)
            if d<best then egg,best=m,d end
        end
    end
    if not egg then return {quiet=true} end
    local at=egg:GetPivot().Position
    return {step="Crack",pos=at,deposit=egg}
end
local function hatchling(pos)
    local folder=W:FindFirstChild("Hatchlings")
    local now=workspace:GetServerTimeNow()
    local found,best=nil,220
    for _,m in folder and folder:GetChildren() or {} do
        local own=m:GetAttribute("Reserved")==p.UserId
        if not own and m:GetAttribute("Reserved") and (m:GetAttribute("Release") or 0)>now then continue end
        local d=(m:GetPivot().Position-pos).Magnitude-(own and 400 or 0)
        if d<best then found,best=m,d end
    end
    return found
end
local function saving(price)
    return {step="Earn",gui=U.wallet:FindFirstChild("Cash"),side="right",progress=math.clamp(N.ratio(attr("Cash") or "0",price),0,1)}
end
local function place()
    if attr("Carry") then
        local lawn=pen:FindFirstChild("Lawn")
        if not lawn then return {quiet=true} end
        return {step="Place",pos=lawn.Position+V(0,0,-9),top=8,floor=lawn.Position.Y+.4}
    end
    local dock=U.gui.HUD:FindFirstChild("Hotbar")
    local slot=dock and dock:FindFirstChild("Slot1")
    if slot and attr("Bag")~="[]" then return {step="Place",gui=slot} end
end
local goals={Crack=crack}
function goals.Pick(pos)
    local m=hatchling(pos)
    if m then
        local marker=m:FindFirstChild("Marker")
        local at=m:GetPivot().Position
        return {pos=at,top=(marker and marker.Position.Y or at.Y+4)+3,model=m}
    end
    -- The shell just broke. Stay quiet until the animal lands.
    if U.cracked and os.clock()<U.cracked.till then return {pos=U.cracked.pos,quiet=true} end
    return crack(pos)
end
function goals.Run(pos) return {step="Run",pos=V(math.clamp(pos.X,-66,66),2,6),top=8} end
function goals.Place(pos) return place() or crack(pos) end
function goals.Earn() return saving(C.cost("Mill",1)) end
function goals.Mill(pos)
    if N.less(attr("Cash") or "0",C.cost("Mill",1)) then return saving(C.cost("Mill",1)) end
    local board=pen:FindFirstChild("MillBoard")
    if not board then return {} end
    local front=board.CFrame.LookVector*((pos-board.Position):Dot(board.CFrame.LookVector)<0 and -6 or 6)
    return {pos=(board.Position+front)*V(1,0,1)+V(0,1,0),at=board.Position,top=9.6,model=board}
end
function goals.Train()
    local mill=pen:FindFirstChild("Mill")
    local belt=mill and mill:FindFirstChild("Belt")
    if attr("Training") or not belt then return {} end
    return {pos=belt.Position,top=9.5,floor=belt.Position.Y+belt.Size.Y/2+.1}
end
function goals.Drill()
    local price=C.cost("Drill",math.min(#C.Drills,(attr("Drill") or 1)+1))
    if N.less(attr("Cash") or "0",price) then return saving(price) end
    local pad=W:FindFirstChild("ShopPad")
    return pad and {pos=pad.Position,top=8} or {quiet=true}
end
function goals.Trail(pos)
    if not W:FindFirstChild("TrailPad") or pos.Z<=2 or attr("Carry") or attr("Training") or U.menu
        or (attr("Trails") or 0)>0 or N.less(attr("Cash") or "0",C.cost("Trail",1)) then
        return {quiet=true}
    end
    return {pos=W.TrailPad.Position,top=8}
end
local captions={}
for _,row in steps do captions[row[1]]=row[2] end
local residents=0
local function countResidents()
    residents=#Http:JSONDecode(attr("Owned") or "[]")
end
p:GetAttributeChangedSignal("Owned"):Connect(countResidents)
countResidents()
local capacityAt={}
local function fullRanch(pos)
    local tier=attr("Ranch")
    if not attr("Carry") or not tier or tier>=#C.RanchSlots or residents<C.RanchSlots[tier] or pos.Z<=0
        or N.less(attr("Cash") or "0",C.cost("Ranch",tier+1))
        or attr("Danger") or attr("Training") or U.menu then return end
    local board=pen:FindFirstChild("RanchBoard")
    local lawn=pen:FindFirstChild("Lawn")
    if not board or not lawn or (pos-lawn.Position).Magnitude>=42 then return end
    -- A full pen can precede the treadmill lesson. Resume the main route
    -- even if the player cannot yet afford more slots.
    if guided() then
        capacityAt[tier]=capacityAt[tier] or os.clock()
        if os.clock()-capacityAt[tier]>7 then return end
    end
    return {ranch=true,model=board,pos=board.Position,top=board.Position.Y+board.Size.Y*.5+.65,
        caption="Ranch full • Upgrade at the sign or swap",hintKey="capacity"..tier}
end
-- Visiting the stall completes the final step. Keep its first purchase
-- highlighted for this visit only, without requiring the optional purchase.
local visiting=false
local function resolve(pos)
    local row=steps[attr("Tutorial")]
    local key=row and row[1]
    if U.menu=="Shop" or U.menu=="Trails" then
        local trail=U.menu=="Trails"
        local needs=trail and attr("Trails")==0 or not trail and attr("Drill")<2
        if needs and U.nextBuy and pos.Z>=0 and (row or (trail and visiting)) then
            return {gui=U.nextBuy,shop=true,quiet=true}
        end
        if key=="Trail" and not trail and not N.less(attr("Cash"),C.cost("Trail",1)) then
            local window=U.gui:FindFirstChild("Menu")
            return {gui=window and window:FindFirstChild("TrailsTab",true),shop=true,quiet=true}
        end
        return {quiet=true}
    end
    local ranch=fullRanch(pos)
    if ranch then return ranch end
    if not key or U.menu or (attr("Danger") and key~="Run") then return {quiet=true} end
    local goal
    if key=="Run" and not attr("Danger") then
        -- Recover a lost animal without replaying the completed pickup lesson.
        goal=goals.Pick(pos)
        goal.recovery=true
    elseif key=="Drill" and (pos.Z<=2 or attr("Training") or attr("Carry")) then
        goal={quiet=true}
    else goal=goals[key](pos) end
    local display=goal.step or key
    goal.hintKey="lesson"..display
    goal.caption=(goal.quiet or goal.recovery or display=="Crack" and key~="Crack") and "" or captions[display] or ""
    return goal
end

-- Project the same pushed billboard and size offset used for the deposit.
-- The arrow tip stays above its highest visible row at every camera distance.
local function eggPoint(cam,m,size)
    local marker=m:FindFirstChild("Marker")
    local info=marker and marker:FindFirstChild("Info")
    -- Distant captions can be culled before their egg is out of sight.
    if not info then return end
    local anchor=marker.Position+info.StudsOffsetWorldSpace+cam.CFrame:VectorToWorldSpace(info.StudsOffset)
    local pt,inside=cam:WorldToScreenPoint(anchor)
    if not inside or pt.Z<=0 then return end
    local focal=cam.ViewportSize.Y/(2*math.tan(math.rad(cam.FieldOfView)*.5))
    local h=info.Size.Y.Offset+info.Size.Y.Scale*focal/pt.Z
    local top=info:FindFirstChild("Luck") and 0 or info.Title.Position.Y.Scale
    return pt.X,pt.Y-(.5+info.SizeOffset.Y-top)*h-size*.5-5
end

-- Drives every marker while the guide runs. Goals refresh a few times a second, motion every frame.
local function run()
    local spot,pool,rim,board,arrow=destination()
    local outline=create("Highlight",nil,{Name="GuideOutline",FillColor=violet,OutlineColor=hex("ffffff"),FillTransparency=.82,
        DepthMode=Enum.HighlightDepthMode.Occluded,Enabled=false})
    outline.Parent=workspace
    local goal,nextGoal,current={},0,nil
    local weight,previous=0,nil
    local wasGuided=guided()
    local scrolled,visitedAt,completedAt
    Run.PreRender:Connect(function(dt)
        local now=os.clock()
        -- Allow the stall to open before announcing completion. On small
        -- screens the toast would otherwise cover both store tabs.
        if completedAt and now-completedAt>.35 and not U.menu and U.toast.Text=="" then
            completedAt=nil
            U.message("You're ready!")
        end
        if not wasGuided and not visitedAt and goal.quiet and weight==0 and now<nextGoal then return end
        local root=rootPart()
        if wasGuided and not guided() then
            wasGuided=false
            visitedAt=attr("Trails")==0 and now or nil
            completedAt=now
            nextGoal=0
            F.chime("milestone")
        end
        if visitedAt then
            if U.menu=="Trails" and attr("Trails")==0 then visiting=true
            elseif visiting or now-visitedAt>1 then visiting,visitedAt=false,nil end
        end
        if root and (now>=nextGoal or goal.deposit and not eligible(goal.deposit)) then
            nextGoal=now+((wasGuided or visitedAt or not goal.quiet) and .12 or .4)
            goal=resolve(root.Position)
            U.goal=goal
            U.guideHint(not goal.quiet,goal.progress)
        end
        local calm=U.reduced
        -- World marker.
        local pos=goal.pos
        local visible=root and pos and not goal.quiet and not U.menu
            and (goal.ranch or ((pos-root.Position)*V(1,0,1)).Magnitude>(goal.deposit and C.Range or 7))
        local key=goal.deposit or goal.model or goal.step or attr("Tutorial")
        local changing=previous~=nil and key~=previous
        local show=visible and not changing
        weight=math.clamp(weight+(show and 6 or -9)*dt,0,1)
        if weight==0 then
            previous,current=nil,nil
            outline.Adornee=nil
            outline.Enabled=false
            spot.Parent=nil
            board.Visible=false
        else
            if show then
                local at=goal.at or pos
                local floor=goal.floor or C.floorY(math.min(0,at.Z))+.24
                local target=V(at.X,floor,at.Z)
                if not current then current,previous=target,key end
                current=current:Lerp(target,1-math.exp(-14*dt))
                spot.CFrame=CF(current)
                local host=goal.model or (goal.deposit and F.guideTarget(goal.deposit))
                outline.Adornee=host
                outline.Enabled=host~=nil
                local cam=workspace.CurrentCamera
                local size=math.clamp(cam.ViewportSize.Y*.054,22,44)
                local x,y,inside
                if goal.deposit then
                    x,y=eggPoint(cam,goal.deposit,size)
                    inside=x~=nil
                else
                    local point,onScreen=cam:WorldToScreenPoint(current+V(0,goal.top-floor,0))
                    x,y,inside=point.X,point.Y-size*.5,onScreen
                end
                local width,bottom=U.zoneBounds()
                if width and inside and math.abs(x-gui.AbsoluteSize.X*.5)>width+size*.5 then bottom=nil end
                local minY=math.max(0,(bottom or 0)-game:GetService("GuiService"):GetGuiInset().Y)+size*.5
                board.Visible=inside and y>=minY and y+size*.5<=gui.AbsoluteSize.Y
                    and x>=size*.5 and x<=gui.AbsoluteSize.X-size*.5
                if board.Visible and U.guideObstacles then
                    local center=Vector2.new(x,y)+game:GetService("GuiService"):GetGuiInset()
                    for _,box in U.guideObstacles do
                        if math.abs(center.X-box.point.X)<(size+box.w)*.5
                            and math.abs(center.Y-box.point.Y)<(size+box.h)*.5 then
                            board.Visible=false
                            break
                        end
                    end
                end
                if board.Visible then
                    board.Position=UDim2.fromOffset(x,y)
                    board.Size=UDim2.fromOffset(size,size)
                end
            end
            local pulse=calm and .5 or .5+.5*math.sin(now*4.6)
            local fade=weight*weight*(3-2*weight)
            arrow.ImageTransparency=1-fade
            if arrow:FindFirstChild("TextLabel") then
                arrow.TextLabel.TextTransparency=1-fade
                arrow.TextLabel.TextStrokeTransparency=1-fade
            end
            local radius=(.84+.1*pulse)*(.75+.25*fade)
            pool.Size=UDim2.fromScale(radius,radius)
            pool.BackgroundTransparency=1-fade*(.53+.15*pulse)
            rim.Transparency=1-.93*fade
            outline.FillTransparency=1-fade*(.14+.15*pulse)
            outline.OutlineTransparency=1-fade
            spot.Parent=workspace
        end
        -- HUD marker.
        local target=goal.gui
        local lit=target~=nil and target.Parent~=nil and target:IsDescendantOf(gui.Parent)
            and (not U.menu or goal.shop==true)
        if lit and target==U.nextBuy and U.scroll then
            local scroll=U.scroll
            if scrolled~=target then
                scrolled=target
                scroll.CanvasPosition=Vector2.new(U.buyOffset,0)
            end
            local left=target.AbsolutePosition.X-scroll.AbsolutePosition.X
            lit=left>=0 and left+target.AbsoluteSize.X<=scroll.AbsoluteSize.X+1
        end
        ring.Visible,pointer.Visible=lit,lit
        if not lit then return end
        local side=math.clamp(gui.AbsoluteSize.Y*.12,38,70)
        local compact=goal.shop and math.clamp(target.AbsoluteSize.Y/70,.48,1) or 1
        if goal.shop then side=math.clamp(target.AbsoluteSize.Y*.48,19,36) end
        pointer.Size=UDim2.fromOffset(side,side)
        local size=target.AbsoluteSize
        local at=target.AbsolutePosition-gui.AbsolutePosition+size*.5
        ring.Position=UDim2.fromOffset(at.X,at.Y)
        ring.Size=UDim2.fromOffset(size.X/compact+10,size.Y/compact+10)
        ringScale.Scale=compact*(calm and 1 or 1.02+.025*math.sin(now*5))
        local reach=goal.shop and side*.45+6*compact or side*.58+(calm and 0 or 6*(.5+.5*math.sin(now*5)))
        if goal.side=="right" then
            pointer.Rotation=90
            pointer.Position=UDim2.fromOffset(at.X+size.X*.5+reach,at.Y)
        else
            local above=at.Y-size.Y*.5>96
            pointer.Rotation=above and 0 or 180
            pointer.Position=UDim2.fromOffset(at.X,at.Y+(size.Y*.5+reach)*(above and -1 or 1))
        end
    end)
end

-- Group simultaneous offers and remember each tier even if the balance drops.
local offers={
    {"Drill","Drill",#C.Drills,"Drill upgrade available"},
    {"Trail","Trails",#C.Trails,"Trail available"},
    {"Mill","Mill",#C.Economy,"Treadmill upgrade available"},
    {"Ranch","Ranch",#C.RanchSlots,"Ranch upgrade available"},
}
local seen={}
local function offerUnlocks()
    local root=rootPart()
    if not root or root.Position.Z<=2 or attr("Danger") or attr("Carry") or U.menu
        or attr("Tutorial")<#steps or (guided() and U.goal and not U.goal.quiet) or U.toast.Text~="" then return end
    local cash=attr("Cash") or "0"
    local message
    for _,row in offers do
        local kind,key,limit,label=table.unpack(row)
        local index=attr(key)+1
        if index<=limit and seen[kind]~=index and not N.less(cash,C.cost(kind,index)) then
            if kind=="Trail" and index==1 and (guided() or attr("VisitedTrailShop")) then continue end
            seen[kind]=index
            message=message and "Upgrades available" or label
        end
    end
    if message then U.message(message,3) return true end
end
task.spawn(function()
    while true do
        task.wait(offerUnlocks() and 15 or .5)
    end
end)

if attr("Tutorial")==1 then
    while not rootPart() do task.wait() end
    settle()
end
run()
