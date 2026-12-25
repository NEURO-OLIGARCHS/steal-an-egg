-- Studio Edit. Opens a file dialog for a tools/Sync.py bundle. The outcome lands in ServerStorage's SyncResult attribute.
local store=game.ServerStorage
store:SetAttribute("SyncResult","waiting")
local function checksum(text)
    local h=7
    for i=1,#text do
        h=(h*31+string.byte(text,i))%1000000007
        if i%600000==0 then task.wait() end
    end
    return h
end
task.spawn(function()
    local ok,result=pcall(function()
        local file=assert(game:GetService("StudioService"):PromptImportFileAsync({"json"}),"No file chosen")
        local data=game.HttpService:JSONDecode(file:GetBinaryContents())
        local broken={}
        for _,item in data.sources do
            assert(checksum(item.source)==item.hash,item.path)
            local fn,err=loadstring(item.source,item.path)
            if not fn then table.insert(broken,err) end
        end
        assert(#broken==0,table.concat(broken,"\n"))
        local count,made=0,0
        for _,item in data.sources do
            local parts=item.path:split(".")
            local name=table.remove(parts)
            local parent=game
            for _,part in parts do
                local child=parent:FindFirstChild(part)
                if not child then
                    child=Instance.new("Folder")
                    child.Name=part
                    child.Parent=parent
                end
                parent=child
            end
            local script=parent:FindFirstChild(name)
            if script and not script:IsA("LuaSourceContainer") then
                -- A plain folder becomes the module that owns its children.
                local module=Instance.new(item.class)
                module.Name=name
                for _,child in script:GetChildren() do child.Parent=module end
                script:Destroy()
                module.Parent=parent
                script=module
            end
            if not script then
                script=Instance.new(item.class)
                script.Name=name
                script.Parent=parent
                made+=1
            end
            if script.Source~=item.source then
                script.Source=item.source
                count+=1
                if count%12==0 then task.wait() end
            end
        end
        for name,item in data.eggs do
            assert(checksum(item.raw)==item.hash,name)
            local source=game.ReplicatedStorage.Content[item.into]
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
        return count.." written, "..made.." new of "..#data.sources
    end)
    store:SetAttribute("SyncResult",(ok and "ok " or "error ")..tostring(result))
end)
return "dialog"
