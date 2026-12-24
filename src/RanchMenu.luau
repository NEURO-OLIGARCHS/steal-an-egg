-- Ranch inventory. All actions use the server's original array indices, even in a sorted view.
local R=game.ReplicatedStorage
local TS=game:GetService("TweenService")
local Http=game:GetService("HttpService")
local player=game.Players.LocalPlayer
local signal=R:WaitForChild("ExpeditionSignal")
local C,N=require(R.Balance),require(R.Amount)
local Models=require(R.Content.Models)
local Portraits=require(R.RanchPortraits)
local UI,Motion,Icons=require(R.StudUI),require(R.StudMotion),require(R.CheckUIIcons)
local Kit=require(R.UiKit)
local hex,px,V=Color3.fromHex,UDim2.fromOffset,Vector2.new
local white,ink=hex("ffffff"),hex("070b19")
local Menu={}
Menu.__index=Menu

-- Scoped to this window. Leave source strings intact for automatic translation in other locales.
local russian={
    Ranch="Ранчо",["Ranch income"]="Доход ранчо",["Other animals"]="Другие питомцы",
    ["Equip Best"]="Экипировать лучших",Equip="Экипировать",Unequip="Снять",Sell="Продать",
    Income="Доход",Size="Размер",Mutation="Мутация",None="Нет",Cancel="Отмена",
    ["Sell this animal?"]="Продать питомца?",["Quick sell?"]="Быстрая продажа?",
    ["Common to Rare only. Locked, large, event, mutated and held animals are safe."]="До редких включительно. Под защитой питомцы с замком, крупные, событийные, с мутациями и в руках.",
    ["Choose a resident to replace"]="Выберите, кого заменить",["Place manually"]="Разместить вручную",
    ["No matches"]="Нет совпадений",["Your pack is empty"]="Рюкзак пуст",
    ["Equip an animal to start earning"]="Разместите питомца для заработка",
    ["Rescue an animal to get started"]="Спасите первого питомца",
    ["By slot"]="По месту",["By income"]="По доходу",["All pets"]="Все",["Special pets"]="Особые",
    ["In hand"]="В руках",Protected="Защищён",["Pack full"]="Рюкзак полон",Swap="Заменить",
    Common="Обычный",Uncommon="Необычный",Rare="Редкий",Epic="Эпический",Legendary="Легендарный",
    Mythical="Мифический",Divine="Божественный",Celestial="Небесный",Secret="Секретный",Exotic="Экзотический",
    Singularity="Сингулярность",Sakura="Сакура",Ethereal="Эфирный",Absolute="Абсолютный",Prismatic="Призматический",
    Small="Маленький",Normal="Обычный",Big="Большой",Large="Крупный",Huge="Огромный",Giant="Гигантский",
    Titanic="Титанический",["Extra Giant"]="Сверхгигантский",Golden="Золотой",Crystal="Кристальный",
    Rainbow="Радужный",Frozen="Ледяной",Infernal="Адский",Shadow="Теневой",
    Chickpea="Горошек",["Moss Bunny"]="Моховой кролик",["Mini Rex"]="Мини-рекс",Fennec="Фенек",
    ["Sand Wyrm"]="Песчаный змей",["Sun Lion"]="Солнечный лев",["Ice Puffin"]="Ледяной тупик",
    ["Aurora Wolf"]="Полярный волк",["Frost Drake"]="Морозный дракон",["Emerald Stag"]="Изумрудный олень",
    ["Nova Owl"]="Звёздная сова",["Cloud Sheep"]="Облачная овечка",["Dune Hyena"]="Гиена дюн",["Snow Panda"]="Снежная панда",
    Dewdrop="Росинка",Emberjaw="Углезуб",Pompom="Помпон",Grumble="Ворчун",Pillowbun="Зайка-подушка",
    Buttonberry="Ягодка",Moonpurr="Лунный мурлыка",["Void Drake"]="Дракон пустоты",Ticktock="Тик-так",Servo="Серво",
    Wishwing="Крыло желаний",Orione="Орион",Eclipse="Затмение",Sandsnoot="Песконос",Duskstinger="Сумрачное жало",
    Puffrost="Иней",Yetiny="Крошка-йети",Aureon="Ауреон",Lumane="Светлогрив",Bytebit="Байтик",Voltail="Вольтохвост",
    Coinpurr="Монетный кот",Crownstripe="Тигр в короне",Wickwing="Огонёк",Veiltail="Вуалехвост",
    ["Void Warden"]="Страж пустоты",["Brine Hex"]="Морской чародей",["Canopy Mask"]="Лесная маска",
    Sunscale="Солнцечешуй",Vineclaw="Лианокоготь",Pinecrest="Хвойный хохолок",Sporechick="Грибной птенец",
    Jellyblink="Желейка",Sugarwing="Сахарокрыл",Bramblefang="Шипоклык",Snowplush="Снежный плюш",
    Buttonbeak="Клювик",Patchstripe="Лоскутик",Starstitch="Звёздный стежок",Visorclaw="Стальной коготь",
    ["Rivet Rex"]="Железный рекс",Kilnheart="Сердце печи",Pressmaster="Мастер пресса",["Sundial Fawn"]="Солнечный оленёнок",
    ["Nimbus Runner"]="Облачный бегун",["Cloud Lark"]="Небесный жаворонок",Twinfin="Двуплавник",
    ["Sandglass Fox"]="Песочная лиса",Sunback="Солнцеспин",["Ochre King"]="Король саванны",["Acacia Quill"]="Шип акации",
    Rimehound="Ледяной пёс",Frosttusk="Морозный бивень",["Glacier Penguin"]="Полярный пингвин",Frostling="Морозик",
    ["Atrium Colt"]="Жеребёнок атриума",Laurelfawn="Лавровый оленёнок",["Alabaster Ox"]="Алебастровый бык",
    ["Atrium Warden"]="Страж атриума",Voltbreaker="Громобой",["Pulse Relay"]="Импульс",Hexshell="Шестигранник",
    ["Spline Drake"]="Цифровой дракон",["Topaz Prince"]="Топазовый принц",Mintcrest="Мятный хохолок",
    ["Gilt Antler"]="Златорог",["Obsidian Rex"]="Обсидиановый рекс",Fluffkit="Пушистик",Mossbun="Моховой зайка",
    Capcub="Грибочек",Gigglehorn="Весёлый рожок",Stitchpaw="Лапка",Yarnbear="Вязаный мишка",Hexkit="Котёнок-маг",
    Gloomhorn="Сумрачный рог",Cogpup="Мехащенок",Pistonhog="Поршневой кабан",Cometpup="Щенок-комета",
    Halolynx="Сияющая рысь",Dunecub="Малыш дюн",Sunmane="Солнечная грива",Snowkit="Снежок",Glacibear="Ледяной мишка",
    Laurelpup="Лавровый щенок",Marblehorn="Мраморный рог",Glitchpup="Глитч",Pixelynx="Пиксельная рысь",
    Coincub="Монетка",Gemhorn="Самоцветный рог",
}
local translations=Instance.new("LocalizationTable")
translations.Name="RanchRussian"
translations.SourceLocaleId="en-us"
for source,value in russian do translations:SetEntryValue("",source,"","ru",value) end

-- Each tier has its own foil and enamel. Rank is independent of the seven physical size bands.
local palettes={
    Common={"efffd8","a8decd","6ba4bc","47689d"},
    Uncommon={"eeff38","94f634","17de80","00838e"},
    Rare={"35fff2","33caff","3674ff","453bd9"},
    Epic={"ff84fc","d240fe","803fff","4c1aa2"},
    Legendary={"fff690","ffda21","ff9620","ef4b13"},
    Mythical={"ffba55","ff569b","ee1a94","9415e3"},
    Divine={"ffe255","ff7032","fd1838","920051"},
    Celestial={"a8fdff","408cff","7551ff","25177d"},
    Secret={"f600ce","912cec","391165","10082c"},
    Exotic={"ff3b76","ff8535","ffed43","ff4411"},
    Singularity={"32135e","6450ff","20d3ff","8d37fe","160738"},
    Sakura={"fff6c9","ffbce3","ff65a8","bb49ee"},
    Ethereal={"b7fff2","42fbe6","50acff","d189fe"},
    Absolute={"fffdea","ffe886","ffaf29","fff1b0","e57312"},
    Prismatic={"ff4950","ff932e","ffe439","31ec7d","27cbff","825aff","fa45fc"},
}
local styles={}
for rank,name in C.Tiers do
    local shades={}
    for _,v in palettes[name] do table.insert(shades,hex(v)) end
    local tint=hex(C.Colors[rank])
    local foil=UI.seq(shades[#shades],tint,white,shades[1],tint,shades[#shades])
    styles[rank]={face=UI.seq(unpack(shades)),rim=foil,tint=tint}
end

local function attr(key) return player:GetAttribute(key) end
local function rate(amount)
    local ru=game.LocalizationService.RobloxLocaleId:sub(1,2)=="ru"
    local digits=N.fmt(amount)
    return "$"..(ru and digits:gsub("%.",",").."/с" or digits.."/s")
end
local function box(parent,name,x,y,w,h,color,radius,z)
    local f=UI.new("Frame",{Name=name,Position=px(x,y),Size=px(w,h),BorderSizePixel=0,
        BackgroundColor3=color or white,BackgroundTransparency=color and 0 or 1,ZIndex=z or 1},parent)
    if radius then UI.Corner(f,radius) end
    return f
end
local function caption(parent,name,text,x,y,w,h,max,color,numeric)
    local t=UI.Text(parent,text,{Name=name,Position=px(x,y),AnchorPoint=Vector2.zero,Size=px(w,h),
        Max=max,Color=color,Stroke=ink,Thickness=math.clamp(max*.092,2,3.8)})
    t.AutoLocalize=not numeric
    return t
end
local function picture(parent,id,x,y,size,z)
    return UI.Image(parent,id,{Position=px(x,y),Size=px(size,size),ZIndex=z or 5})
end
local coin=Icons.Get("Currency/Coin/Golden Coin 1st Outline")
local paw=Icons.Get("Main/Paw/Paw 1st Outline")
local lock=Icons.Get("Item/Lock/Lock 1st Outline")
local function action(parent,name,text,theme,x,y,w,h,font,callback)
    local b=UI.Button(parent,{Name=name,Text=text,Theme=theme,Style="Chunky",Size=V(w,h),Position=px(x+w/2,y+h/2),
        TextSize=font,TextHeight=.72,TextThickness=math.min(3.6,font*.105),ZIndex=12})
    local radius=math.floor(h*.24)
    b.UICorner.CornerRadius=UDim.new(0,radius)
    b.Face.UICorner.CornerRadius=UDim.new(0,radius-2)
    for _,v in b.Face:GetChildren() do
        if v:IsA("Frame") and v:FindFirstChild("UICorner") then v.UICorner.CornerRadius=UDim.new(0,radius-4) end
    end
    b.Biseau.UICorner.CornerRadius=UDim.new(0,6)
    UI.Stroke(b,b.BackgroundColor3,2)
    Motion.BindButton(b,1.035,nil,callback)
    return b
end
local function iconButton(parent,name,id,x,y,size,callback)
    local b=UI.new("ImageButton",{Name=name,Image=id,Size=px(size,size),Position=px(x,y),
        AnchorPoint=V(.5,.5),BackgroundTransparency=1,ZIndex=13},parent)
    Motion.BindButton(b,1.1,nil,callback)
    return b
end
local function loop(obj,seconds,changes,continuous)
    local ease=continuous and Enum.EasingStyle.Linear or Enum.EasingStyle.Sine
    TS:Create(obj,TweenInfo.new(seconds,ease,Enum.EasingDirection.InOut,-1,not continuous),changes):Play()
end
local spectrum=UI.seq(hex("ff3768"),hex("ff9320"),hex("ffeb16"),hex("24f489"),hex("359aff"),hex("eb56ff"))
local function rainbow(view,animate)
    local g=UI.Gradient(view,spectrum,42)
    if animate then loop(g,7,{Rotation=402},true) end
end
local function jewel(parent,style,w,h,r,hero,animated)
    local rim=box(parent,"Foil",0,0,w,h,white,r)
    local edge=UI.Gradient(rim,style.rim,32)
    UI.Stroke(rim,ink,hero and 5 or 3)
    local d=hero and 9 or 5
    local face=box(rim,"Enamel",d,d,w-d*2,h-d*2,white,r-d)
    local fill=UI.Gradient(face,style.face,62)
    if hero then UI.Stroke(face,white,3,.32) end
    if animated then
        loop(edge,8,{Rotation=392},true)
        loop(fill,3.6,{Rotation=100,Offset=V(.06,-.07)})
    end
    return face
end

-- Frame visible geometry in camera space. Ignore invisible roots and placement bounds.
local function preview(parent,a,x,y,w,h,hero)
    local view=UI.new("ViewportFrame",{Name="Animal",BackgroundTransparency=1,Position=px(x,y),Size=px(w,h),
        Ambient=hex("b2afcb"),LightColor=hex("fff4dc"),LightDirection=Vector3.new(-.6,-1,-.8),ZIndex=4},parent)
    task.defer(function()
        if not view.Parent then return end
        local model=Models.clone(C.Animals[a[1]][1],true,a[2])
        -- World meshes can still be releasing their budget just after a teleport.
        if hero and model:FindFirstChild("Bounds") then
            for attempt=1,3 do
                if model:FindFirstChild("Sculpt") or not view.Parent then break end
                task.wait(.25*attempt)
                if view.Parent then Models.attach(model) end
            end
        end
        if not view.Parent then model:Destroy() return end
        model:PivotTo(CFrame.Angles(.14,-.38,0))
        local lo,hi=Vector3.one*math.huge,-Vector3.one*math.huge
        for _,part in model:GetDescendants() do
            if not part:IsA("BasePart") or part.Transparency>=1 then continue end
            if a[2]>1 then Models.finish(part,a[2]) end
            local cf,s=part.CFrame,part.Size/2
            local extent=cf.RightVector:Abs()*s.X+cf.UpVector:Abs()*s.Y+cf.LookVector:Abs()*s.Z
            lo,hi=lo:Min(cf.Position-extent),hi:Max(cf.Position+extent)
        end
        if lo.X==math.huge then
            model:Destroy()
            caption(view,"Fallback",C.Animals[a[1]][2],0,0,w,h,22)
            return
        end
        local size,center=hi-lo,(lo+hi)*.5
        local span=math.max(size.X*h/w,size.Y)
        local distance=span*(hero and 1.76 or 1.47)+size.Z*.2
        local camera=UI.new("Camera",{FieldOfView=28,CFrame=CFrame.new(center+Vector3.zAxis*distance)},view)
        model.Parent=view
        view.CurrentCamera=camera
    end)
    return view
end


function Menu:confirm(item,total,count)
    local shade=UI.new("TextButton",{Name="Confirmation",Text="",Active=true,AutoButtonColor=false,
        BackgroundColor3=ink,BackgroundTransparency=.32,BorderSizePixel=0,Size=UDim2.fromScale(1,1),ZIndex=60},self.overlay)
    shade.RootLocalizationTable=translations
    local dialog=box(shade,"Dialog",0,0,620,322,hex("1c2234"),28,2)
    dialog.AnchorPoint=V(.5,.5)
    dialog.Position=UDim2.fromScale(.5,.5)
    UI.new("UIScale",{Scale=math.min(1,self.size.X/680,self.size.Y/364)},dialog)
    UI.Stroke(dialog,ink,5)
    caption(dialog,"Question",item and "Sell this animal?" or "Quick sell?",18,19,584,48,38,hex("ffcc50"))
    if item then
        caption(dialog,"NameLabel",C.Animals[item.a[1]][2],35,83,550,48,36)
    else
        local info=caption(dialog,"Safety","Common to Rare only. Locked, large, event, mutated and held animals are safe.",22,72,576,77,23)
        info.TextWrapped=true
    end
    caption(dialog,"Price",(count and count.."   →   " or "").."+$"..N.fmt(total),30,152,560,54,42,hex("a2ff54"),true)
    local function cancel() shade:Destroy() end
    shade.Activated:Connect(cancel)
    action(dialog,"Cancel","Cancel","blue",22,226,276,74,32,cancel)
    local revision=self.revision
    action(dialog,"Confirm","Sell","red",321,226,276,74,32,function()
        if not shade.Parent then return end
        cancel()
        if revision~=attr("Revision") then return end
        if not item then signal:FireServer("Bulk",0,revision) return end
        local event=item.owned and "SellResident" or attr("Selected")==item.index and "Trade" or "Sell"
        signal:FireServer(event,item.index,revision)
    end)
end

function Menu:equip(item)
    if item.owned then
        if self.bagCount>=C.BagLimit then
            if attr("Selected")>0 then signal:FireServer("Swap",item.index,self.revision) end
        else
            signal:FireServer("Remove",item.index,self.revision)
        end
    elseif self.ownedCount>=self.capacity then
        self.swapping=not self.swapping
        self.divider.Text=self.swapping and "Choose a resident to replace" or "Other animals"
        self.divider.TextColor3=hex(self.swapping and "ffe652" or "32f5ff")
        self:card(item)
    else
        signal:FireServer("Equip",item.index,self.revision)
    end
end

function Menu:card(item)
    local hero=self.hero
    hero:ClearAllChildren()
    local wide=self.portrait
    local w,h=hero.Size.X.Offset,hero.Size.Y.Offset
    local a=item and item.a
    local spec=a and C.Animals[a[1]]
    local rank=spec and spec[4] or 3
    local style=styles[rank]
    local depth=box(hero,"Spine",-6,9,w+4,h,hex("17102f"),40)
    UI.Stroke(depth,ink,4)
    for i=1,5 do
        local glow=UI.Stroke(box(hero,"Aura",0,0,w,h,nil,38),white,i*5,.84)
        UI.Gradient(glow,style.face,62)
    end
    jewel(hero,style,w,h,38,true,not self.ui.reduced)
    local cx=wide and 220 or w*.5
    local cy=wide and 258 or 228
    local sun=UI.Sunburst(hero,411,{Position=px(cx,cy),Transparency=.59,ZIndex=2})
    if not self.ui.reduced then loop(sun,38,{Rotation=360},true) end
    for _,spot in {{.16,-91,64},{.85,-61,47},{.83,75,81},{.13,112,30}} do
        local star=picture(hero,"rbxassetid://14960943986",spot[1]*440,cy+spot[2],spot[3],3)
        star.ImageTransparency=.47
    end
    if not a then
        picture(hero,paw,cx,cy,176)
        caption(hero,"Empty","Rescue an animal to get started",wide and 445 or 30,wide and 157 or 405,w-(wide and 480 or 60),134,38)
        return
    end
    local locked=a[4]
    iconButton(hero,"Lock",locked and lock or Icons.Get("Item/Lock/Unlock 1st Outline"),50,51,53,function()
        signal:FireServer(item.owned and "LockResident" or "Lock",item.index,self.revision)
    end)
    caption(hero,"AnimalName",spec[2],81,24,328,53,35)
    local rarity=box(hero,"Rarity",97,82,242,42,hex("190e29"),23,6)
    rarity.BackgroundTransparency=.24
    UI.Stroke(rarity,style.tint,2)
    Kit.rarity(caption(rarity,"Tier",C.Tiers[rank],7,0,228,41,26),rank)
    local modelH=wide and 262 or 252
    local shadow=box(hero,"Shadow",89,modelH+89,263,38,hex("270d3d"),25,3)
    shadow.BackgroundTransparency=.76
    local model=preview(hero,a,22,121,396,modelH,true)
    if a[2]==5 then rainbow(model,not self.ui.reduced) end
    local sx,sy,sw=wide and 444 or 20,wide and 22 or 382,wide and w-465 or w-40
    local stats=box(hero,"Traits",sx,sy,sw,wide and 289 or 200,hex("10142f"),24,6)
    stats.BackgroundTransparency=.39
    UI.Stroke(stats,white,2,.77)
    local values={
        {"Income",rate(item.rate),hex("ffe344"),coin},
        {"Mutation",a[2]==1 and "None" or C.Mutations[a[2]][1],hex(C.Mutations[a[2]][3]),R.Library.Icons:GetAttribute("Shiny")},
        {"Size",C.Sizes[a[3] or 2][1],white,R.Library.Icons:GetAttribute("Upgrade")},
    }
    local step=wide and 76 or 49
    for i,row in values do
        local y=4+(i-1)*step
        if i>1 then box(stats,"Rule",16,y,sw-32,2,white).BackgroundTransparency=.82 end
        picture(stats,row[4],30,y+step/2,36)
        local key=caption(stats,"Label",row[1],54,y+4,114,step-8,wide and 27 or 22)
        key.TextXAlignment=Enum.TextXAlignment.Left
        local val=caption(stats,row[1],row[2],179,y+3,sw-194,step-6,i==1 and 31 or 25,row[3],i==1)
        val.TextXAlignment=Enum.TextXAlignment.Right
    end
    local bottom=step*3+6
    if item.owned then
        box(stats,"Rule",16,bottom,sw-32,2,white).BackgroundTransparency=.82
        picture(stats,paw,sw/2-91,bottom+22,35)
        caption(stats,"Placed","Ranch",sw/2-62,bottom+1,158,40,25,hex("c8ff6a"))
    else
        local manual=UI.new("TextButton",{Name="Manual",Text="",AutoButtonColor=false,Size=px(sw-24,wide and 50 or 39),
            Position=px(sw/2,bottom+(wide and 27 or 20)),AnchorPoint=V(.5,.5),BackgroundColor3=hex("206dc2"),ZIndex=8},stats)
        UI.Corner(manual,14)
        UI.Stroke(manual,hex("0d2248"),2)
        caption(manual,"Label",attr("Selected")==item.index and "In hand" or "Place manually",4,0,sw-32,wide and 50 or 39,24)
        Motion.BindButton(manual,1.02,nil,function()
            signal:FireServer("Select",item.index)
            self.ui.close()
        end)
    end
    local bw=math.floor(sw*.56)
    local cmd=self.swapping and "Cancel" or item.owned and "Unequip" or "Equip"
    local theme=self.swapping and "blue" or item.owned and "red" or "green"
    if item.owned and self.bagCount>=C.BagLimit then
        cmd=self.selected>0 and "Swap" or "Pack full"
        theme=self.selected>0 and "blue" or "gray"
    end
    action(hero,"Equip",cmd,theme,sx,h-97,bw,77,30,function() self:equip(item) end)
    action(hero,"Sell",locked and "Protected" or "Sell",locked and "gray" or "red",sx+bw+11,h-97,sw-bw-11,77,29,function()
        if not locked then self:confirm(item,N.scale(item.rate,3)) end
    end)
end

function Menu:choose(item)
    if self.swapping and item.owned then
        signal:FireServer("Equip",self.selection.index,self.revision,item.index)
        return
    end
    self.swapping=false
    self.divider.Text="Other animals"
    self.divider.TextColor3=hex("32f5ff")
    if self.selection then self.selection.outline.Enabled=false end
    self.selection=item
    if item then item.outline.Enabled=true end
    self:card(item)
end

function Menu:tile(parent,item,x,y,size)
    local a=item.a
    local rank=C.Animals[a[1]][4]
    local b=UI.new("ImageButton",{Name=(item.owned and "Resident" or "Pet")..item.index,
        Position=px(x+size/2,y+size/2),AnchorPoint=V(.5,.5),Size=px(size,size),
        Image="",AutoButtonColor=false,BackgroundTransparency=1,ZIndex=3},parent)
    Motion.BindButton(b,1.035,nil,function() self:choose(item) end)
    UI.Corner(b,17)
    local face=jewel(b,styles[rank],size,size,17,false)
    UI.Sunburst(face,size-8,{Transparency=.73,ZIndex=1})
    item.outline=UI.Stroke(b,white,4)
    item.outline.Enabled=false
    item.button=b
    if a[4] then picture(b,lock,18,19,34,8) end
    if a[2]>1 then
        local ribbon=box(b,"Ribbon",size-74,14,76,21,hex(C.Mutations[a[2]][3]),6,7)
        ribbon.Rotation=34
        UI.Stroke(ribbon,ink,2)
        caption(ribbon,"Variant",C.Mutations[a[2]][1],2,0,72,21,14)
    end
    local placed=item.owned
    local labelH=size>132 and 39 or 29
    local value=caption(b,"Rate",rate(item.rate),4,size-labelH-5,size-(placed and 30 or 8),labelH,labelH-6,hex(placed and "ffffff" or "bcff66"),true)
    value.UIStroke.Thickness=3
    if placed then
        local badge=box(b,"Equipped",size-29,size-29,33,33,hex("52f32d"),10,7)
        UI.Stroke(badge,hex("065617"),2)
        picture(badge,Icons.Get("Main/Paw/Paw White"),16,16,26)
    end
    item.show=function()
        local view=self.portraits:attach(b,C.Animals[a[1]][1],a[2],function()
            return preview(b,a,2,0,size-4,size-12,false)
        end)
        if a[2]==5 then rainbow(view,false) end
        return view
    end
    if placed then item.show() end
end


local function listOf(owned,sorted,filter)
    local result={}
    for i,a in Http:JSONDecode(attr(owned and "Owned" or "Bag") or "[]") do
        if not filter or a[2]>1 or a[4] or C.Animals[a[1]][4]>=4 then
            table.insert(result,{a=a,index=i,rate=C.rate(a),owned=owned})
        end
    end
    if sorted then
        table.sort(result,function(x,y)
            if x.rate==y.rate then return x.index<y.index end
            return N.less(y.rate,x.rate)
        end)
    end
    return result
end

function Menu:updateIncome()
    if self.income then self.income.Text=rate(attr("Income") or "0") end
end

function Menu:refresh(force)
    local size=self.ui.gui.AbsoluteSize
    if not force and self.size==size and self.revision==attr("Revision") and self.selected==attr("Selected")
        and self.owned==attr("Owned") and self.bag==attr("Bag") and self.capacity==C.RanchSlots[attr("Ranch")] then return end
    local previous=self.selection
    local scroll=self.scroll and self.scroll.CanvasPosition.Y or 0
    self.selection=nil
    self.swapping=false
    self.selected=attr("Selected")
    self.revision=attr("Revision")
    self.owned,self.bag=attr("Owned"),attr("Bag")
    self.size=size
    self.portrait=size.X/size.Y<1.17
    local wide=self.portrait
    local width=wide and 1030 or 1510
    local ph=wide and math.clamp(math.floor((width+48)*size.Y/size.X)-580,656,1280) or 642
    local height=wide and ph+580 or 760
    local factor=math.min(size.X/(width+48),size.Y/height)
    self.overlay:ClearAllChildren()
    local root=box(self.overlay,"RanchMenu",0,0,width,height)
    root.RootLocalizationTable=translations
    root.AnchorPoint=V(.5,.5)
    root.Position=UDim2.fromScale(.5,.5)
    local scale=UI.new("UIScale",{Name="WindowScale",Scale=factor},root)
    if not self.ui.reduced and not self.scroll then
        scale.Scale=factor*.9
        TS:Create(scale,TweenInfo.new(.24,Enum.EasingStyle.Back),{Scale=factor}):Play()
    end
    local back=box(root,"Backing",27,64,974,ph,hex("101420"),32)
    back.Rotation=-2.6
    UI.Stroke(back,ink,3)
    local panel=box(root,"Roster",30,56,970,ph,hex("1c202e"),30,3)
    UI.Stroke(panel,ink,4)
    local title=caption(panel,"Title","Ranch",33,-29,370,56,44,hex("31dfff"))
    title.TextXAlignment=Enum.TextXAlignment.Left
    UI.Gradient(title,UI.seq(white,hex("41adff")),90)
    local close=action(panel,"Close","X","close",910,-39,78,80,54,self.ui.close)
    close.Rotation=9
    local toolbar=box(panel,"Options",513,-27,374,56,hex("121622"),19,10)
    UI.Stroke(toolbar,ink,3)
    local function tool(name,x,w,text,active,cb)
        local b=UI.new("TextButton",{Name=name,Text="",BackgroundColor3=hex(active and "24568e" or "222a40"),
            AnchorPoint=V(.5,.5),Position=px(x+w/2,28),Size=px(w,45)},toolbar)
        UI.Corner(b,14)
        caption(b,"Label",text,6,0,w-12,45,22,hex(active and "80ffff" or "ffffff"))
        Motion.BindButton(b,1.03,nil,cb)
    end
    tool("Sort",6,179,self.sorted and "By income" or "By slot",self.sorted,function()
        self.sorted=not self.sorted
        self.scroll.CanvasPosition=Vector2.zero
        self:refresh(true)
    end)
    tool("Filter",190,178,self.filter and "Special pets" or "All pets",self.filter,function()
        self.filter=not self.filter
        self.scroll.CanvasPosition=Vector2.zero
        self:refresh(true)
    end)
    box(panel,"IncomeRule",44,66,878,2,ink).BackgroundTransparency=.62
    picture(panel,coin,257,66,48)
    local incomeTitle=caption(panel,"IncomeLabel","Ranch income",289,42,255,48,30,hex("ffd23c"))
    incomeTitle.TextXAlignment=Enum.TextXAlignment.Right
    self.income=caption(panel,"Total","",556,39,312,51,35,hex("ffe342"),true)
    self.income.TextXAlignment=Enum.TextXAlignment.Left
    self:updateIncome()
    self.hero=box(root,"AnimalCard",wide and 58 or 1047,wide and ph+135 or 31,wide and 914 or 440,wide and 410 or 694,nil,nil,4)
    self.hero.Rotation=wide and 1 or 2.4

    local owned=listOf(true,self.sorted,false)
    local bag=listOf(false,self.sorted,self.filter)
    local raw=Http:JSONDecode(self.bag or "[]")
    self.bagCount,self.ownedCount=#raw,#owned
    self.capacity=C.RanchSlots[attr("Ranch")]
    local columns=wide and 5 or 7
    local rows=math.max(1,math.ceil(#owned/columns))
    local topSize=wide and math.min(169,math.floor((ph-340)/rows)-15) or rows>1 and 107 or 122
    topSize=math.max(topSize,92)
    local stride=topSize+15
    local dividerY=wide and 130+rows*stride or rows>1 and 356 or 278
    for i,item in owned do
        local row=math.floor((i-1)/columns)
        local count=math.min(columns,#owned-row*columns)
        self:tile(panel,item,(970-count*stride+15)/2+(i-1)%columns*stride,108+row*stride,topSize)
    end
    if #owned==0 then
        picture(panel,paw,485,148,74)
        caption(panel,"EmptyRanch","Equip an animal to start earning",45,192,880,41,26,hex("c8d7f0"))
    end
    box(panel,"DividerRule",41,dividerY,891,2,ink).BackgroundTransparency=.57
    self.divider=caption(panel,"Divider","Other animals",68,dividerY-21,834,42,26,hex("32f5ff"))
    local gridH=ph-dividerY-69
    local colStep,rowStep=wide and 189 or 137,wide and 190 or 140
    local grid=UI.new("ScrollingFrame",{Name="Pack",Position=px(3,dividerY+26),Size=px(964,gridH),BorderSizePixel=0,
        ScrollBarThickness=6,ScrollBarImageColor3=hex("55dfff"),BackgroundTransparency=1,ScrollingDirection=Enum.ScrollingDirection.Y,
        CanvasSize=px(0,math.ceil(#bag/columns)*rowStep+12),ClipsDescendants=true,ZIndex=4},panel)
    self.scroll=grid
    for i,item in bag do
        self:tile(grid,item,11+(i-1)%columns*colStep,9+math.floor((i-1)/columns)*rowStep,colStep-17)
    end
    if #bag==0 then
        caption(grid,"EmptyPack",self.filter and "No matches" or "Your pack is empty",28,34,901,64,30,hex("aab6d3"))
    end
    -- Release offscreen previews. Absolute positions already include WindowScale.
    local function visibleRows()
        if not grid.Parent then return end
        local start=grid.AbsolutePosition.Y
        local finish=start+grid.AbsoluteSize.Y
        for _,item in bag do
            local b=item.button
            local y=b.AbsolutePosition.Y
            if y+b.AbsoluteSize.Y>=start and y<=finish then
                if not item.view then item.view=item.show() end
            elseif item.view then
                item.view:Destroy()
                item.view=nil
            end
        end
    end
    grid:GetPropertyChangedSignal("CanvasPosition"):Connect(visibleRows)
    grid:GetPropertyChangedSignal("AbsoluteSize"):Connect(visibleRows)
    grid.CanvasPosition=V(0,scroll)
    task.defer(visibleRows)
    action(panel,"Best","Equip Best","green",22,ph-39,303,83,32,function()
        signal:FireServer("Best",0,self.revision)
    end)
    local foot=box(panel,"Capacity",546,ph-29,406,64,hex("131725"),18,14)
    UI.Stroke(foot,ink,3)
    picture(foot,paw,39,32,49)
    caption(foot,"RanchCount",#owned.." / "..self.capacity,72,5,109,54,30,white,true)
    box(foot,"Line",197,10,2,44,white).BackgroundTransparency=.85
    picture(foot,Icons.Get("Item/Box/Box 1st Outline"),237,32,50)
    caption(foot,"BagCount",#raw.." / "..C.BagLimit,266,5,128,54,30,white,true)
    local bulk=box(panel,"QuickSell",393,ph-29,86,64,hex("131725"),18,14)
    UI.Stroke(bulk,ink,3)
    local total,count="0",0
    for i,a in raw do
        if i~=self.selected and C.bulkSafe(a) then
            total=N.add(total,N.scale(C.rate(a),3))
            count+=1
        end
    end
    local trash=iconButton(bulk,"Trash",Icons.Get("Main/Trash Can/Trash Can 1st Outline"),43,32,51,function()
        if count>0 and not self.filter then self:confirm(nil,total,count) end
    end)
    if count==0 or self.filter then trash.ImageTransparency=.62 end
    local chosen
    if previous then
        for _,items in {owned,bag} do
            for _,item in items do
                local a,b=item.a,previous.a
                if a[1]==b[1] and a[2]==b[2] and a[3]==b[3] and a[5]==b[5] then
                    if item.index==previous.index and item.owned==previous.owned then chosen=item break end
                    chosen=chosen or item
                end
            end
        end
    end
    self:choose(chosen or self.packFirst and bag[1] or owned[1] or bag[1])
end

function Menu:destroy()
    self.portraits:destroy()
    if self.blur then self.blur:Destroy() end
end
function Menu.open(overlay,ui,packFirst)
    local self=setmetatable({overlay=overlay,ui=ui,packFirst=packFirst,sorted=true,portraits=Portraits.new()},Menu)
    if not ui.reduced then
        self.blur=UI.new("BlurEffect",{Name="RanchFocus",Size=0},game.Lighting)
        TS:Create(self.blur,TweenInfo.new(.18),{Size=18}):Play()
    end
    self:refresh()
    return self
end
return Menu
