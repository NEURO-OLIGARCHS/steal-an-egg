"""Emit a single Studio Edit command for one or more existing Blender exports."""
import json
import re
import sys
import tempfile
from pathlib import Path

def command(names):
    if not names:
        raise SystemExit("Usage: python tools/Eggs/Import.py Ancient Fern")
    print("local content=game.ReplicatedStorage.Content")
    print("local registry=content.EggVisuals:Clone()")
    print("local designs=require(registry).designs registry:Destroy()")
    print("local pending={}")
    for name in names:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",name):
            raise ValueError(name)
        data=json.loads((Path(tempfile.gettempdir())/(name+"Study.json")).read_text())
        if not data.get("Heart"):
            raise ValueError(name+" needs Heart")
        for label,(vertices,indices) in data.items():
            if (not vertices or len(vertices)%9 or not indices or len(indices)%3 or
                    any(type(i)!=int or not 1<=i<=len(vertices)//9 for i in indices)):
                raise ValueError(name+" invalid "+label)
        raw=json.dumps(data,separators=(",",":"),allow_nan=False)
        if len(raw)>399998 or "]==]" in raw:
            raise ValueError(name+" exceeds two StringValues or contains a delimiter")
        print(f'pending["{name}"]={{raw=[==[{raw}]==]}}')
    print("""
for name,item in pending do
    for _,d in designs do
        if d.name~=name and d.variant~=name then continue end
        assert(not item.source,"Ambiguous design "..name)
        item.source=assert(content:FindFirstChild(d.module),d.module)
    end
    assert(item.source,"Unregistered design "..name)
    for _,key in {name,name.."Tail"} do
        local v=item.source:FindFirstChild(key)
        assert(not v or v:IsA("StringValue"),key)
    end
end
local changes=0
for name,item in pending do
    local source=item.source
    local head=source:FindFirstChild(name)
    local tail=source:FindFirstChild(name.."Tail")
    if head and head.Value..(tail and tail.Value or "")==item.raw then continue end
    local function write(key,value)
        local v=source:FindFirstChild(key) or Instance.new("StringValue")
        v.Name=key
        v.Value=value
        v.Parent=source
        assert(v.Value==value,key)
    end
    local split=math.max(170000,math.ceil(#item.raw/2))
    assert(split<200000,name.." exceeds two StringValues")
    write(name,item.raw:sub(1,split))
    if tail or #item.raw>170000 then write(name.."Tail",item.raw:sub(split+1)) end
    changes+=1
end
return changes""")

if __name__=="__main__":
    command(sys.argv[1:])
