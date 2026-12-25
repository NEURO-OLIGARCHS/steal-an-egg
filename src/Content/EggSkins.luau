-- Looks of special stones, keyed by the Special attribute ("anomaly" adds the biome number).
-- Same fields as EggVisuals.designs plus the English caption. The server reads label only.
local skins={
    golden={label="Golden Stone",name="Golden",bob=true,particles="gold",hue="ffc21f",gleam="fff6c0"},
    titan={label="Titan Stone",name="Titan",spark={"ffe2a8","ff9a3a"},hue="d08a4a",gleam="ffe2a8"},
    meteor={label="Meteor Stone",name="Meteor",bob=true,spark={"fff0a0","ff5a1e"},hue="ff5a1e",gleam="ffe27a"},
    void={label="Void Stone",name="Void",bob=true,spin=.6,spark={"d9b8ff","7a3cff"},hue="7a2cff",gleam="e8c8ff"},
    gift={label="Gift Stone",name="Gift",bob=true,spark={"ffffff","ffd257"},hue="ff3d4f",gleam="ffffff"},
    power={label="Power Egg",name="Power",bob=true,spin=.5,spark={"ffffff","ffe07a"},hue="4fe6ff",gleam="fff4b0"},
}
for _,skin in skins do skin.module="EventEggs" end
local anomalies={
    {label="Maw Idol",spark={"ffd0ec","ff4fa8"},hue="ff4fa8",gleam="fff0a0"},
    {label="Captive Wellspring",spark={"d8fbff","3fd0ff"},hue="3fd0ff",gleam="ffffff"},
    {label="Lullaby Box",bob=true,spin=.5,spark={"fff0a8","b48aff"},hue="a874ff",gleam="fff0a8"},
    {label="Bound Sarcophagus",spark={"d8c8ff","c02f5a"},hue="b02a55",gleam="ffd36a"},
    {label="Containment Core",spin=.9,spark={"d6f4ff","2f7cff"},hue="2f7cff",gleam="c8f4ff"},
    {label="Star Armillary",spin=.4,spark={"ffffff","6fb4ff"},hue="4f8cff",gleam="ffe9a0"},
    {label="Sunhorn Totem",spark={"fff0a0","ff9a2a"},hue="ff9a2a",gleam="fff0a0"},
    {label="Aurora Throne",bob=true,spark={"ffffff","6ff0d8"},hue="7fe8ff",gleam="ffffff"},
    {label="Hallowed Rotunda",bob=true,particles="gold",hue="6fa8ff",gleam="fff0b8"},
    {label="Arcade Phantom",bob=true,spark={"7ff6ff","ff4fd8"},hue="ff4fd8",gleam="ffe27a"},
    {label="Burst Vault",particles="gold",hue="a050ff",gleam="ffe07a"},
    {label="Gorgon Altar",spark={"c8ffd8","ff7a2a"},hue="3fd08a",gleam="ffe27a"},
}
for zone,skin in anomalies do
    skin.module="AnomalyEggs"
    skin.name="Anomaly"..zone
    skins["anomaly"..zone]=skin
end
return skins
