-- ConsumePreviewClient v2 (baseplate only). The Lamplighter capture sequence from the storyboard
-- "Lamplighter Capture Sequence" (10 shots, 30 fps). Shots 1-9 are one continuous 16 s take. Shot 10 is the
-- in-game ending (DeathSceneOutside), so here the take fades to black and loops.
-- C toggles the shot camera. Server can freeze time for review: workspace:SetAttribute("ConsumeT", seconds).
-- Client-side on purpose: joint Transforms do not replicate, so every viewer animates the capture locally.
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local Players = game:GetService("Players")

local st = workspace:WaitForChild("AnimShowroom")
local rig = st:WaitForChild("Rig_Consume")
local srcVictim = st:WaitForChild("Victim")
local root = rig:WaitForChild("HumanoidRootPart")
local void = rig:WaitForChild("CoatVoid")
local flapL, flapR = rig:WaitForChild("CoatFlapL"), rig:WaitForChild("CoatFlapR")
local tentacles = rig:WaitForChild("Tentacles")
srcVictim:WaitForChild("UpperTorso")
task.wait(1) -- let both models finish replicating
local M = {}
for _, d in rig:GetDescendants() do
	if d:IsA("Motor6D") then
		M[d.Name] = d
	end
end

local R = math.rad
local TAKE, LOOP, N = 16, 17.4, 12
local rootCF = root.CFrame
local fwd, up, right = rootCF.LookVector, Vector3.yAxis, rootCF.RightVector

-- easing: smooth, slow-in hard-stop, ease-out, 0-1-0 bump
local function cl(a, b, t) return math.clamp((t - a) / (b - a), 0, 1) end
local function sm(a, b, t) local x = cl(a, b, t) return x * x * (3 - 2 * x) end
local function hard(a, b, t) local x = cl(a, b, t) return x * x * (2 - x) end
local function eout(a, b, t) local x = 1 - cl(a, b, t) return 1 - x * x end
local function bump(a, b, t) return math.sin(cl(a, b, t) * math.pi) end
local function ang(x, y, z) return CFrame.Angles(R(x), R(y), R(z)) end
local function bez(p0, p1, p2, p3, u)
	local v = 1 - u
	return p0 * v * v * v + p1 * 3 * v * v * u + p2 * 3 * v * u * u + p3 * u * u * u
end
-- small sudden jerks (struggling): a new random pose every 0.28 s, reached in 2 frames
local function jerk(T, seed, amp)
	local k = math.floor(T / 0.28)
	local a = math.noise(k * 0.37 + 0.1, seed) * 2
	local b = math.noise((k - 1) * 0.37 + 0.1, seed) * 2
	return (b + (a - b) * math.clamp((T - k * 0.28) / 0.066, 0, 1)) * amp
end

-- ===== the cashier: a local copy we can pose (the dummy's AnimationConstraints become Motor6Ds) =====
local vStart = srcVictim:GetPivot()
for _, p in srcVictim:GetDescendants() do
	if p:IsA("BasePart") or p:IsA("Decal") then
		p.LocalTransparencyModifier = 1
	end
end
srcVictim.Archivable = true
local victim = srcVictim:Clone()
local function partOf(a)
	local p = a.Parent
	while p and not p:IsA("BasePart") do
		p = p.Parent
	end
	return p
end
local VM = {}
for _, c in victim:GetDescendants() do
	if c:IsA("AnimationConstraint") and c.Attachment0 and c.Attachment1 then
		local p0, p1 = partOf(c.Attachment0), partOf(c.Attachment1)
		local m = Instance.new("Motor6D")
		m.Name = c.Name
		m.Part0, m.Part1 = p0, p1
		m.C0 = p0.CFrame:ToObjectSpace(c.Attachment0.WorldCFrame)
		m.C1 = p1.CFrame:ToObjectSpace(c.Attachment1.WorldCFrame)
		m.Parent = p1
		VM[c.Name] = m
	end
end
for _, c in victim:GetDescendants() do
	if c:IsA("AnimationConstraint") or c:IsA("BallSocketConstraint") or c:IsA("Humanoid") or c:IsA("LuaSourceContainer") then
		c:Destroy()
	end
end
local vParts = {}
for _, p in victim:GetDescendants() do
	if p:IsA("BasePart") then
		p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
		-- work uniform so the cashier reads against the black: red shirt, grey trousers, skin
		local n = p.Name
		if n:find("Torso") or n:find("Arm") then
			p.Color = Color3.fromRGB(128, 40, 38)
		elseif n:find("Leg") or n:find("Foot") then
			p.Color = Color3.fromRGB(62, 64, 72)
		elseif n:find("Hand") or n == "Head" then
			p.Color = Color3.fromRGB(226, 178, 140)
		end
		p.LocalTransparencyModifier = 0
		vParts[p] = true
	elseif p:IsA("Decal") then
		p.LocalTransparencyModifier = 0
	end
end
victim.Name = "VictimLocal"
victim.Parent = st
local function V(n) return victim:FindFirstChild(n) end
local LUA, RUA, UT, LT, LLL, RLL = V("LeftUpperArm"), V("RightUpperArm"), V("UpperTorso"), V("LowerTorso"), V("LeftLowerLeg"), V("RightLowerLeg")

-- the counter they back into (shot 01)
local counter = Instance.new("Part")
counter.Name = "PreviewCounter"
counter.Anchored = true
counter.Size = Vector3.new(9, 3.2, 2.4)
counter.CFrame = vStart * CFrame.new(0, 1.6 - vStart.Position.Y, 3.3)
counter.Color = Color3.fromRGB(58, 52, 46)
counter.Material = Enum.Material.Wood
counter.Parent = st

-- ===== tendrils: T1 waist, T2/T3 arms, T4/T5 shoulders, T6 legs. Beams through 13 attachments each =====
local BASE = { {0, -0.5}, {0.55, 0.7}, {-0.55, 0.7}, {0.45, 1.7}, {-0.45, 1.6}, {0, -1.7} } -- on the void (right, up)
local LEN = { 10, 9, 9, 8, 8, 7 }
local EMERGE = { 169, 173, 177, 181, 185, 165 } -- frames: T6 first, then 4 frames apart
local CONTACT = { 262, 266, 268, 272, 275, 280 }
local chains = {}
for t = 1, 6 do
	local list, beams = {}, {}
	for _, a in void:GetChildren() do
		if a:IsA("Attachment") and a:GetAttribute("Chain") == t then
			list[a:GetAttribute("Index")] = a
		end
	end
	for _, b in tentacles["T" .. t]:GetChildren() do
		table.insert(beams, b)
	end
	chains[t] = { a = list, beams = beams, ph = t * 1.9, L = LEN[t], e0 = EMERGE[t] / 30, tc = CONTACT[t] / 30, bx = BASE[t][1], by = BASE[t][2] }
end

-- what each tendril wraps: centre, coil axis, radius toward the void (rA), radius across (rB), rise per coil
local function target(t)
	if t == 1 then
		return (UT.Position + LT.Position) / 2 - up * 0.2, UT.CFrame.UpVector, 0.85, 1.75, 0.5 -- waist + both arms
	elseif t == 2 then
		return LUA.Position, LUA.CFrame.UpVector, 0.55, 0.55, 0.7
	elseif t == 3 then
		return RUA.Position, RUA.CFrame.UpVector, 0.55, 0.55, 0.7
	elseif t == 4 then
		return (UT.Position + LUA.Position) / 2 + UT.CFrame.UpVector * 0.75, UT.CFrame.RightVector, 0.75, 0.9, 0.4
	elseif t == 5 then
		return (UT.Position + RUA.Position) / 2 + UT.CFrame.UpVector * 0.75, UT.CFrame.RightVector, 0.75, 0.9, 0.4
	end
	return (LLL.Position + RLL.Position) / 2, LLL.CFrame.UpVector, 0.7, 1.1, 0.6
end

local function tendril(t, T, now)
	local c = chains[t]
	local base = void.Position + right * c.bx + up * c.by + fwd * 0.02
	local hidden = base - fwd * 0.4
	local on = T >= c.e0 and T < 392 / 30
	for _, b in c.beams do
		b.Enabled = on
	end
	if not on then
		return
	end
	-- 1. free: slides out along its own length (tip first, already hooked), slow wave root to tip
	local e = 0.3 * eout(c.e0, 200 / 30, T)
	local seg = c.L / N
	local inside = c.L * (1 - e)
	local free = {}
	local cur = base
	for i = 0, N do
		local s = i * seg
		if s <= inside then
			free[i] = hidden
		else
			local u = i / N
			local yaw = 0.3 * math.sin(2 * math.pi * 1.2 * u - 2 * now + c.ph) * u
			local pitch = 0.12 + 0.2 * math.cos(2 * math.pi * 0.9 * u - 1.5 * now + c.ph) * u
			if i > N - 3 then
				pitch -= R(20) * (i - (N - 3)) -- last 3 bones curl into a hook (60 deg at the tip)
			end
			local d = (fwd * math.cos(yaw) + right * math.sin(yaw)) * math.cos(pitch) + up * math.sin(pitch)
			cur += d * math.min(seg, s - inside)
			free[i] = cur
		end
	end
	-- 2. reach (shot 05) and wrap (shot 06): curve from the void to the target, then the coil
	local final = free
	local w = sm(200 / 30, 7.4, T)
	if w > 0 then
		local center, axis, rA, rB, rise = target(t)
		local eA = base - center
		eA = (eA - axis * eA:Dot(axis)).Unit
		local eB = axis:Cross(eA)
		local cc = sm(c.tc - 0.12, c.tc + 0.3, T) -- contact
		local tight = 1 - 0.05 * sm(280 / 30, 10, T)
		local entry = center + eA * rA * tight
		local H = entry + eA * 0.6 * (1 - cc) -- hovers a hand's width away until contact
		local tipP = 0.3 + 0.7 * sm(200 / 30, 255 / 30, T)
		local e2 = 0.3 + 0.7 * sm(200 / 30, 7.4, T)
		local p1 = base + fwd * 2.5 + up * 0.3
		local p2 = H + eA * 1.8 + up * 0.6
		local f = 1 - 0.4 * cc
		final = {}
		for i = 0, N do
			local u = i / N
			local q
			if u < 1 - e2 then
				q = hidden
			else
				local v = (u - (1 - e2)) / e2
				if v <= f then
					local b = v / f * tipP
					local wave = (right * math.sin(2 * math.pi * 1.3 * b - 2.2 * now + c.ph) + up * 0.6 * math.cos(2 * math.pi * 1.1 * b - 1.8 * now + c.ph))
						* 0.45 * math.sin(math.pi * b) * (1 - cc)
					q = bez(base, p1, p2, H, b) + wave
				else
					local k = (v - f) / (1 - f)
					local a = k * 3 * math.pi * cc -- 1.5 turns
					q = center + eA * math.cos(a) * rA * tight + eB * math.sin(a) * rB * tight + axis * k * rise * cc
				end
			end
			final[i] = free[i]:Lerp(q, w)
		end
	end
	-- 3. retract (shot 08): the only quick move. Fast, then slow, back into the black
	local r = eout(12.5, 13.0, T)
	for i = 0, N do
		local q = final[i]
		if r > 0 then
			q = base + (q - base) * (1 - r) - fwd * 0.4 * r
		end
		c.a[i].WorldPosition = q
	end
end

-- ===== the Lamplighter. Dead still between moves. One body part at a time =====
local function rigPose(T)
	-- head: slow roll with a 2-frame hitch at F62, then (shot 09) back to 6 deg, smooth like a person
	local fold = sm(440 / 30, 470 / 30, T)
	local roll = 34 * hard(1.5, 2.5, T)
	if T >= 62 / 30 and T < 64 / 30 then
		roll -= 2
	end
	roll += (6 - roll) * fold
	M.HeadJoint.Transform = ang(0, 0, roll)
	-- arms: shoulders lead, elbows lag 6 frames, wrists 12. Half down while the coat closes, then folded
	local m = 1 - 0.5 * sm(385 / 30, 415 / 30, T)
	local sh, el, wr = hard(2.5, 3.5, T) * m, hard(2.7, 3.7, T) * m, hard(2.9, 3.9, T) * m
	local fg = sm(3.0, 4.6, T) * m
	local spine = ang(-5 * fold, 0, 0)
	M.RootJoint.Transform = spine
	local function arm(side, s) -- s = +1 for the *L joints (character's right, +X), -1 for *R
		local sj = ang(0, 0, 100 * s * sh):Lerp(ang(8, 28 * s, -6 * s), fold)
		local ej = ang(0, 0, 25 * s * el):Lerp(ang(85, 0, 0), fold)
		local wj = ang(0, 0, -80 * s * wr):Lerp(CFrame.identity, fold)
		M["Shoulder" .. side].Transform = sj
		M["Elbow" .. side].Transform = ej
		M["Wrist" .. side].Transform = wj
		return sj * ej * wj
	end
	arm("L", 1)
	local chainR = arm("R", -1)
	M.LanternGrip.Transform = (spine * chainR).Rotation:Inverse() -- the lantern hangs straight, never swings
	for i = 1, 4 do -- free hand: fingers dead, dangling on a slow follow-through
		local k, j = M["Knuckle" .. i .. "L"], M["FingerJoint" .. i .. "L"]
		if k then k.Transform = ang(35 * fg * (1 - fold) + 15 * fold, 0, 0) end
		if j then j.Transform = ang(25 * fg * (1 - fold) + 10 * fold, 0, 0) end
	end
	-- coat (shots 03 and 08): swings open past 90 like doors, closes again with a 2-frame settle
	local open = 110 * sm(115 / 30, 150 / 30, T) * (1 - sm(385 / 30, 413 / 30, T))
	if T >= 413 / 30 and T < 415 / 30 then
		open = -2
	end
	M.FlapHingeL.Transform = ang(0, -open, 0)
	M.FlapHingeR.Transform = ang(0, open, 0)
	local coatOn = T > 104 / 30 and T < 416 / 30
	for _, p in { void, flapL, flapR } do
		p.Transparency = coatOn and 0 or 1
	end
end

-- ===== the cashier's acting =====
local function victimPose(T)
	local g = sm(8 / 30, 18 / 30, T) -- hands up by the face
	local pin = sm(8.8, 9.15, T) -- arms pinned to the sides (T2/T3 contact)
	local lift = sm(10.0, 320 / 30, T)
	local s = sm(8.8, 9.0, T) * (1 - sm(11.6, 12.0, T)) -- struggling
	local lean = 9 * sm(16 / 30, 22 / 30, T) + 3 * sm(6.9, 8.4, T)
	VM.Waist.Transform = ang(lean + jerk(T, 1, 3) * s, jerk(T, 2, 6) * s, jerk(T, 3, 4) * s)
	VM.Neck.Transform = ang(18 * sm(0.3, 1.0, T) - 8 * sm(6.9, 8.4, T), -12 * sm(6.9, 8.4, T) + jerk(T, 4, 10) * s, 0)
	for _, side in { "Left", "Right" } do
		local sg = side == "Left" and 1 or -1
		VM[side .. "Shoulder"].Transform = CFrame.identity:Lerp(ang(70, 0, 15 * sg), g):Lerp(ang(0, 0, 3 * sg), pin)
		VM[side .. "Elbow"].Transform = CFrame.identity:Lerp(ang(115, 0, 0), g):Lerp(CFrame.identity, pin)
	end
	-- two steps back into the counter (F8-F20), legs dangle when lifted
	local stepL, stepR = bump(8 / 30, 14 / 30, T), bump(14 / 30, 20 / 30, T)
	VM.LeftHip.Transform = ang(-22 * stepL + 4 * lift + jerk(T, 5, 8) * s * lift, 0, 0)
	VM.RightHip.Transform = ang(-22 * stepR + 4 * lift + jerk(T, 6, 8) * s * lift, 0, 0)
	VM.LeftKnee.Transform = ang(-25 * stepL - 14 * lift, 0, 0)
	VM.RightKnee.Transform = ang(-25 * stepR - 14 * lift, 0, 0)
	VM.LeftAnkle.Transform = ang(-28 * lift, 0, 0)
	VM.RightAnkle.Transform = ang(-28 * lift, 0, 0)
	local back = 1.5 * (0.5 * sm(8 / 30, 14 / 30, T) + 0.5 * sm(14 / 30, 20 / 30, T))
	local cf = vStart * CFrame.new(0, 0.06 * (stepL + stepR) + 2 * lift, back)
	local pull = eout(320 / 30, 12.5, T) -- reeled in, easing out at the end
	if pull > 0 then
		cf = CFrame.new(cf.Position:Lerp(void.Position - fwd * 1.0, pull)) * cf.Rotation
	end
	victim:PivotTo(cf)
	-- anything that has crossed the coat line is gone into the black
	for p in vParts do
		local h = 0
		if T > 10.5 then
			h = 1 - math.clamp(((p.Position - void.Position):Dot(fwd) - 0.05) / 0.6, 0, 1)
			if T > 12.45 then
				h = 1
			end
		end
		p.LocalTransparencyModifier = h
		for _, d in p:GetChildren() do
			if d:IsA("Decal") then
				d.LocalTransparencyModifier = h
			end
		end
	end
end

-- ===== clock =====
local t0 = os.clock()
local function clockT()
	local frozen = workspace:GetAttribute("ConsumeT")
	if typeof(frozen) == "number" then
		return frozen
	end
	return (os.clock() - t0) % LOOP
end

RunService.PreSimulation:Connect(function()
	local T = clockT()
	local now = os.clock()
	rigPose(T)
	victimPose(T)
	for t = 1, 6 do
		tendril(t, T, now)
	end
end)

-- ===== shot camera (A angles), black fade, shot label =====
local SHOTS = { {0, "Confrontation"}, {45, "Head tilt, arms rise"}, {105, "Coat opens"}, {165, "Tendrils emerge"}, {200, "Curl and reach"},
	{255, "Wrap"}, {300, "Lift and pull in"}, {375, "Retract and close"}, {420, "Settle into cashier posture"} }
local function at(eye, look)
	return CFrame.lookAt(rootCF:PointToWorldSpace(eye), rootCF:PointToWorldSpace(look))
end
local function shotCam(T)
	if T < 1.5 then -- over the cashier's right shoulder, 35 mm, 5% push
		return at(Vector3.new(-2.4, 0.4, -12.8), Vector3.new(0, 2.4, 0)), 38 - 2 * cl(0, 1.5, T)
	elseif T < 3.5 then -- low medium upper body, both hands in
		return at(Vector3.new(8, -1.6, -12), Vector3.new(0, 3.2, 0)), 36
	elseif T < 165 / 30 then -- on the coat past the cashier's head, slight push
		return at(Vector3.new(2.2, 1.9, -10.5), Vector3.new(0, 0.35, 0)), 40 - 3 * cl(3.5, 165 / 30, T)
	elseif T < 200 / 30 then -- side medium: black tendrils only read against the background
		return at(Vector3.new(6.5, 0.8, -7.5), Vector3.new(0, 0.2, -1.8)), 40
	end
	return at(Vector3.new(14, 1.0, -9.5), Vector3.new(0.3, 0, -4)), 56 -- wide 3/4
end

local gui = Instance.new("ScreenGui")
gui.Name = "ConsumePreviewGui"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
local black = Instance.new("Frame")
black.Size = UDim2.fromScale(1, 1)
black.BackgroundColor3 = Color3.new(0, 0, 0)
black.BorderSizePixel = 0
black.BackgroundTransparency = 1
black.Parent = gui
local label = Instance.new("TextLabel")
label.AnchorPoint = Vector2.new(0, 1)
label.Position = UDim2.new(0, 16, 1, -16)
label.Size = UDim2.fromOffset(520, 24)
label.BackgroundTransparency = 1
label.TextXAlignment = Enum.TextXAlignment.Left
label.Font = Enum.Font.Code
label.TextSize = 16
label.TextColor3 = Color3.fromRGB(227, 164, 67)
label.TextStrokeTransparency = 0.4
label.Parent = gui
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

local cam = workspace.CurrentCamera
local cine = true
UIS.InputBegan:Connect(function(input, processed)
	if processed or input.KeyCode ~= Enum.KeyCode.C then
		return
	end
	cine = not cine
	if not cine then
		cam.CameraType = Enum.CameraType.Custom
		cam.FieldOfView = 70
	end
end)
RunService:BindToRenderStep("ConsumeShots", Enum.RenderPriority.Camera.Value + 1, function()
	local T = clockT()
	local f = math.floor(T * 30)
	local n, name = 1, SHOTS[1][2]
	for i, s in SHOTS do
		if f >= s[1] then
			n, name = i, s[2]
		end
	end
	if f >= 480 then
		n, name = 10, "(shot 10 is the in-game ending)"
	end
	label.Text = string.format("SHOT %02d  %s  F%03d   [C] %s", n, name, f, cine and "free camera" or "shot camera")
	if cine and not workspace:GetAttribute("ConsumeFreeCam") then
		cam.CameraType = Enum.CameraType.Scriptable
		local cf, fov = shotCam(T)
		cam.CFrame, cam.FieldOfView = cf, fov
		local b = 0
		if T < 0.25 then
			b = 1 - T / 0.25
		elseif T >= 474 / 30 then
			b = cl(474 / 30, TAKE, T) -- fade to black on the last 6 frames
		end
		black.BackgroundTransparency = 1 - b
	else
		black.BackgroundTransparency = 1
	end
end)
print("[ConsumePreview v2] storyboard sequence running, loop", LOOP, "s. C = toggle shot camera")
