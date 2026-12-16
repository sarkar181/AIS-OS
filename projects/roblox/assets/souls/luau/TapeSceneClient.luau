-- TapeSceneClient: what is on the cassette. Plays while the player attribute WatchingTape is set (ServerScriptService.Story.TapeTV).
-- Everything is built from parts on THIS screen only: ReplicatedStorage.Story.WellSet is cloned far under the map, seven
-- ReplicatedStorage.Story.Cultist stand round the well, and the camera films it live (the way CCTV does). No images, no video.
-- STORY: the failed ritual. Elias holds the camera. Seven in robes stand in a chalk circle and lower a lamp into the old
-- well, so the thing down there keeps the light and stays below. It takes the rope. The lamps die, and the
-- seven are gone out of their robes. Then they rise, are dragged together, and BECOME him (child module TapeFormation).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local ProximityPromptService = game:GetService("ProximityPromptService")

local Puppet = require(ReplicatedStorage:WaitForChild("Lamplighter"):WaitForChild("ConductorPuppet"))
local Formation = require(script:WaitForChild("TapeFormation"))

-- SOUNDS: swap the ids here when the real ones are ready. "" = silent.
local SOUNDS = {
	Static = { Id = "rbxassetid://9119583983", Volume = 0.5 },
	Hiss = { Id = "rbxassetid://9112823813", Volume = 0.25, Looped = true, Speed = 0.7 },
	Click = { Id = "rbxassetid://9125609497", Volume = 0.7 },
	Rope = { Id = "rbxassetid://9116869912", Volume = 0.7, Speed = 0.7 },
	LampOut = { Id = "rbxassetid://9125609497", Volume = 0.5, Speed = 0.6 },
	Rise = { Id = "rbxassetid://9116870200", Volume = 0.9, Speed = 0.5 },
	Step = { Id = "rbxasset://sounds/action_footsteps_plastic.mp3", Volume = 0.9, Speed = 0.6 },
	-- the seven. Low = muffle it (a closed-mouth hum is the same voices with the top cut off)
	Chant = { Id = "rbxassetid://9043351479", Volume = 0, Looped = true, Speed = 0.9 },
	Hum = { Id = "rbxassetid://9043351784", Volume = 0, Looped = true, Speed = 0.55, Low = true },
	LoneHum = { Id = "rbxassetid://9043351958", Volume = 0, Looped = true, Speed = 0.72, Low = true },
	Torn = { Id = "rbxassetid://9114567965", Volume = 0.6, Speed = 0.8 }, -- the souls come out
	Circle = { Id = "rbxassetid://9120697823", Volume = 0.6, Speed = 0.7, Looped = true }, -- the pull
	Full = { Id = "rbxassetid://9125484526", Volume = 1 }, -- the smoke falls: he is there
	Voice = { Id = "", Volume = 1 }, -- Elias, the whole tape in one file, starts with the first picture
}

local ORIGIN = CFrame.new(-10.8, -180, 55)
local STEP = "TapeScene"
local KEEP = { Vignette = true, FilmVignette = true, FilmGrain = true, DevKeys = true }
local ANGLES = { 62, 103, 143, 180, 217, 257, 298 } -- where each of the seven stands (0 = toward the camera)
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local done = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("TapeDone")
local storyFolder = ReplicatedStorage:WaitForChild("Story")
local camera = workspace.CurrentCamera
local E = CFrame.Angles

local function reduced()
	return player:GetAttribute("ReduceFlashing") == true
end
local function part(parent, name, size, color, material)
	local p = Instance.new("Part")
	p.Name, p.Size, p.Color, p.Material = name, size, color, material
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

-- ===== props =====
local function newLamp(parent)
	local glass = part(parent, "LampGlass", Vector3.new(0.5, 0.62, 0.5), Color3.fromRGB(255, 196, 96), Enum.Material.Neon)
	local top = part(parent, "LampTop", Vector3.new(0.66, 0.16, 0.66), Color3.fromRGB(26, 24, 22), Enum.Material.Metal)
	local base = part(parent, "LampBase", Vector3.new(0.66, 0.16, 0.66), Color3.fromRGB(26, 24, 22), Enum.Material.Metal)
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Shadows = Color3.fromRGB(255, 182, 96), 13, false
	light.Parent = glass
	local lamp = { on = true, power = 1, light = light }
	function lamp.place(cf)
		glass.CFrame, top.CFrame, base.CFrame = cf, cf * CFrame.new(0, 0.39, 0), cf * CFrame.new(0, -0.39, 0)
	end
	function lamp.set(on)
		lamp.on = on
		glass.Material = if on then Enum.Material.Neon else Enum.Material.Glass
		glass.Color = if on then Color3.fromRGB(255, 196, 96) else Color3.fromRGB(34, 32, 28)
	end
	function lamp.flicker(now, seed)
		local n = math.noise(now * (if reduced() then 1.5 else 6), seed * 7.3)
		light.Brightness = if lamp.on then lamp.power * (2.1 + 0.8 * n) else 0
	end
	function lamp.position()
		return glass.Position
	end
	return lamp
end

-- One of the seven: rigid mesh pieces (ReplicatedStorage.Story.Cultist, feet at the pivot, facing -Z) turned at the joints.
local WAIST, NECK = CFrame.new(0, 3.7, 0), CFrame.new(0, 5.95, 0.1)
local SHOULDER_L, SHOULDER_R = CFrame.new(-0.74, 5.42, 0), CFrame.new(0.74, 5.42, 0)
local function newWorker(parent, i)
	local model = storyFolder.Cultist:Clone()
	model.Name = "Worker" .. i
	local feet = model.Root.CFrame
	local function piece(name, joint)
		local p = model[name]
		return { p = p, at = joint:ToObjectSpace(feet:ToObjectSpace(p.CFrame)) }
	end
	local skirt = model.Skirt
	local skirtSize, skirtAt = skirt.Size, feet:ToObjectSpace(skirt.CFrame)
	local chest = { piece("Torso", WAIST), piece("Cord", WAIST) }
	local hood = { piece("Hood", NECK), piece("Void", NECK) }
	local armL = { piece("SleeveL", SHOULDER_L), piece("HandL", SHOULDER_L) }
	local armR = { piece("SleeveR", SHOULDER_R), piece("HandR", SHOULDER_R) }
	local fist = SHOULDER_R:ToObjectSpace(CFrame.new(0.71, 4.54, -1.62))
	for _, side in { -1, 1 } do
		local e = part(model, "Eye", Vector3.new(0.1, 0.06, 0.05), Color3.fromRGB(235, 240, 225), Enum.Material.Neon)
		e.Transparency = 1
		table.insert(hood, { p = e, at = NECK:ToObjectSpace(CFrame.new(side * 0.15, 6.3, -0.5)), eye = true })
	end
	model.Parent = parent
	local w = {
		model = model, lamp = newLamp(parent), seed = i, look = 0, reach = 0, lean = 0, kneel = 0, sway = 0, fall = 0,
		home = ORIGIN * CFrame.Angles(0, math.rad(ANGLES[i]), 0) * CFrame.new(0, 0, 6.6),
	}
	local function set(pieces, joint)
		for _, q in pieces do
			q.p.CFrame = joint * q.at
		end
	end
	local squash = -1
	local soft, flesh = { model.Torso, model.Hood }, { model.HandL, model.HandR, model.Void }
	local softSize = { model.Torso.Size, model.Hood.Size }
	function w.draw(now)
		local breathe = math.sin(now * 1.6 + i) * 0.015
		local rock = w.sway * math.sin(now * 1.5 + i * 0.12) -- together, but people are never quite together
		local fold = math.min(0.9, 0.42 * w.kneel + 0.88 * w.fall) -- kneeling folds the skirt, an empty robe drops flat
		if squash ~= fold then
			squash = fold
			skirt.Size = skirtSize * Vector3.new(1 + 0.4 * fold, 1 - fold, 1 + 0.45 * fold)
			for k, p in soft do
				p.Size = softSize[k] * Vector3.new(1 + 0.15 * w.fall, 1, 1 - 0.5 * w.fall)
			end
			for _, p in flesh do
				p.Transparency = if w.fall > 0.15 then 1 else 0
			end
		end
		local down = 1.6 * w.kneel + 3.3 * w.fall
		skirt.CFrame = w.home * CFrame.new(0, -skirtAt.Y * fold, 0) * E(0, 0, rock * 0.25) * skirtAt
		local body = w.home * CFrame.new(-rock * 0.9, -down, 0) * WAIST * E(-0.03 - w.lean - 1.4 * w.fall + breathe, 0, rock)
		set(chest, body)
		local base = body * WAIST:Inverse()
		set(hood, base * NECK * E(-0.2 * (1 - math.abs(w.look)), w.look * 1.35, -rock * 0.5))
		set(armL, base * SHOULDER_L * E(-1.3 + 1.6 * w.reach + breathe * 2, 0, 0))
		local right = base * SHOULDER_R * E(breathe * 2 + 0.2 * w.reach, 0, 0)
		set(armR, right)
		if not w.dropped then
			w.lamp.place(CFrame.new((right * fist).Position - Vector3.new(0, 0.72, 0)) * w.home.Rotation)
		end
		w.lamp.flicker(now, i)
	end
	function w.stare(on)
		for _, q in hood do
			if q.eye then
				q.p.Transparency = if on then 0 else 1
			end
		end
	end
	return w
end

-- ===== the screen: a 4:3 picture, scan lines, tape damage, captions =====
local function newScreen()
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.DisplayOrder, gui.IgnoreGuiInset, gui.ResetOnSpawn = "TapeScene", 950, true, false
	gui.ScreenInsets = Enum.ScreenInsets.None
	local function frame(parent, size, pos, color, transparency, z)
		local f = Instance.new("Frame")
		f.Size, f.Position, f.BackgroundColor3, f.BackgroundTransparency = size, pos, color, transparency
		f.BorderSizePixel, f.ZIndex = 0, z or 1
		f.Parent = parent
		return f
	end
	local black = Color3.new()
	local pic = frame(gui, UDim2.fromScale(1, 1), UDim2.fromScale(0.5, 0.5), black, 1)
	pic.AnchorPoint = Vector2.new(0.5, 0.5)
	pic.ClipsDescendants = true
	local ratio = Instance.new("UIAspectRatioConstraint")
	ratio.AspectRatio = 4 / 3
	ratio.Parent = pic
	local left = frame(gui, UDim2.fromScale(0.5, 1), UDim2.fromScale(0, 0), black, 0)
	local right = frame(gui, UDim2.fromScale(0.5, 1), UDim2.fromScale(0.5, 0), black, 0)
	local function bars()
		local side = math.max(0, (gui.AbsoluteSize.X - pic.AbsoluteSize.X) / 2)
		left.Size = UDim2.new(0, side, 1, 0)
		right.Size, right.Position = UDim2.new(0, side, 1, 0), UDim2.new(1, -side, 0, 0)
	end
	pic:GetPropertyChangedSignal("AbsoluteSize"):Connect(bars)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(bars)
	for i = 0, 89 do
		frame(pic, UDim2.fromScale(1, 1 / 220), UDim2.fromScale(0, i / 90), black, 0.78, 2)
	end
	local tears = {}
	for i = 1, 4 do
		tears[i] = frame(pic, UDim2.fromScale(1, 0.004), UDim2.fromScale(0, 0), Color3.fromRGB(215, 228, 210), 1, 3)
	end
	local grain = Instance.new("ImageLabel") -- the game's own film grain (FilmFilter)
	grain.Size, grain.BackgroundTransparency, grain.ZIndex = UDim2.fromScale(1, 1), 1, 4
	grain.Image, grain.ScaleType, grain.TileSize = "rbxassetid://99624710117715", Enum.ScaleType.Tile, UDim2.fromOffset(256, 256)
	grain.ImageTransparency = 0.6
	grain.Parent = pic
	local blank = frame(pic, UDim2.fromScale(1, 1), UDim2.fromScale(0, 0), Color3.fromRGB(8, 10, 9), 0, 3)
	local function text(font, size, pos, anchor, align, z)
		local t = Instance.new("TextLabel")
		t.BackgroundTransparency, t.FontFace, t.TextColor3 = 1, Font.fromEnum(font), Color3.fromRGB(222, 230, 214)
		t.Size, t.Position, t.AnchorPoint, t.TextXAlignment, t.ZIndex = size, pos, anchor, align, z
		t.TextScaled, t.TextStrokeTransparency, t.Text = true, 0.4, ""
		t.Parent = pic
		return t
	end
	local osd = text(Enum.Font.Arcade, UDim2.fromScale(0.35, 0.05), UDim2.fromScale(0.06, 0.07), Vector2.zero, Enum.TextXAlignment.Left, 5)
	local date = text(Enum.Font.Arcade, UDim2.fromScale(0.45, 0.05), UDim2.fromScale(0.94, 0.07), Vector2.new(1, 0), Enum.TextXAlignment.Right, 5)
	local line = text(Enum.Font.SpecialElite, UDim2.fromScale(0.86, 0.065), UDim2.fromScale(0.5, 0.9), Vector2.new(0.5, 1), Enum.TextXAlignment.Center, 5)
	gui.Parent = playerGui
	bars()
	local s = { gui = gui, noise = 1, blank = blank, osd = osd, date = date, line = line }
	local nextTear = 0
	function s.step(now)
		grain.TileSize = UDim2.fromOffset(256 - 90 * s.noise, 256 - 90 * s.noise)
		grain.Position = UDim2.fromOffset(math.random(-40, 0), math.random(-40, 0))
		grain.Size = UDim2.new(1, 40, 1, 40)
		grain.ImageTransparency = 0.86 - 0.7 * s.noise
		if now >= nextTear then
			nextTear = now + (if reduced() then 0.35 else 0.07)
			for _, t in tears do
				t.BackgroundTransparency = if math.random() < 0.25 + s.noise then math.random(45, 90) / 100 else 1
				t.Position = UDim2.fromScale(0, math.random())
				t.Size = UDim2.fromScale(1, math.random(2, 7 + math.floor(30 * s.noise)) / 1000)
			end
		end
	end
	return s
end

-- ===== playing it =====
local running = false

local function play()
	if running then
		return
	end
	running = true
	local tv = workspace.NightShift_Map.Basement:WaitForChild("TapeTV", 5)
	local folder = Instance.new("Folder")
	folder.Name = "TapeSceneWorld"
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local savedFov, savedCF = camera.FieldOfView, camera.CFrame
	local view, fov, shake = camera.CFrame, savedFov, 0
	local hidden, sounds = {}, {}
	local screen, grade, pup, glow = nil, nil, nil, nil
	local workers = {}
	local finished = false

	local function sound(name)
		local def = SOUNDS[name]
		if def.Id == "" then
			return nil
		end
		local s = Instance.new("Sound")
		s.SoundId, s.Volume, s.PlaybackSpeed, s.Looped = def.Id, def.Volume, def.Speed or 1, def.Looped == true
		if def.Low then
			local eq = Instance.new("EqualizerSoundEffect")
			eq.HighGain, eq.MidGain, eq.LowGain = -40, -9, 4
			eq.Parent = s
		end
		s.Parent = folder
		s:Play()
		sounds[name] = s
		return s
	end
	local function fade(name, volume, seconds)
		if sounds[name] then
			TweenService:Create(sounds[name], TweenInfo.new(seconds, Enum.EasingStyle.Linear), { Volume = volume }):Play()
		end
	end
	-- runs `fn(t, dt)` every frame for `seconds`; stops everything if the server let go of you
	local function hold(seconds, fn)
		local t = 0
		while t < seconds do
			local dt = RunService.PreRender:Wait()
			if not player:GetAttribute("WatchingTape") then
				error("stopped", 0)
			end
			t += dt
			local now = os.clock()
			for _, w in workers do
				w.draw(now)
			end
			if screen then
				screen.step(now)
			end
			if fn then
				fn(t, dt)
			end
		end
	end
	local function say(words)
		screen.line.Text = words
	end
	local function look(from, at)
		return ORIGIN * CFrame.lookAt(from, at)
	end
	local function static(seconds)
		local s = sound("Static")
		screen.blank.BackgroundTransparency = if reduced() then 0 else 0.15
		hold(seconds, function()
			screen.noise = 1
		end)
		screen.blank.BackgroundTransparency, screen.noise = 1, 0.12
		if s then
			TweenService:Create(s, TweenInfo.new(0.3), { Volume = 0 }):Play()
		end
	end

	local ok, err = pcall(function()
		folder.Parent = workspace
		Formation.warm()
		for _, g in playerGui:GetChildren() do
			if g:IsA("ScreenGui") and g.Enabled and not KEEP[g.Name] then
				hidden[g] = true
				g.Enabled = false
			end
		end
		ProximityPromptService.Enabled = false
		if root then
			root.Anchored = true -- on this screen: you stand still while you watch
		end
		camera.CameraType = Enum.CameraType.Scriptable
		RunService:BindToRenderStep(STEP, Enum.RenderPriority.Last.Value, function()
			local now = os.clock()
			local n = if reduced() then shake * 0.3 else shake
			camera.CameraType = Enum.CameraType.Scriptable
			camera.CFrame = view * E(math.noise(now * 1.3, 1) * 0.05 * n, math.noise(now * 1.1, 5) * 0.06 * n, math.noise(now * 0.9, 9) * 0.05 * n)
			camera.FieldOfView = fov
		end)

		-- 1. the cassette goes in
		local glass = tv.Screen
		local close = CFrame.lookAt((glass.CFrame * CFrame.new(0, -0.15, -3.4)).Position, glass.Position - Vector3.new(0, 0.2, 0))
		local tape = storyFolder.Cassette:Clone()
		for _, d in tape:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored, d.CanCollide = true, false
			end
		end
		tape.Parent = folder
		local slot = tv.Slot.CFrame
		hold(1.7, function(t)
			local a = TweenService:GetValue(math.clamp(t / 0.8, 0, 1), Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
			view = savedCF:Lerp(close, a)
			fov = savedFov + (50 - savedFov) * a
			local into = math.clamp((t - 0.7) / 0.8, 0, 1)
			tape:PivotTo(slot * CFrame.new(0, 0, -1.2 + 1.65 * into * into))
		end)
		tape:Destroy()
		sound("Click")
		glow = Instance.new("PointLight")
		glow.Color, glow.Range, glow.Brightness, glow.Shadows = Color3.fromRGB(170, 215, 190), 12, 2, false
		glow.Parent = glass
		local savedColor, savedMaterial = glass.Color, glass.Material
		glass.Material, glass.Color = Enum.Material.Neon, Color3.fromRGB(95, 120, 108)
		hold(0.5, function(t)
			view = close * CFrame.new(0, 0, -1.6 * t)
		end)
		glass.Material, glass.Color = savedMaterial, savedColor

		-- 2. the world on the tape
		local set = storyFolder.WellSet:Clone()
		set:PivotTo(ORIGIN)
		set.Parent = folder
		local stand = part(folder, "Rope", Vector3.new(0.12, 8, 0.12), Color3.fromRGB(150, 128, 88), Enum.Material.Fabric)
		local deep = newLamp(folder)
		deep.power = 1.6
		deep.light.Range = 16
		local drop, sway = 0, 0
		local function rope(now)
			local x = sway * math.sin(now * 3)
			local y = 8.3 - drop
			deep.place(ORIGIN * CFrame.new(x, y - 0.5, 0))
			deep.flicker(now, 50)
			stand.Size = Vector3.new(0.12, math.max(0.2, drop), 0.12)
			stand.CFrame = ORIGIN * CFrame.new(x / 2, 8.3 - drop / 2, 0)
		end
		local candles = {}
		for _, p in set:GetChildren() do
			if p.Name == "CandleFlame" then
				table.insert(candles, p)
			end
		end
		table.sort(candles, function(a, b)
			local p, q = ORIGIN:PointToObjectSpace(a.Position), ORIGIN:PointToObjectSpace(b.Position)
			return math.atan2(p.X, p.Z) < math.atan2(q.X, q.Z)
		end)
		local function snuff(share) -- how much of the ring of candles has gone out, one after another
			for i, c in candles do
				c.Transparency = if i <= share * #candles then 1 else 0
			end
		end
		for i = 1, 7 do
			workers[i] = newWorker(folder, i)
			workers[i].lamp.light.Shadows = i == 1 or i == 7
		end
		grade = Instance.new("ColorCorrectionEffect")
		grade.Saturation, grade.Contrast, grade.Brightness = -0.5, 0.22, 0.05
		grade.TintColor = Color3.fromRGB(222, 236, 208)
		grade.Parent = Lighting
		screen = newScreen()
		screen.osd.Text, screen.date.Text = "PLAY", "SEP 18 1973"
		sound("Hiss")
		for _, w in workers do
			w.sway = 0.05
		end
		drop = 1.2
		rope(os.clock())
		view, fov = look(Vector3.new(0.6, 5.2, 2.6), Vector3.new(-4.4, 5.5, -4.6)), 46
		sound("Hum")
		fade("Hum", 0.9, 2)
		static(0.8)

		-- SHOT 1: along the hoods. They hum
		sound("Voice")
		shake = 0.45
		say("ELIAS: The ritual. Seven lamps. Seven names.")
		hold(3.4, function(t)
			rope(os.clock())
			view = look(Vector3.new(0.6, 5.2, 2.6), Vector3.new(-4.4 + 1.3 * t, 5.5, -4.6 - 0.5 * t))
		end)
		static(0.12)
		-- SHOT 1b: the whole circle. Arms up, the chant, then they kneel as the lamp goes into the well
		sound("Chant")
		fade("Chant", 0.5, 1.5)
		shake = 0.6
		fov = 62
		local louder = false
		hold(8.6, function(t)
			rope(os.clock())
			view = look(Vector3.new(1.5 - 0.2 * t, 7.6, 13 - 0.12 * t), Vector3.new(0, 3.1, 0))
			local kneel = TweenService:GetValue(math.clamp((t - 4.6) / 1.5, 0, 1), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
			for _, w in workers do
				w.reach = math.clamp((t - 0.5) / 1.4, 0, 1)
				w.sway = 0.05 + 0.04 * math.clamp(t / 3, 0, 1)
				w.kneel = kneel
				w.lean = 0.22 * kneel
			end
			if t > 2 then
				say("THE SEVEN: Take our light. Stay below.")
			end
			if t > 4.6 and not louder then
				louder = true
				fade("Chant", 1.1, 4)
			end
			drop = 1.2 + math.max(0, t - 4.2) * 1.6
			snuff(math.clamp((t - 5) / 7, 0, 1))
		end)
		static(0.15)
		-- SHOT 2: down the shaft
		say("THE SEVEN: Take our light. Stay below.")
		sway = 0.25
		hold(3, function(t)
			drop = 8 + t * 3
			rope(os.clock())
			view = look(Vector3.new(1.4, 7.6 - 0.2 * t, 2.6), Vector3.new(0, -9, 0))
			fov = 58
		end)
		-- SHOT 3: it takes the rope
		for _, name in { "Chant", "Hum" } do -- every voice stops at once
			if sounds[name] then
				sounds[name]:Stop()
			end
		end
		sound("Rope")
		shake = 2.4
		say("ELIAS: Something has the rope!")
		sway = 0
		hold(1.1, function(t)
			drop = 17 + 30 * t
			rope(os.clock())
			deep.power = math.max(0, 1.6 - 4 * t)
			view = look(Vector3.new(1.4, 7.2, 2.6), Vector3.new(0, -9, 0))
		end)
		deep.set(false)
		static(0.2)
		view, fov = look(Vector3.new(-1.2, 6.2, 12.6), Vector3.new(0, 3.6, 0)), 58
		say("ELIAS: Don't break the circle! Don't let them go out!")
		local order, outAt = { 4, 2, 6, 3, 5, 7 }, 0.5
		local gone = 0
		shake = 1.6
		hold(3.1, function(t)
			rope(os.clock())
			snuff(0.5 + t / 4)
			if gone < #order and t > outAt + gone * 0.4 then
				gone += 1
				workers[order[gone]].lamp.set(false)
				sound("LampOut")
			end
			for _, w in workers do
				w.sway = 0
				w.kneel = math.clamp(1 - (t - 0.2 - w.seed * 0.06) / 0.7, 0, 1) -- they scramble up
				w.lean = math.sin(t * 5 + w.seed) * 0.05
				w.reach = math.max(0, 1 - t / 1.5) -- the arms come down: it has gone wrong
			end
		end)
		local function lit(position, color, range, brightness)
			local p = part(folder, "FilmLight", Vector3.one * 0.2, Color3.new(), Enum.Material.SmoothPlastic)
			p.Transparency = 1
			p.CFrame = ORIGIN * CFrame.new(position)
			local l = Instance.new("PointLight")
			l.Color, l.Range, l.Brightness, l.Shadows = color, range, brightness, false
			l.Parent = p
			return p
		end
		-- SHOT 4: one lamp left. That worker turns their head and looks at you
		say("")
		shake = 0.5
		for _, w in workers do
			w.lean, w.kneel, w.reach = 0, 0, 0
		end
		snuff(1)
		local stare = lit(Vector3.new(3.4, 5.4, 6.2), Color3.fromRGB(255, 196, 130), 8, 0)
		hold(2.6, function(t)
			local k = math.clamp((t - 0.5) / 0.9, 0, 1)
			workers[1].look = k
			stare.PointLight.Brightness = 2.2 * k
			view = look(Vector3.new(-1.2 + 2.4 * k, 6.2 - 0.5 * k, 12.6 - 2.6 * k), Vector3.new(5.6 * k, 3.9 + 2.2 * k, 3.1 * k))
			fov = 58 - 20 * k
			workers[1].stare(t > 1.5)
		end)
		workers[1].lamp.set(false)
		stare:Destroy()
		sound("LampOut")
		hold(0.8, function(t) -- the picture sinks into the dark, no cut
			screen.blank.BackgroundTransparency = 1 - 0.98 * math.clamp(t / 0.45, 0, 1)
		end)

		-- SHOT 5 to 7: the robes are empty. The seven rise, are dragged together and become him (TapeFormation)
		pup = Formation.play({
			blank = function(n) -- 1 = black .. 0 = the whole picture
				screen.blank.BackgroundTransparency = 1 - n
			end,
			noise = function(n)
				screen.noise = n
			end,
			folder = folder, origin = ORIGIN, workers = workers, lit = lit, hold = hold, say = say,
			sound = sound, fade = fade, look = look, reduced = reduced,
			stop = function(name)
				if sounds[name] then
					sounds[name]:Stop()
				end
			end,
			view = function(cf, f)
				view, fov = cf, f
			end,
			colour = function(n)
				grade.Saturation = -0.5 + n
			end,
			shake = function(n)
				shake = n
			end,
			puppet = function()
				pup = Puppet.new("TapeFigure")
				return pup
			end,
		})
		if not pup then
			return
		end
		-- SHOT 8: a cut. He has not moved, and he is right there
		static(0.14)
		say("")
		shake = 0.5
		view, fov = look(Vector3.new(0.8, 2.4, 12.4), Vector3.new(-0.2, 4.2, 0)) * E(0, 0, 0.16), 60
		lit(Vector3.new(0.2, 3.5, 11.5), Color3.fromRGB(255, 196, 130), 13, 1.6)
		hold(1.1, function(t)
			pup:place(ORIGIN * CFrame.new(0.3, -8.4, 9.1) * CFrame.Angles(0, math.pi, 0))
			pup:clear()
			pup:aimHead(camera.CFrame.Position, 0.5)
			screen.noise = 0.15 + 0.3 * t
		end)
		static(0.45)

		-- 3. back in the cellar. The glass is black
		for _, w in workers do
			w.lamp.light.Enabled = false
		end
		if sounds.Hiss then
			sounds.Hiss:Stop()
		end
		sound("Click")
		screen.gui:Destroy()
		screen = nil
		grade.Enabled = false
		glow.Enabled = false
		shake = 0.15
		view, fov = close, 50
		hold(1.5)
		finished = true
	end)

	RunService:UnbindFromRenderStep(STEP)
	if screen then
		screen.gui:Destroy()
	end
	if grade then
		grade:Destroy()
	end
	if glow then
		glow:Destroy()
	end
	if pup then
		pup:destroy()
	end
	folder:Destroy()
	for g in hidden do
		if g.Parent then
			g.Enabled = true
		end
	end
	ProximityPromptService.Enabled = true
	if root and root.Parent then
		root.Anchored = false
	end
	camera.FieldOfView = savedFov
	camera.CameraType = Enum.CameraType.Custom
	running = false
	done:FireServer(finished)
	if not ok and err ~= "stopped" then
		warn("[TapeScene] " .. tostring(err))
	end
	-- "Don't turn around": one step behind you, and nobody there
	if finished and root and root.Parent then
		task.wait(1.1)
		for i = 1, 2 do
			local spot = Instance.new("Attachment")
			spot.WorldPosition = root.Position - root.CFrame.LookVector * (7 - i * 1.5) - Vector3.new(0, 2, 0)
			spot.Parent = workspace.Terrain
			local s = Instance.new("Sound")
			s.SoundId, s.Volume, s.PlaybackSpeed, s.RollOffMaxDistance = SOUNDS.Step.Id, SOUNDS.Step.Volume, SOUNDS.Step.Speed, 40
			s.Parent = spot
			s:Play()
			Debris:AddItem(spot, 0.45) -- the file is a loop of steps: one footfall
			task.wait(0.75)
		end
	end
end

player:GetAttributeChangedSignal("WatchingTape"):Connect(function()
	if player:GetAttribute("WatchingTape") then
		play()
	end
end)
