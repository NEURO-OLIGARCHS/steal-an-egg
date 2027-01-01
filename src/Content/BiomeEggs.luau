-- Biomes 3 and 5 to 12. The full scene of each egg comes from tools/Eggs/Biomes.py.
local R=game.ReplicatedStorage
local Egg=require(R.Content.EggVisuals)
local V=Vector3.new

-- Veil tint, glint, height and depth of the front emblem, extra glints on the pedestal.
local looks={
    Velvet={"ff7cc0","fff0fa",4.35,2.6,{{-3.3,1.6,1.6},{3.2,1.5,1.5}}},
    Button={"ffb6e0","fffbe0",4.0,2.7,{{-2.9,2.2,1.6},{2.95,2.1,1.4}}},
    Clockwork={"ffb648","fff3c4",4.0,2.7,{{2.4,5.4,-.6},{-2.7,4.4,-.6}}},
    Obsidian={"ff571a","ffed99",4.1,2.7,{{-3,1.4,1.4},{3.1,2,1.3}}},
    Vat={"9dff3a","f0ffc0",4.4,2.9,{{-1.9,1.9,2.2},{1.8,1.9,2.2}}},
    Nebula={"a86bff","d8f8ff",4.05,2.5,{{-2.9,2.8,0},{3.0,2.6,0}}},
    Crown={"ffe08c","ffffff",4.2,2.5,{{-3.0,5.0,.8},{3.0,5.0,.8}}},
    Dune={"ffb85c","dcfff6",4.15,2.6,{{-3.3,2.3,1.9},{3.3,2.0,2.0}}},
    Relic={"ffa836","fff6c0",4.9,2.7,{{-3.36,4.2,1.2},{2.3,1.2,3.1}}},
    Rime={"7fdcff","ffffff",4.0,2.5,{{-2.3,2.2,2.3},{2.5,2.4,2.3}}},
    Font={"c8ecff","ffffff",4.2,2.4,{{-2.9,1.8,3.2},{3.4,1.8,2.4}}},
    Regal={"ffe2a0","ffffff",4.05,2.5,{{-3.3,5.4,.1},{3.3,4.7,.1}}},
    Circuit={"3fe4ff","ffffff",4.05,2.6,{{-2.5,2.1,2.2},{2.5,2.1,2.2}}},
    Overclock={"ff4fd8","fff2b0",3.95,2.9,{{-3.1,2.4,1.0},{3.1,2.4,1.0}}},
    Hoard={"ffcc4a","fffbd8",4.6,2.4,{{-2.0,2.9,2.1},{2.05,2.8,2.1}}},
    Idol={"42f09c","fff2b8",5.05,2.3,{{-2.95,3.6,1.6},{2.95,3.6,1.6}}},
}

return function(name)
    local tint,glint,y,z,spots=unpack(looks[name])
    local model,_,mask=Egg.build(script,name,tint,glint)
    mask(11,V(-1.3,y,z),V(1.3,y,z),2.6,tint,.85,.4)
    local star=V(.55,y+.5,z+.1)
    mask(41,star-V(.42,0,0),star+V(.42,0,0),.84,glint,1.9,0)
    for _,p in spots do
        local v=V(unpack(p))
        mask(30,v-V(.45,0,0),v+V(.45,0,0),.9,glint,2,0)
    end
    return model
end
