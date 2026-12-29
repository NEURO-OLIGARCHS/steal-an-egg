-- Studio Play client review only. Run once in a fresh test. Stop Play to restore the map.
-- This is the lighting and pose reference for future Rift pet presentation.
local run = game:GetService("RunService")
assert(run:IsStudio() and run:IsClient(), "Use a Studio Play client")
assert(not workspace:FindFirstChild("RiftReview"), "Already staged")
local rig = require(game.ReplicatedStorage.Content.Rig)
local V = Vector3.new
local CF = CFrame.new
local rgb = Color3.fromRGB
local review = Instance.new("Model")
review.Name = "RiftReview"
review.Parent = workspace

local function part(parent, name, size, frame)
    local p = Instance.new("Part")
    p.Name = name
    p.Transparency = 1
    p.Anchored = true
    p.CanCollide, p.CanTouch, p.CanQuery = false, false, false
    p.Size, p.CFrame = size, frame
    p.Parent = parent
    return p
end
local background = part(review, "Backdrop", V(130,100,1), CF(0,104,23))
background.Color = rgb(11,5,26)
background.Transparency = 0
for i = -1,1 do
    local light = Instance.new("PointLight")
    light.Color = rgb(177,89,255)
    light.Brightness = 2.5
    light.Range = 13
    light.Shadows = false
    light.Parent = part(review, "Rim", V(1,1,1), CF(11*i,104,34))
end
local l = game.Lighting
local air = l:FindFirstChildOfClass("Atmosphere")
if air then
    air.Density, air.Haze = 0, 0
end
l.Ambient = rgb(142,112,154)
l.OutdoorAmbient = rgb(163,137,172)
l.ClockTime, l.GeographicLatitude = 14.2, 34
l.Brightness, l.ExposureCompensation = 2.58, -.04
l.EnvironmentDiffuseScale, l.EnvironmentSpecularScale = .45, .22
l.ShadowSoftness = .86
l.ColorShift_Top, l.ColorShift_Bottom = rgb(32,20,9), rgb(0,0,0)
l.Bloom.Intensity, l.Bloom.Size, l.Bloom.Threshold = .085, 16, 1.65
l.ColorCorrection.Contrast, l.ColorCorrection.Saturation = .025, .105
l.ColorCorrection.TintColor = rgb(255,250,255)
l.ColorCorrection.Brightness = 0

local models = {}
-- Name, horizontal position, foot plane, height, pitch, yaw, idle time.
local poses = {
    {"GlowFox", -12.14, 108.236, 5.75, .169, -.505, .935},
    {"RiftTurtle", -3.98, 108.236, 5.339, .132, -.342, 2.1},
    {"RiftGorilla", -10.513, 97.815, 7.96, .071, .536, 1.42},
    {"RiftLeviathan", 7.49, 108.334, 5.833, .084, -.537, 3.929},
    {"EclipseDragon", 6.196, 97.1, 9.738, .148, .52, 1.115},
}
for i, row in poses do
    local name,x,y,h,pitch,yaw = unpack(row)
    local m = Instance.new("Model")
    m.Name = name
    m:SetAttribute("Sculpture", name)
    m.PrimaryPart = part(m, "Bounds", V(1,h,1), CF(x,y+h/2,36)*CFrame.Angles(pitch,yaw,0))
    m.Parent = review
    rig.attach(m,false)
    assert(rig.state(m), name)
    models[i] = m
end
for _,gui in game.Players.LocalPlayer.PlayerGui:GetChildren() do
    if gui:IsA("ScreenGui") then gui.Enabled = false end
end
game.StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All,false)
local function camera()
    local cam = workspace.CurrentCamera
    cam.CameraType = Enum.CameraType.Scriptable
    cam.FieldOfView = 16.01
    cam.CFrame = CFrame.lookAt(V(0,105.55,117),V(0,105.55,36))
end
camera()
run:BindToRenderStep("RiftReview", Enum.RenderPriority.Last.Value+20, camera)
local elapsed = 0
local connection = run.PreSimulation:Connect(function(dt)
    if review:GetAttribute("Animate") then elapsed += dt end
    for i, m in models do rig.pose(m,"Idle",poses[i][7]+elapsed,review:GetAttribute("Reduced")) end
end)
review.Destroying:Once(function()
    connection:Disconnect()
    run:UnbindFromRenderStep("RiftReview")
end)
return #models
