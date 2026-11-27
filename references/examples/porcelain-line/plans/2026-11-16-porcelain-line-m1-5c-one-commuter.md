# Porcelain Line M1.5c: One Commuter — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every passenger is the same uniform porcelain commuter, and each one is busy: on a phone, reading a book or a newspaper, holding a cup, checking a watch, or dozing, with small normal glances. The six M1 anomalies become clear "activity gone wrong" tells. Upside-Down Paper replaces Wrong Season, and In Sync replaces Seat Shuffle.

**Architecture:**
- A pure `Activity` module turns `(kind, t, seed)` into a pose frame: neck angles, plus a reach direction and elbow bend for each arm. The client's PassengerVisuals plays it on a new `activity` layer in `Pose`, which sits between `base` and the anomaly `overrides`.
- Time comes from `workspace:GetServerTimeNow()`. Two passengers with the same kind and seed therefore move as one, which is what In Sync uses.
- The server picks the activities at dress time (`CarBuilder:setActivity`) and welds the prop to the right hand.
- The new commuter comes through the M1 pipeline: ForgeGUI A-pose, `forge_import.py`, Auto Setup R15+, then `normalize_commuter.luau` as variant `U`.

**Tech Stack:** Luau, Lune unit tests (`bash tools/test.sh`), Studio specs (`_Tools.run_specs`), ForgeGUI, Open Cloud.

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md` (§4, §5, §6, §13 M1.5c)

## Global Constraints

- Uniform: a charcoal-grey overcoat over a grey suit, a white shirt, no tie, and a lanyard ID badge. The porcelain head has a sculpted brow, nose ridge and eye hollows, but no eyes or mouth. Normal height. No clipping and no bare patches.
- Not KEXO's clerk: no black suit, no red tie, no bald man in a black suit.
- None of their named anomalies (TEA REFLECTION, CHESS, COFFEE, CLOCK...). Our tells are our own.
- Variety comes from activities and props, not outfits. Normal passengers fidget, so movement alone is never the tell.
- Every tell reads at phone size (844 px wide).
- Original content only. Studio MCP only. Never touch `Workspace._LookTest` except to clone. Never publish.

## Review Focus

1. A passenger that dies (spasm) or is revealed must stop its activity: the death and the lunge must not fight the activity layer.
2. A standing passenger (Stand Up, the collapse) must not run seated arm poses.
3. In Sync must stay in phase across a car re-dress and for late joiners. That holds because the time is server time, not local `os.clock`.
4. Props must never stop a bullet (CanQuery false) and must leave with their passenger.
5. A car with 4 passengers must still get 4 different activities (6 kinds), and `assign` must stay deterministic for a given seed.

---

### Task 1: The uniform commuter

**Files:** `assets/manifest.json`, `assets/rbxm/commuter_u.b64`; Studio `ServerStorage.Assets.Commuters.Commuter_U`; `src/shared/Config.luau` (`COMMUTER_VARIANTS = { "U" }`); `tests/unit/config.spec.luau`.

- [ ] Config test first: `COMMUTER_VARIANTS` is exactly `{ "U" }` (one uniform). Run it and see it fail.
- [ ] Poll the ForgeGUI job `pl-m15c-commuter-uniform-1`. Then run:
  - `forge_import.py commuter_u <glb> y 1.78 --tris 18000`;
  - `fetch_slim_b64.sh commuter_u=<id>`;
  - `make_load_payload.py Workspace._RigWork commuter_u`, then send it.
- [ ] Read its colour map, rename it to `Commuter_U`, then run `auto_setup_avatar` (Development, R15+) and poll for `Commuter_U_autosetup`.
- [ ] `normalize_commuter.luau` with `variant = "U"` and the colour map, then `add_death_face.luau` and `add_front_cue.luau`.
  - Remove the old A, B and C templates only after U passes `Commuters.spec`. They stay in git history; the place keeps `_LookTest`.
- [ ] Set `COMMUTER_VARIANTS = { "U" }`. Run the tests and the Studio specs.
  - Screenshot: `commuter-u-lineup` (three seated).
  - Commit.

### Task 2: Activity (pure)

**Files:** Create `src/shared/Activity.luau` and `tests/unit/activity.spec.luau`. Modify `src/shared/Config.luau` (`ACTIVITY` timings).

**Interfaces:**
- `Activity.KINDS = { "phone", "book", "newspaper", "cup", "watch", "doze" }`.
- `Activity.PROPS = { phone = true, book = true, newspaper = true, cup = true }`.
- `Activity.assign(rng, count) -> { string }`: `count` different kinds (count ≤ 6), shuffled by `rng`.
- `Activity.at(kind, t, seed, cfg) -> Frame`, where:
  - `Frame = { neck = { pitch, yaw, roll }, right = Arm?, left = Arm? }`;
  - `Arm = { dir = { x, y, z }, elbow = number }`;
  - `dir` is a unit vector in the rig's root space (x right, y up, -z forward);
  - `nil` keeps that arm's base pose.
- Glances (fidgets): every 4-9 s (seeded), every kind except doze turns its head by up to ±0.6 rad of yaw for 0.8-1.6 s, eased in and out.

- [ ] **Step 1: failing tests** (`tests/unit/activity.spec.luau`):
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local Rng = require("../../src/shared/Rng")
local Activity = require("../../src/shared/Activity")

local function len(v)
	return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)
end

T.test("assign gives every passenger a different activity", function()
	for seed = 1, 50 do
		local kinds = Activity.assign(Rng.new(seed), 4)
		T.eq(#kinds, 4, "four kinds")
		local seen = {}
		for _, k in kinds do
			T.ok(table.find(Activity.KINDS, k) ~= nil, "valid kind " .. k)
			T.ok(not seen[k], "no repeat " .. k)
			seen[k] = true
		end
	end
	local a, b = Activity.assign(Rng.new(9), 3), Activity.assign(Rng.new(9), 3)
	T.eq(table.concat(a, ","), table.concat(b, ","), "same seed, same kinds")
end)

T.test("every frame is well formed", function()
	for _, kind in Activity.KINDS do
		for i = 0, 600 do
			local f = Activity.at(kind, i * 0.1, 77, Config)
			T.ok(type(f.neck.pitch) == "number" and type(f.neck.yaw) == "number" and type(f.neck.roll) == "number", kind .. " neck")
			for _, arm in { f.right, f.left } do
				if arm then
					T.near(len(arm.dir), 1, 0.05, kind .. " unit reach")
					T.ok(arm.elbow >= 0 and arm.elbow <= 2.6, kind .. " elbow " .. arm.elbow)
				end
			end
		end
	end
end)

T.test("same kind, seed and time give the same frame; another seed differs", function()
	local differs = false
	for i = 0, 300 do
		local t = i * 0.1
		local a, b = Activity.at("book", t, 5, Config), Activity.at("book", t, 5, Config)
		T.eq(a.neck.yaw, b.neck.yaw, "in sync")
		if Activity.at("book", t, 6, Config).neck.yaw ~= a.neck.yaw then
			differs = true
		end
	end
	T.ok(differs, "a different seed glances at other times")
end)

T.test("passengers glance around, but never too far", function()
	for _, kind in { "phone", "book", "newspaper", "cup", "watch" } do
		local moved, maxYaw = false, 0
		for i = 0, 200 do
			local y = Activity.at(kind, i * 0.1, 31, Config).neck.yaw
			moved = moved or math.abs(y) > 0.15
			maxYaw = math.max(maxYaw, math.abs(y))
		end
		T.ok(moved, kind .. " glances within 20 s")
		T.ok(maxYaw <= 0.95, kind .. " glance stays human (" .. maxYaw .. ")")
	end
end)

T.test("each activity has its own beat", function()
	local sip, look = false, false
	for i = 0, 300 do
		local t = i * 0.1
		local c = Activity.at("cup", t, 12, Config)
		sip = sip or (c.right ~= nil and c.right.elbow > 2.0)
		look = look or Activity.at("watch", t, 12, Config).left ~= nil
	end
	T.ok(sip, "the cup comes up to sip within 30 s")
	T.ok(look, "the watch gets checked within 30 s")
	for i = 0, 300 do
		T.ok(Activity.at("doze", i * 0.1, 3, Config).neck.pitch < -0.1, "a dozer's head stays down")
	end
	T.ok(Activity.at("phone", 1, 1, Config).neck.pitch < -0.3, "looking down at the phone")
end)

T.finish()
```
  Run: expect a failure requiring `Activity`.
- [ ] **Step 2:** Implement `Activity` with seeded event schedules: a pure integer hash of `(seed, k)` and a cumulative walk from 0 to t, so every function of t stays pure. Add `Config.ACTIVITY`. Run: `ALL LOCAL TESTS PASS`. Commit.

### Task 3: The activity layer on the client

**Files:** Modify `src/shared/Pose.luau`, `tests/studio/Pose.spec.luau` and `src/client/PassengerVisuals.luau`.

**Interfaces:**
- `Pose:setActivity(name, rot, offset?)` and `Pose:clearActivity()`. `transformOf` picks overrides, then activity, then base.
- PassengerVisuals, every PreSimulation, for a rig that has `Pose == "Seated"`, is not `Dead` and is not `Reveal`:
  - It reads `Activity` and `ActivitySeed`, and computes `Activity.at(kind, GetServerTimeNow(), seed)`.
  - It sets the neck (`CFrame.Angles(pitch, yaw, roll)` on top of the base neck).
  - It sets each given arm: shoulder = `Pose.rotationBetween(bindDir, dir)`, elbow = `CFrame.Angles(elbow, 0, 0)`.
  - It clears the activity layer otherwise.

- [ ] Pose.spec first: an activity rotation wins over base, an override wins over activity, and `clearActivity` restores base. Run it and see it fail. Implement. Run it and see it pass.
- [ ] PassengerVisuals wiring. Push. Studio specs green.

### Task 4: Props and server activities

**Files:** Modify `src/server/CarBuilder.luau`, `src/server/AnomalyHost.luau`, `src/shared/CarSpec.luau` (`GRIPS`) and `tests/studio/CarBuilder.spec.luau`. Studio `ServerStorage.Assets.Models.prop_phone/prop_book/prop_cup/prop_newspaper`.

**Interfaces:**
- `CarBuilder:setActivity(model, kind, seed, flip?)` sets the attributes `Activity`, `ActivitySeed` and `PropFlipped`. It replaces the model's `Prop` child with a clone of `prop_<kind>`, welded to `RightHand` at `CarSpec.GRIPS[kind]`, turned 180° about the prop's facing axis when `flip`. The prop has CanQuery, CanCollide and CanTouch all false.
- `dress` assigns `Activity.assign(rng, count)` with a seed per passenger.
- `ctx.setActivity(model, kind, seed, flip?)` and `ctx.activityOf(model) -> (kind, seed)` in `AnomalyHost.context`.

- [ ] CarBuilder.spec first:
  - after `dress`, every passenger has a valid, distinct `Activity` and a numeric `ActivitySeed`;
  - prop kinds have exactly one `Prop` welded to `RightHand` with CanQuery false;
  - `setActivity(m, "doze")` removes the prop;
  - `setActivity(m, "newspaper", 1, true)` sets `PropFlipped`.

  Run it and see it fail.
- [ ] Props:
  - ForgeGUI jobs `pl-m15c-prop-phone-1`, `pl-m15c-prop-book-1` and `pl-m15c-prop-cup-1` go through `forge_import.py` (phone `max 0.15`, book `max 0.22`, cup `y 0.15`, `--tris 3000`).
  - The newspaper is two thin parts with the ForgeGUI spread image (`pl-m15c-newspaper-spread-1`, uploaded with `upload_images.py`) on the front face. The front shows the masthead, so upside down reads at once.
  - Build them with a `tools/studio/build_props.luau` tool.
- [ ] Implement, push, and tune `GRIPS` with seated screenshots: `activity-phone`, `activity-book`, `activity-paper`, `activity-cup`. Commit.

### Task 5: The anomalies as clear tells

**Files:**
- Create `src/shared/Anomalies/UpsideDownPaper.luau` and `src/shared/Anomalies/InSync.luau`.
- Delete `WrongSeason.luau` and `SeatShuffle.luau`, and their `SHUFFLE_*` config.
- Modify `OverTurn.luau`, `tests/unit/anomalies.spec.luau` and `tests/studio/AnomalyHost.spec.luau`.

- **Upside-Down Paper** (props, difficulty 1, server): `ctx.setActivity(ctx.fake, "newspaper", <seed>, true)`. The fake reads a newspaper held upside down, and the masthead and photo are upside down. Other passengers may read the right way up.
- **In Sync** (behaviour, difficulty 2, server):
  - Pick another passenger: `ctx.activityOf(partner)`, then `ctx.setActivity(ctx.fake, kind, seed)`.
  - The fake copies that passenger's activity exactly in phase: every page, sip and glance happens at the same moment.
  - `requires = { minPassengers = 2 }`, which every car meets.
- **Over-Turn:** the head now turns slowly, over `OVERTURN_TURN` = 1.6 s, to face the window behind, after a seeded 2-8 s delay. It stays there while the hands keep up the activity.
- **Long Reach**, **Tracker** and **Stand Up** keep their mechanics. Their overrides beat the activity layer, so they read against a busy car.

- [ ] Tests first (`anomalies.spec`):
  - the catalog holds exactly LongReach, OverTurn, StandUp, Tracker, UpsideDownPaper and InSync;
  - UpsideDownPaper and InSync are server-side;
  - group and difficulty as above;
  - early cars still have at least 3 easy anomalies.

  Run them and see them fail.
- [ ] Implement, push, run the Studio specs, then run the timeout check (12/12).
- [ ] Screenshots: `tell-paper` and `tell-insync` (two frames 2 s apart, both matching). Commit.

### Task 6: End to end

- [ ] Play: three cars, a kill, a wrong shot, and a timeout. Console clean.
- [ ] Phone sheet `docs/qa/2026-11-16-one-commuter-sheet.jpg`. Save the place. Commit.

## Spec coverage

- §6 uniform: Task 1.
- §6 variety and fidgets: Tasks 2-4.
- §5 and §13 reworked anomalies: Task 5.
- §4 one fake per car: unchanged.

Not here: reflection anomalies and special cars (M2), the brake sway (M2).
