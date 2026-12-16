-- TapeFormation (ModuleScript, child of TapeSceneClient): the end of the cassette. The seven BECOME the Lamplighter.
-- The seven are real bodies (ReplicatedStorage.Story.TapeSoul) playing one movement made in Blender, baked into TapeSouls.
--   0-7 s  they rise, heads hanging, and reach   7.6 s  all pulled at once   10 s  a pile   11-18 s  they climb into his shape
--   two are his legs, two his body, two his arms, the last climbs to the top and is his head. Then black smoke, then him.
-- He is the game's own model (ConductorPuppet), never redesigned. Runs on one screen only, inside TapeSceneWorld.
-- Change the movement: projects/roblox/assets/souls/animate.py, run it with "bake", paste the result in TapeSouls.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ContentProvider = game:GetService("ContentProvider")
local EncodingService = game:GetService("EncodingService")

local START, MERGE, REVEAL = 0.6, 21.2, 17.4 -- seconds: where the movement starts and ends, then him
local STAND = Vector3.new(0, 0, 4) -- where he ends up standing (the well is at 0, the camera at +Z)

local E = CFrame.Angles
local PALE, BLACK = Color3.fromRGB(206, 220, 220), Color3.fromRGB(5, 5, 6)
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local NEON = Enum.Material.Neon
-- when each of the seven goes black (legs first, head last), in the order of TapeSceneClient's ANGLES
local DARK = { 14.4, 16.4, 15.4, 17.8, 15.8, 16.6, 14.7 }
-- the camera: time, from, at, field of view
local SHOTS = {
	{ 0, Vector3.new(0.9, 5, 13.2), Vector3.new(0, 2.6, 0), 58 },
	{ 6.5, Vector3.new(0.3, 4.2, 12.2), Vector3.new(0, 3.8, 0), 56 },
	{ 9, Vector3.new(0.2, 3.4, 12.6), Vector3.new(0, 3.8, 2), 58 },
	{ 12.2, Vector3.new(-3, 2.3, 11.9), Vector3.new(0, 4.3, 4), 56 },
	{ 16.2, Vector3.new(2.6, 2.5, 12.2), Vector3.new(0, 6.3, 4), 62 },
	{ 20.3, Vector3.new(0.5, 3.4, 13.7), Vector3.new(0, 6.2, 4), 70 },
}

local function ramp(v, a, b) -- 0 before a, 1 after b, smooth between
	local x = math.clamp((v - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)
end
local function mix(a, b, k)
	return a + (b - a) * k
end
local function keys(...)
	local list = {}
	local v = { ... }
	for i = 1, #v, 2 do
		table.insert(list, NumberSequenceKeypoint.new(v[i], v[i + 1]))
	end
	return NumberSequence.new(list)
end

-- ===== the baked movement (animate.py writes it). Per soul: FRAMES body frames at 15 a second, then FRAMES/2 cloth frames.
-- body frame: 21 turns (u32: which part is biggest, then the other three in 10 bits), hips x y z (i16, 1/1000 stud),
-- 10 stretches (byte: 0.9 + b/100), jaw (byte: degrees * 3), 0. cloth frame: 18 turns
local FRAMES, RATE = 318, 15
local CLOTH = FRAMES / 2
local TURNS = {
	"Hips", "Spine", "Chest", "Neck", "Head", "ClavL", "ArmL", "ForeL", "HandL", "FingL", "ClavR", "ArmR", "ForeR",
	"HandR", "FingR", "LegL", "ShinL", "FootL", "LegR", "ShinR", "FootR",
}
local STRETCH = { -- bone -> which stretch moves it away from its parent
	Spine = 1, Chest = 1, Neck = 1, Head = 2, ArmBL = 3, ForeL = 3, ForeBL = 4, HandL = 4, LegBL = 5, ShinL = 5, ShinBL = 6, FootL = 6,
	ArmBR = 7, ForeR = 7, ForeBR = 8, HandR = 8, LegBR = 9, ShinR = 9, ShinBR = 10, FootR = 10,
}
local BODY_SIZE, CLOTH_SIZE = #TURNS * 4 + 18, 18 * 4
local SOUL_SIZE = FRAMES * BODY_SIZE + CLOTH * CLOTH_SIZE
local ROOT2 = math.sqrt(0.5)
local data -- buffer

local function load()
	if not data then
		local text = ""
		for i = 1, #script.TapeSouls:GetChildren() do
			text ..= require(script.TapeSouls["Part" .. i])
		end
		data = EncodingService:Base64Decode(buffer.fromstring((text:gsub("%s", ""))))
	end
	return data
end
local function turnAt(b, at)
	local v = buffer.readu32(b, at)
	local big = bit32.rshift(v, 30)
	local p = (bit32.band(bit32.rshift(v, 20), 1023) / 511.5 - 1) * ROOT2
	local q = (bit32.band(bit32.rshift(v, 10), 1023) / 511.5 - 1) * ROOT2
	local r = (bit32.band(v, 1023) / 511.5 - 1) * ROOT2
	local w = math.sqrt(math.max(0, 1 - p * p - q * q - r * r))
	if big == 0 then
		return CFrame.new(0, 0, 0, w, p, q, r)
	elseif big == 1 then
		return CFrame.new(0, 0, 0, p, w, q, r)
	elseif big == 2 then
		return CFrame.new(0, 0, 0, p, q, w, r)
	end
	return CFrame.new(0, 0, 0, p, q, r, w)
end

local FLIP = E(0, math.pi, 0) -- the model was imported facing -Z, the movement is authored facing +Z
local function newSoul(parent, index)
	local b = load()
	local model = ReplicatedStorage.Story.TapeSoul:Clone()
	local root, body, shroud = model.RootPart, model.Body, model.Shroud
	local bones = {}
	for _, d in root:GetDescendants() do
		if d:IsA("Bone") then
			bones[d.Name] = d
		end
	end
	local rest = {}
	for name, d in bones do
		local cf = d.CFrame
		local up = d.Parent
		while up:IsA("Bone") do
			cf = up.CFrame * cf
			up = up.Parent
		end
		rest[name] = FLIP * cf
	end
	local moves = {} -- everything that does not change between frames, worked out once
	local function move(name, turn, cloth)
		local d, r = bones[name], rest[name]
		local away = if STRETCH[name] then r.Position - rest[d.Parent.Name].Position else nil
		table.insert(moves, { bone = d, r = r.Rotation, inv = r.Rotation:Inverse(), away = away, k = STRETCH[name], turn = turn, cloth = cloth })
	end
	for i, name in TURNS do
		move(name, i, false)
	end
	for i = 0, 17 do
		move("Cl" .. i // 3 .. i % 3, i + 1, true)
	end
	for _, name in { "ArmBL", "ForeBL", "LegBL", "ShinBL", "ArmBR", "ForeBR", "LegBR", "ShinBR" } do
		move(name)
	end
	move("Jaw")
	local jaw = moves[#moves]
	local HIPS = rest.Hips.Position
	-- burial wraps under the gown: whatever the cloth does, they are never bare
	local wraps = {}
	for _, w in {
		{ "Skirt", "Hips", Vector3.new(0, 2.82, 0.02), Vector3.new(1.2, 1.55, 0.95) },
		{ "Torso", "Spine", Vector3.new(0, 3.85, 0.02), Vector3.new(1.08, 1.5, 0.86) },
	} do
		local p = ReplicatedStorage.Story.Cultist[w[1] ]:Clone()
		p.Name, p.Size, p.Material, p.Anchored, p.CastShadow = "Wrap", w[4], Enum.Material.Fabric, true, false
		p.Parent = model
		table.insert(wraps, { p = p, bone = w[2], at = CFrame.new(w[3]) * FLIP })
	end
	model.Parent = parent

	local start = (index - 1) * SOUL_SIZE
	local function body_(f)
		local at, o = start + f * BODY_SIZE, { turn = {}, k = {} }
		for i = 1, #TURNS do
			o.turn[i] = turnAt(b, at + i * 4 - 4)
		end
		at += #TURNS * 4
		o.p = Vector3.new(buffer.readi16(b, at), buffer.readi16(b, at + 2), buffer.readi16(b, at + 4)) / 1000
		for i = 1, 10 do
			o.k[i] = buffer.readu8(b, at + 5 + i) / 100 - 0.1
		end
		o.jaw = math.rad(buffer.readu8(b, at + 16) / 3)
		return o
	end
	local function cloth_(f)
		local at, o = start + FRAMES * BODY_SIZE + f * CLOTH_SIZE, {}
		for i = 1, 18 do
			o[i] = turnAt(b, at + i * 4 - 4)
		end
		return o
	end
	local function reader(read, rate, count)
		local f, a, z = -1, nil, nil
		return function(t)
			local x = math.clamp(t * rate, 0, count - 1.001)
			local now = math.floor(x)
			if now ~= f then
				a = if now == f + 1 and z then z else read(now)
				z = read(now + 1)
				f = now
			end
			return a, z, x - now
		end
	end
	local bodyAt, clothAt = reader(body_, RATE, FRAMES), reader(cloth_, RATE / 2, CLOTH)

	local soul = { model = model, chest = bones.Chest, root = root }
	local shown, shade = -1, -1
	function soul.pose(origin, t)
		local a, z, u = bodyAt(t)
		local c, d, v = clothAt(t)
		local hips = a.p:Lerp(z.p, u)
		root.CFrame = origin * CFrame.new(hips - HIPS) * FLIP
		local pelvis = origin * CFrame.new(hips) * a.turn[1]:Lerp(z.turn[1], u) * CFrame.new(-HIPS)
		local spine = rest.Spine.Position
		local waist = pelvis * CFrame.new(spine + (spine - HIPS) * mix(a.k[1], z.k[1], u)) * a.turn[2]:Lerp(z.turn[2], u) * CFrame.new(-spine)
		for _, w in wraps do
			w.p.CFrame = (if w.bone == "Hips" then pelvis else waist) * w.at
		end
		for _, m in moves do
			local turn = CFrame.identity
			if m.cloth then
				turn = c[m.turn]:Lerp(d[m.turn], v)
			elseif m.turn then
				turn = a.turn[m.turn]:Lerp(z.turn[m.turn], u)
			elseif m == jaw then
				turn = E(mix(a.jaw, z.jaw, u), 0, 0)
			end
			if m.k then
				turn += m.away * mix(a.k[m.k], z.k[m.k], u)
			end
			m.bone.Transform = m.inv * turn * m.r
		end
	end
	function soul.look(show, dark) -- show: 0 not there .. 1. dark: 0 pale .. 1 black
		if math.abs(show - shown) > 0.02 or math.abs(dark - shade) > 0.02 or (show ~= shown and (show == 0 or show == 1)) then
			shown, shade = show, dark
			body.Color, shroud.Color = PALE:Lerp(BLACK, dark), PALE:Lerp(BLACK, dark)
			body.Transparency = 1 - show
			for _, w in wraps do
				w.p.Color, w.p.Transparency = shroud.Color, 1 - show
			end
			shroud.Transparency = 1 - show * mix(0.85, 0.6, dark)
		end
	end
	soul.look(0, 0)
	return soul
end

-- ===== a face under his skin (ReplicatedStorage.Story.TapeFace: a person's face under stretched cloth) =====
local function newFace(parent, scale)
	local model = ReplicatedStorage.Story.TapeFace:Clone()
	model:ScaleTo(scale)
	local part = model.Face
	local skin = part:FindFirstChildWhichIsA("Bone")
	local jaw, mouth = skin.Jaw, skin.Mouth
	local turn = jaw.CFrame.Rotation -- (skin is level)
	local base = skin.CFrame.Rotation * turn
	local lip = skin.CFrame.Rotation
	model.Parent = parent
	local face = {}
	-- cf: the skin it presses through, facing out (-Z). push: 0 inside .. 1. open: the mouth
	function face.pose(cf, push, open)
		part.CFrame = cf * CFrame.new(0, 0, mix(0.62, 0, push) * scale)
		part.Transparency = if push > 0.03 then 0 else 1
		jaw.Transform = base:Inverse() * E(-math.rad(27) * open, 0, 0) * base
		mouth.Transform = lip:Inverse() * CFrame.new(0, -0.043 * open * scale, 0.18 * open * scale) * lip
	end
	face.pose(CFrame.new(0, -400, 0), 0, 0)
	return face
end

local Formation = {}

function Formation.warm() -- fetch the bodies while the first half of the tape plays
	task.spawn(function()
		load()
		ContentProvider:PreloadAsync({ ReplicatedStorage.Story.TapeSoul, ReplicatedStorage.Story.TapeFace })
	end)
end

-- c: { folder, origin, workers, lit, hold, say, sound, fade, stop, look(from, at), view(cf, fov), shake(n),
--      reduced(), colour(n), puppet() } - see TapeSceneClient. Returns the puppet.
function Formation.play(c)
	local ORIGIN, folder = c.origin, c.folder
	local reduced = c.reduced()
	local camera = workspace.CurrentCamera

	local function box(name, size, at)
		local p = Instance.new("Part")
		p.Name, p.Size, p.CFrame, p.Transparency = name, size, ORIGIN * CFrame.new(at), 1
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Parent = folder
		return p
	end
	local function emitter(parent, props)
		local e = Instance.new("ParticleEmitter")
		e.Texture, e.LightInfluence, e.LightEmission = SMOKE, 0, 0
		e.Rotation, e.RotSpeed, e.SpreadAngle = NumberRange.new(0, 360), NumberRange.new(-20, 20), Vector2.new(180, 180)
		for k, v in props do
			e[k] = v
		end
		e.Parent = parent
		return e
	end

	-- the roof beams would cross behind him like a crucifix
	for _, d in folder:GetDescendants() do
		if d:IsA("BasePart") and (d.Name == "Beam" or d.Name == "Rope") then
			d.Transparency = 1
		end
	end
	-- the room: robes lying empty, mist on the floor, one hard light behind so everything in front of it is a shape
	for _, w in c.workers do
		w.stare(false)
		w.lamp.set(false)
		w.look, w.lean, w.kneel, w.reach, w.sway, w.fall = 0, 0, 0, 0, 0, 0 -- they still stand. The robes empty as the souls leave them
		w.dropped = true
		w.lamp.place(w.home * CFrame.new(1.1, 0.33, -1.3) * E(math.pi / 2, w.seed, 0))
	end
	local mist = ColorSequence.new(Color3.fromRGB(150, 170, 166))
	local floorMist = emitter(box("FloorMist", Vector3.new(24, 0.4, 22), Vector3.new(0, 0.5, 0)), {
		Color = mist, Size = keys(0, 4, 1, 7.5), Transparency = keys(0, 1, 0.3, 0.56, 0.7, 0.64, 1, 1),
		Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(0.1, 0.5), Rate = 28,
	})
	local backMist = emitter(box("BackMist", Vector3.new(22, 6, 1), Vector3.new(0, 4, -9)), {
		Color = mist, Size = keys(0, 6, 1, 10), Transparency = keys(0, 1, 0.3, 0.78, 0.7, 0.82, 1, 1),
		Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(0.1, 0.4), Rate = 14,
	})
	floorMist:Emit(50)
	backMist:Emit(26)
	local rim = c.lit(Vector3.new(0, 6, -10), Color3.fromRGB(176, 204, 206), 30, 8).PointLight
	local key = c.lit(Vector3.new(-6, 8, 11), Color3.fromRGB(176, 204, 206), 26, 1.8).PointLight
	rim.Shadows, key.Shadows = true, true

	local souls = {}
	for i = 1, 7 do
		souls[i] = newSoul(folder, i)
	end
	-- his smoke: black, thick, climbing with them
	local core = box("Core", Vector3.new(3, 2, 2.4), STAND + Vector3.new(0, 2, 0))
	local cloud = emitter(core, {
		Color = ColorSequence.new(Color3.fromRGB(3, 3, 4)), Size = keys(0, 0.8, 0.5, 2, 1, 3), Transparency = keys(0, 1, 0.2, 0.55, 0.6, 0.72, 1, 1),
		Lifetime = NumberRange.new(1.2, 2), Speed = NumberRange.new(0.2, 0.9), Acceleration = Vector3.new(0, 0.7, 0), Rate = 0,
	})
	local crawl = emitter(box("Crawl", Vector3.new(8, 0.3, 6), STAND + Vector3.new(0, 0.4, 0)), { -- and running over the floor
		Color = ColorSequence.new(Color3.fromRGB(3, 3, 4)), Size = keys(0, 1.5, 1, 4), Transparency = keys(0, 1, 0.3, 0.5, 1, 1),
		Lifetime = NumberRange.new(1.6, 2.6), Speed = NumberRange.new(0.2, 0.8), Rate = 0,
	})
	local centre = Vector3.new(0, 5, 3)
	local ash = emitter(box("Ash", Vector3.new(10, 8, 9), centre), { -- pale scraps of them, spiralling in
		Texture = "rbxasset://textures/particles/sparkles_main.dds", Color = ColorSequence.new(PALE), LightEmission = 0.6,
		Size = keys(0, 0.05, 0.5, 0.11, 1, 0), Transparency = keys(0, 1, 0.2, 0.35, 1, 0.5),
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, SpreadAngle = Vector2.new(25, 25),
		Lifetime = NumberRange.new(0.8, 1.2), Speed = NumberRange.new(3, 5), Rate = 0,
	})
	local heart = Instance.new("Attachment") -- what pulls them
	heart.Parent = box("Heart", Vector3.one * 0.1, centre)
	local tendrils, wisps = {}, {}
	for i, s in souls do
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = s.chest, heart
		b.Color, b.LightInfluence, b.LightEmission = ColorSequence.new(BLACK), 0, 0
		b.Width0, b.Width1, b.Segments, b.FaceCamera = 0.1, 0.03, 20, true
		b.Transparency = NumberSequence.new(1)
		b.Parent = folder
		tendrils[i] = b
		wisps[i] = emitter(s.chest, {
			Color = ColorSequence.new(Color3.fromRGB(6, 7, 8)), Size = keys(0, 0.6, 1, 2), Transparency = keys(0, 1, 0.25, 0.62, 1, 1),
			Lifetime = NumberRange.new(0.8, 1.4), Speed = NumberRange.new(0.2, 0.8), Rate = 0,
		})
	end
	-- him: hidden until the smoke is thick enough
	local pup = c.puppet()
	if not pup then
		return nil
	end
	local rig = pup.rig
	local shape = {} -- his parts by name
	for _, d in pup.model:GetDescendants() do
		if d:IsA("BasePart") then
			shape[d.Name] = d
			d.LocalTransparencyModifier = 1
		elseif d:IsA("SurfaceGui") or d:IsA("BillboardGui") then
			d.Enabled = false
		end
	end
	local lantern = pup:lantern()
	if lantern then
		lantern.Enabled = false
	end
	pup.model.Parent = folder
	local function stand()
		pup:place(ORIGIN * CFrame.new(STAND) * FLIP)
		pup:clear()
	end
	stand()
	local dark = Instance.new("Highlight") -- he is only a black shape until the smoke falls
	dark.FillColor, dark.FillTransparency, dark.OutlineTransparency = Color3.fromRGB(4, 4, 5), 0, 1
	dark.DepthMode = Enum.HighlightDepthMode.Occluded
	dark.Adornee = pup.model
	dark.Parent = folder
	local LAMP = { LanternFlame = true, LanternFrame = true, LanternGlass = true }
	local function see(lamp, modifier)
		for n, p in shape do
			if (LAMP[n] == true) == lamp then
				p.LocalTransparencyModifier = modifier
			end
		end
	end

	-- ===== 1. the seven become one =====
	c.say("ELIAS: ...What is that? What's coming out of them?")
	c.sound("LoneHum")
	c.fade("LoneHum", 0.8, 2.5)
	c.shake(0.35)
	local cues = {
		{ 4.6, function() c.say("") end },
		{ 7.55, function()
			c.sound("Torn")
			c.sound("Circle")
			c.say("ELIAS: God... it's pulling them together.")
			c.shake(1.5)
		end },
		{ 10.4, function()
			c.say("")
			c.shake(0.9)
		end },
		{ 11, function()
			c.sound("Rise")
			c.sound("Hum")
			c.fade("Hum", 0.7, 3)
			c.shake(0.55)
		end },
		{ 13, function() c.say("ELIAS: They're... climbing each other.") end },
		{ 16.5, function() c.say("") end },
		{ 19.4, function() see(false, 0) end },
	}
	local cue = 1
	local SLOW_A, SLOW_B, SLOW = 11, 17.5, 0.72 -- the climb gets more time: between A and B the movement runs at this speed
	local slowEnd = SLOW_A + (SLOW_B - SLOW_A) / SLOW
	c.hold(MERGE - START + slowEnd - SLOW_B, function(passed)
		local t = passed + START
		c.blank(0.98 * (1 - ramp(passed, 0, 1.5)))
		t = if t < SLOW_A then t elseif t < slowEnd then SLOW_A + (t - SLOW_A) * SLOW else t - (slowEnd - SLOW_B)
		for i, w in c.workers do
			w.fall = ramp(t, 1.5 + 0.16 * (i * 3 % 7), 3.1 + 0.16 * (i * 3 % 7))
		end
		while cues[cue] and t >= cues[cue][1] do
			cues[cue][2]()
			cue += 1
		end
		local shot = 1
		while shot < #SHOTS - 1 and t > SHOTS[shot + 1][1] do
			shot += 1
		end
		local a, b = SHOTS[shot], SHOTS[shot + 1]
		local k = ramp(t, a[1], b[1])
		c.view(c.look(a[2]:Lerp(b[2], k), a[3]:Lerp(b[3], k)), mix(a[4], b[4], k))
		for i, s in souls do
			s.pose(ORIGIN, t)
			local black = ramp(t, DARK[i] - 1.4, DARK[i] + 1.8)
			s.look(if t < 0.7 then 0 else 1 - ramp(t, 20.2, 21), black)
			wisps[i].Rate = 7 * ramp(t, 7.6, 9) * (1 - ramp(t, 18, 20))
			tendrils[i].Transparency = NumberSequence.new(1 - 0.65 * ramp(t, 7.5 + 0.06 * i, 8.1 + 0.06 * i) * (1 - ramp(t, 9.6, 10.6)))
			tendrils[i].CurveSize0, tendrils[i].CurveSize1 = 1.6 * math.sin(t * 1.7 + i * 2), -1.3 * math.cos(t * 1.4 + i)
		end
		local thick = 0.3 * ramp(t, 9, 12) + 0.1 * ramp(t, 13, 16) + 0.6 * ramp(t, 17, 19.3)
		local top = 4 + 7.6 * ramp(t, 10.6, 18)
		core.Size = Vector3.new(3 - 0.8 * thick, top, 2.4 - 0.6 * thick)
		core.CFrame = ORIGIN * CFrame.new(STAND + Vector3.new(0, top / 2, 0))
		cloud.Rate, crawl.Rate = 100 * thick, 14 * thick
		ash.Rate = 60 * ramp(t, 7.6, 8.6) * (1 - ramp(t, 13, 16))
		key.Brightness = mix(mix(1.8, 3, ramp(t, 9.5, 11)), 0.7, ramp(t, 14.5, 18.5))
	end)
	for i, s in souls do
		tendrils[i]:Destroy()
		s.model:Destroy()
	end

	-- ===== 2. he is there =====
	local face, belly, throat, side = newFace(folder, 1.15), newFace(folder, 0.72), newFace(folder, 0.6), newFace(folder, 0.66)
	local red = c.lit(STAND + Vector3.new(0, 7.9, 1.5), Color3.fromRGB(255, 14, 6), 5, 0).PointLight
	local torch = c.lit(STAND + Vector3.new(-0.9, 10.2, 4.6), Color3.fromRGB(190, 212, 210), 8, 0).PointLight -- finds the chest when Elias zooms
	local embers = emitter(core, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", Color = ColorSequence.new(Color3.fromRGB(150, 26, 12)), LightEmission = 0.5,
		Size = keys(0, 0.07, 1, 0), Transparency = keys(0, 0.2, 1, 1), Acceleration = Vector3.new(0, 0.8, 0),
		Lifetime = NumberRange.new(1, 2), Speed = NumberRange.new(0.1, 0.5), Rate = 6,
	})
	ash.Rate, cloud.Rate = 0, 0
	for _, name in { "Circle", "Hum", "LoneHum", "Torn", "Rise" } do
		c.stop(name)
	end
	c.sound("Full")
	-- the last of the smoke falls into him
	local fall = cloud:Clone()
	fall.Shape, fall.ShapeInOut = Enum.ParticleEmitterShape.Cylinder, Enum.ParticleEmitterShapeInOut.Inward
	fall.ShapeStyle, fall.Acceleration = Enum.ParticleEmitterShapeStyle.Surface, Vector3.zero
	fall.SpreadAngle, fall.Speed, fall.Lifetime = Vector2.zero, NumberRange.new(4, 6), NumberRange.new(0.35, 0.5)
	fall.Parent = core
	core.Size = Vector3.new(5, 11, 5)
	fall:Emit(45)
	local low = SHOTS[#SHOTS]
	local glassLit, voice = false, 0
	local from = ORIGIN * Vector3.new(-7, 1.5, 12)
	c.hold(REVEAL, function(t)
		local clear = ramp(t, 0, 0.6)
		c.shake(0.9 * (1 - clear) + 0.22)
		-- Elias zooms in on the chest, and wishes he had not
		local zoom = ramp(t, 4.1, 5.4) * (1 - ramp(t, 14.2, 16.2))
		c.view(c.look(low[2] + Vector3.new(0, 0, -0.06 * math.min(t, 8)), Vector3.new(0, mix(low[3].Y, 8.75, zoom), STAND.Z)), mix(low[4] - 0.3 * t, mix(20, 14, ramp(t, 8.6, 10.6)), zoom))
		crawl.Rate = 5
		torch.Brightness = 3 * zoom
		dark.FillTransparency = 0.8 * ramp(t, 0.25, 1.4) -- he stays almost black
		key.Brightness = 0.7 + 2 * ramp(t, 0.2, 1.4)
		see(true, if t > 0.12 then 0 else 1)
		stand()
		-- the head turns. Nothing else does
		local turn = ramp(t, 1.5, 3.2)
		pup:aimHead(from:Lerp(camera.CFrame.Position, turn), 0.22 * turn)
		local curl = math.sin(math.pi * math.clamp((t - 3.7) / 0.22, 0, 1)) -- the fingers, once
		if curl > 0 then
			for k = 1, 4 do
				for _, hand in { "L", "R" } do
					rig:setT("Knuckle" .. k .. hand, E((0.35 + 0.12 * k) * curl, 0, 0))
					rig:setT("FingerJoint" .. k .. hand, E(0.6 * curl, 0, 0))
				end
			end
		end
		local beat = math.max(0, math.sin((t - 0.8) * 2.5)) ^ 3
		red.Brightness = (if reduced then 2 else 3.6) * beat * ramp(t, 0.8, 1.6)
		c.colour(0.75 * beat * ramp(t, 0.8, 1.6)) -- the only colour on the whole tape
		-- they are still in there
		local skin = pup:pivot()
		local function press(which, x, y, z, yaw, roll, a, b, opens)
			local push = ramp(t, a, a + 1) * (1 - ramp(t, b - 1.1, b))
			push *= 1 + 0.07 * math.noise(t * 2.6, a * 9) -- it strains
			which.pose(skin * CFrame.new(x, y, z) * E(0.06, yaw, roll), push, if opens then ramp(t, a + 0.9, a + 1.9) * (1 + 0.12 * math.noise(t * 5, 3)) * (1 - ramp(t, b - 1.7, b - 0.7)) else 0)
		end
		press(belly, 0.08, 7.6, -0.28, -0.15, 0.2, 4.8, 8.6, false)
		press(side, -0.12, 8.4, -0.4, 0.2, -0.25, 5.6, 9.1, false)
		press(throat, 0.06, 9.1, -0.45, -0.1, 0.12, 6.4, 9.5, false)
		press(face, 0, 8.7, -0.55, 0, 0, 9, 14.3, true)
		if t > 10.1 and voice == 0 then
			voice = 1
			c.say("THE SEVEN: Let us out.")
			c.sound("LoneHum")
			c.fade("LoneHum", 1.2, 0.5)
		elseif t > 13.2 and voice == 1 then
			voice = 2
			c.fade("LoneHum", 0, 1.2)
			c.say("")
		end
		c.noise(0.12 + 0.75 * ramp(t, REVEAL - 0.7, REVEAL)) -- the tape starts to tear before the next picture
		if t > 16.2 and not glassLit then -- and the lamp comes on by itself
			glassLit = true
			c.sound("Click")
			local glass = shape.LanternGlass
			if glass then
				glass.Material, glass.Color, glass.Transparency = NEON, Color3.fromRGB(255, 196, 96), 0
				if glass:IsA("MeshPart") then
					glass.TextureID = ""
				end
				for _, d in glass:GetChildren() do
					if d:IsA("SurfaceAppearance") then
						d:Destroy()
					end
				end
			end
			if lantern then
				lantern.Enabled, lantern.Brightness, lantern.Range, lantern.Shadows = true, 3, 18, false
			end
		end
	end)
	dark.FillTransparency = 0.75
	c.colour(0)
	for _, e in { floorMist, backMist, crawl, embers } do
		e.Enabled = false
	end
	red.Brightness, rim.Brightness = 0, 1.5
	return pup
end

return Formation
