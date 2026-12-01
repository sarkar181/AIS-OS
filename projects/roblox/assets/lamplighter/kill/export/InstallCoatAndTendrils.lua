--[[
Night Shift: install the coat-opening + tendril parts on the Lamplighter rig.
Run ONCE in the Studio Command Bar (not in Play), after importing the 4 FBX files into Workspace.

What it does:
 1. Backs up ServerStorage.LamplighterRig as ServerStorage.LamplighterRig_BackupPreCoat
 2. Places the new parts using the offsets from placement.json (relative to the old Torso)
 3. Swaps the old Torso for the new one (front cut out). Every joint on the old Torso is re-pointed,
    keeping the exact same world position, so existing animations still work.
 4. Joins CoatFront, CoatVoid, Tendrils to the new Torso with Motor6Ds
 5. Sets looks: palette texture copied from the old Torso, void = black Neon, tendrils hidden
 6. Replaces ReplicatedStorage.LamplighterRig (the client copy) with a fresh clone (old one backed up)
Undo: Ctrl+Z, or delete the rig and rename the backup.
]]

local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

-- offsets from placement.json (studs, in the old Torso's frame)
local OFFSETS = {
	Torso = Vector3.new(-0.0, 0.066, 0.0),
	CoatVoid = Vector3.new(0.028, -0.7059, -0.1487),
	CoatFront = Vector3.new(0.028, -0.7054, -0.3034),
	Tendrils = Vector3.new(-0.0493, 0.8037, -5.1246),
}

local rig = ServerStorage:FindFirstChild("LamplighterRig")
assert(rig, "ServerStorage.LamplighterRig not found")
local oldTorso = rig:FindFirstChild("Torso")
assert(oldTorso and oldTorso:IsA("BasePart"), "LamplighterRig.Torso not found")

local function findImported(name)
	for _, d in workspace:GetDescendants() do
		if d:IsA("MeshPart") and d.Name == name and not d:IsDescendantOf(rig) then
			return d
		end
	end
	error("Imported MeshPart '" .. name .. "' not found in Workspace. Import the FBX first.")
end

local recording = ChangeHistoryService:TryBeginRecording("InstallCoatAndTendrils")

local backup = rig:Clone()
backup.Name = "LamplighterRig_BackupPreCoat"
backup.Parent = ServerStorage

local new = {}
for name in OFFSETS do
	new[name] = findImported(name)
end

-- 1) place everything relative to the old Torso
for name, part in new do
	local importedModel = part:FindFirstAncestorOfClass("Model")
	part.Anchored = true
	part.CFrame = oldTorso.CFrame * CFrame.new(OFFSETS[name])
	part.Parent = rig
	if importedModel and importedModel ~= rig and #importedModel:GetDescendants() == 0 then
		importedModel:Destroy()
	end
end

-- 2) new Torso takes over every joint that used the old one, same world frames
local newTorso = new.Torso
for _, j in rig:GetDescendants() do
	if j:IsA("JointInstance") then
		if j.Part0 == oldTorso then
			j.C0 = newTorso.CFrame:ToObjectSpace(oldTorso.CFrame * j.C0)
			j.Part0 = newTorso
		end
		if j.Part1 == oldTorso then
			j.C1 = newTorso.CFrame:ToObjectSpace(oldTorso.CFrame * j.C1)
			j.Part1 = newTorso
		end
		if j.Parent == oldTorso then
			j.Parent = newTorso
		end
	end
end
for _, child in oldTorso:GetChildren() do
	if not child:IsA("JointInstance") then
		child.Parent = newTorso -- attachments, lights, attributes holders, etc.
	end
end
for k, v in oldTorso:GetAttributes() do
	newTorso:SetAttribute(k, v)
end
newTorso.TextureID = oldTorso.TextureID
newTorso.Color = oldTorso.Color
newTorso.Material = oldTorso.Material
newTorso.Anchored = oldTorso.Anchored
newTorso.CanCollide = oldTorso.CanCollide
newTorso.CanQuery = oldTorso.CanQuery
newTorso.CanTouch = oldTorso.CanTouch
newTorso.Massless = oldTorso.Massless
newTorso.CastShadow = oldTorso.CastShadow
local sa = newTorso:FindFirstChildOfClass("SurfaceAppearance") -- moved over from the old Torso above
if sa then
	sa:Clone().Parent = new.CoatFront
end
oldTorso:Destroy()
newTorso.Name = "Torso"

-- 3) join the new pieces to the Torso
for _, name in { "CoatFront", "CoatVoid", "Tendrils" } do
	local p = new[name]
	local m = Instance.new("Motor6D")
	m.Name = name .. "Joint"
	m.Part0 = newTorso
	m.Part1 = p
	m.C0 = newTorso.CFrame:ToObjectSpace(p.CFrame)
	m.C1 = CFrame.identity
	m.Parent = newTorso
	p.Anchored = false
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
end
newTorso.Anchored = backup.Torso.Anchored

-- 4) looks
new.CoatFront.TextureID = newTorso.TextureID
new.CoatFront.CastShadow = true
new.CoatVoid.TextureID = ""
new.CoatVoid.Material = Enum.Material.Neon
new.CoatVoid.Color = Color3.new(0, 0, 0)
new.CoatVoid.CastShadow = false
new.Tendrils.TextureID = ""
new.Tendrils.Material = Enum.Material.SmoothPlastic
new.Tendrils.Color = Color3.fromRGB(15, 12, 14)
new.Tendrils.Transparency = 1 -- hidden until the kill sequence shows them

-- 5) refresh the client copy
local clientRig = ReplicatedStorage:FindFirstChild("LamplighterRig")
if clientRig then
	clientRig.Name = "LamplighterRig_BackupPreCoat"
	clientRig.Parent = ServerStorage
end
rig:Clone().Parent = ReplicatedStorage

local bones = 0
for _, d in rig:GetDescendants() do
	if d:IsA("Bone") then
		bones += 1
	end
end
print(("[Install] done. Bones in rig: %d (expect 92 = 19 coat + 73 tendril). Backups in ServerStorage."):format(bones))

if recording then
	ChangeHistoryService:FinishRecording(recording, Enum.FinishRecordingOperation.Commit)
end
