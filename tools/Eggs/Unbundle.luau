-- Studio Edit. Opens a file dialog for a Bundle.py file, verifies every checksum, then applies it.
-- Set DRY to only stage the sources in ServerStorage.EggImport.
local DRY=false
local store=game.ServerStorage
local old=store:FindFirstChild("EggImport")
if old then old:Destroy() end
local stage=Instance.new("Folder")
stage.Name="EggImport"
stage.Archivable=false
stage.Parent=store
local function checksum(text)
    local h=7
    for i=1,#text do
        h=(h*31+string.byte(text,i))%1000000007
        if i%400000==0 then task.wait() end
    end
    return h
end
local function resolve(path)
    local parts=path:split(".")
    local name=table.remove(parts)
    local parent=game
    for _,part in parts do parent=assert(parent:FindFirstChild(part),path) end
    return parent:FindFirstChild(name),parent,name
end
task.spawn(function()
    local ok,result=pcall(function()
        local file=assert(game:GetService("StudioService"):PromptImportFileAsync({"json"}),"No file chosen")
        local data=game.HttpService:JSONDecode(file:GetBinaryContents())
        for _,item in data.sources do assert(checksum(item.source)==item.hash,item.path) end
        for name,item in data.eggs do assert(checksum(item.raw)==item.hash,name) end
        local count=0
        for _,item in data.sources do
            local target,parent,name
            if DRY or item.path:sub(1,1)=="@" then
                name,parent=item.path:gsub("@",""),stage
            else
                target,parent,name=resolve(item.path)
            end
            if not target then
                target=Instance.new("ModuleScript")
                target.Name=name
                target.Parent=parent
            end
            if target.Source~=item.source then target.Source=item.source count+=1 end
        end
        if not DRY then
            for name,item in data.eggs do
                local source=game.ReplicatedStorage.Content.BiomeEggs
                local function write(key,value)
                    local v=source:FindFirstChild(key)
                    if not value then if v then v:Destroy() end return end
                    v=v or Instance.new("StringValue")
                    v.Name=key
                    v.Value=value
                    v.Parent=source
                    assert(v.Value==value,key)
                end
                local split=190000
                write(name,item.raw:sub(1,split))
                write(name.."Tail",#item.raw>split and item.raw:sub(split+1) or nil)
                count+=1
                task.wait()
            end
        end
        return count
    end)
    stage:SetAttribute("Result",(ok and "ok " or "error ")..tostring(result))
end)
return "Waiting for the file dialog"
