-- Fills the plaza board from the shared timetable. Nothing is replicated and nothing runs far away.
local R=game.ReplicatedStorage
local Clock=require(R.Content.EventClock)
local hex=Color3.fromHex
local Board={}
local ROWS=8
local rows,face,nextAt={},nil,0
local function make(class,parent,props)
    local v=Instance.new(class)
    for k,x in props do v[k]=x end
    v.Parent=parent
    return v
end
local function text(parent,name,x,y,w,h,align,color,stroke)
    local t=make("TextLabel",parent,{Name=name,BackgroundTransparency=1,Position=UDim2.fromScale(x,y),Size=UDim2.fromScale(w,h),
        Font=Enum.Font.FredokaOne,TextScaled=true,Text="",TextColor3=hex(color),TextXAlignment=align})
    make("UIStroke",t,{Thickness=stroke,Color=hex("150d28")})
    return t
end
local function build(list)
    for i=1,ROWS do
        local f=make("Frame",list,{Name="Row"..i,Position=UDim2.fromScale(0,(i-1)/ROWS),Size=UDim2.fromScale(1,1/ROWS-.012),
            BackgroundColor3=hex("ffffff"),BorderSizePixel=0})
        make("UICorner",f,{CornerRadius=UDim.new(.22,0)})
        local fill=make("UIGradient",f,{})
        local bar=make("Frame",f,{Name="Mark",Position=UDim2.fromScale(.012,.16),Size=UDim2.fromScale(.014,.68),BorderSizePixel=0})
        make("UICorner",bar,{CornerRadius=UDim.new(.5,0)})
        rows[i]={frame=f,fill=fill,bar=bar,
            name=text(f,"Title",.045,.08,.56,.5,Enum.TextXAlignment.Left,"ffffff",2.5),
            detail=text(f,"Detail",.045,.58,.56,.34,Enum.TextXAlignment.Left,"cfc6ea",1.5),
            time=text(f,"Time",.62,.14,.35,.72,Enum.TextXAlignment.Right,"ffffff",2.5)}
        rows[i].time.AutoLocalize=false
    end
end
function Board.init(world)
    task.spawn(function()
        local hub=world:WaitForChild("Hub")
        local model=hub:WaitForChild("Permanent"):WaitForChild("ScheduleBoard")
        while true do
            local part=model:WaitForChild("Face")
            local list=part:WaitForChild("SurfaceGui"):WaitForChild("List")
            table.clear(rows)
            list.Parent.RootLocalizationTable=require(R.HudLocale)
            list:ClearAllChildren()
            build(list)
            face=part
            nextAt=0
            -- The board can stream out and come back as a new copy.
            repeat task.wait(2) until not part:IsDescendantOf(workspace)
            face=nil
        end
    end)
end
local function clock(seconds)
    seconds=math.max(0,math.ceil(seconds))
    return string.format("%d:%02d",seconds//60,seconds%60)
end
function Board.step(now)
    if not face or now<nextAt then return end
    nextAt=now+1
    if (face.Position-workspace.CurrentCamera.CFrame.Position).Magnitude>180 then return end
    local time=workspace:GetServerTimeNow()
    local active=Clock.active(time)
    local list=Clock.upcoming(time,active and ROWS-1 or ROWS)
    if active then table.insert(list,1,active) end
    for i,row in rows do
        local e=list[i]
        row.frame.Visible=e~=nil
        if not e then continue end
        local info=Clock.events[e.id]
        local live=e==active
        local tint=hex(info.color)
        if row.key~=e.id..tostring(live) then
            row.key=e.id..tostring(live)
            row.name.Text=info.name
            row.detail.Text=info.detail
            row.name.TextColor3=tint:Lerp(Color3.new(1,1,1),.35)
            row.bar.BackgroundColor3=tint
            local dark=hex("241a45")
            row.fill.Color=ColorSequence.new(dark:Lerp(tint,live and .62 or .2),dark:Lerp(tint,live and .3 or .02))
        end
        local left=live and e.ends-time or e.starts-time
        row.time.Text=live and "LIVE  "..clock(left) or left<600 and clock(left)
            or DateTime.fromUnixTimestamp(math.floor(e.starts)):FormatLocalTime("LT","en-us")
        row.time.TextColor3=live and hex("fff07a") or left<60 and hex("ffb14a") or hex("ffffff")
    end
end
return Board
