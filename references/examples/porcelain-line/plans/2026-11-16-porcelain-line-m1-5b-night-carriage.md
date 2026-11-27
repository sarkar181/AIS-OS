# Porcelain Line [Anomaly] M1.5b: The Night Carriage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (TJ's overnight run). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the bright white M1 car with the spec's old night carriage:
- dark teal-green painted steel;
- bottle-green worn vinyl benches;
- one yellowed tungsten lamp per seat bay with real darkness between;
- random flicker and short blackouts;
- painted car numbers;
- end doors with a window onto a dark passage and the next cars;
- a tunnel outside whose lights rush past;
- reflections of the passengers in the black windows;
- a low train rumble.

**Architecture:**
- The car template is still built by `tools/studio/build_car.luau` from `CarSpec`, and the server still re-dresses one car.
- New pure modules, Lune-tested: `FlickerSchedule` (the seeded flicker and blackout timeline) and `Mirror` (which window a passenger faces and where their reflection stands).
- The server runs flicker per car (`LampDirector`). The client runs everything that moves only for the viewer: `TunnelClient` (tunnel motion) and `ReflectionClient` (mirrored passenger copies outside the glass, posed every frame from the real rigs).

**Tech Stack:** as M1.5a, plus make-map's `run.py material` (ambientCG CC0) and ForgeGUI `generation_model_3d`.

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md`:
- §7: the car, flicker, outside the windows, reflections, audio;
- §13: M1.5b.

## Global Constraints

- **Our** carriage look, not Metro Anomaly's: dark teal-green walls, bottle-green benches, yellowed tungsten lamps, a stencil-style cream car number. No mustard walls, no rust-red leather, no black scrawled numbers.
- Seat slots, hitboxes, `EntryPoint`, `Bounds`, `ExitDoor` (collider and prompt), `LEDDisplay` and `SeatSlots` keep their names and positions. Anomalies and the run code depend on them.
- Phones: under 500k triangles and 500 draw calls per view. Lights: at most 4 shadow-casting lamps in the car. The tunnel and ghost-car lights cast no shadows.
- Everything that only moves for the viewer (tunnel motion, reflections) is client-side and never replicated.

## Review Focus

1. **Flicker meets a reveal or a death:** the lights must end lit when the fail sequence turns them back on, and a flicker must never start once the car isn't running. Test: `LampDirector` only runs while `alive()`; Task 2, Step 7 (blackout, then a fail).
2. **Door open/close with the new leaf:** the visible door slides with the collider and is back closed and locked on the next car. Test: `CarBuilder.spec` (Task 3).
3. **Reflections follow passengers that move:** Seat Shuffle moves a fake to another seat, and Stand Up stands and walks. The reflection follows and never stays at the old seat. Test: Task 6, Step 6.
4. **A passenger removed mid-frame** (car change, leave): its reflection disappears with it, with no client errors. Test: Task 6, Step 6 (`ForceDoor` then the console).
5. **Lamp level API:** M1 callers still pass booleans (Seat Shuffle, Reveal, dress). `setLights(true/false)` keeps working next to `setLights(0.3)`. Test: `CarBuilder.spec` (Task 3).

## Conventions

As in M1.5a's plan, with these additions:
- **Push** with the hunk tool: `python -I <scratchpad>/pdiff.py`, send `.push/pdiff.luau`, then run `python -I <scratchpad>/pdiff.py --snap` **at once, before any new file is created**.
- **Plan style (ruling, made overnight):** this plan gives full code for every test and pure module. The large Studio build script (`build_car.luau`) and the two client visual modules are specified by exact behaviour, names and constants, and their code is written once in the file during execution. Their correctness is pinned by the specs and Play checks listed with them.

## File Structure

| Path | Responsibility |
|---|---|
| `src/shared/FlickerSchedule.luau` (new) | seeded flicker and blackout events: wait, kind, steps of (level, seconds) |
| `src/shared/Mirror.luau` (new) | the window plane a passenger faces; the reflected z |
| `src/shared/CarSpec.luau` | `LAMPS`, `GLASS_Z`, `TUNNEL` (wider and longer), `GHOST_OFFSETS`, `NUMBER_PLATES`, `DOOR_WINDOW` |
| `src/shared/Config.luau` | flicker tunables, `TUNNEL_SPEED`, the reflection look, the `rumble` sound |
| `src/server/LampDirector.luau` (new) | plays `FlickerSchedule` on the car's lamps while the car runs |
| `src/server/CarBuilder.luau` | `setLights(level or boolean)`, `setCarNumber(n)`, door leaf moves with the collider |
| `src/server/RunSession.luau` | starts `LampDirector` per car; sets the car number |
| `src/client/TunnelClient.luau` (new) | moving tunnel lamps and wall ribs; a lit station now and then |
| `src/client/ReflectionClient.luau` (new) | mirrored, posed passenger copies and mirrored lamps outside the windows |
| `src/client/Fx.luau` | loops the rumble |
| `src/client/Main.client.luau` | starts `TunnelClient` and `ReflectionClient` |
| `tools/studio/build_car.luau` | the night carriage, ghost cars, gangways, door leaves, number plates, bigger tunnel with cables |
| `tools/studio/build_materials.luau` | adds `metro_paint_teal` |
| `tools/studio/build_world.luau` | darker night lighting and colour grade |
| `tests/unit/flicker.spec.luau`, `mirror.spec.luau` (new); `carspec.spec`, `config.spec` | |
| `tests/studio/CarTemplate.spec.luau`, `CarBuilder.spec.luau` | the new template parts; the lamp level, number and door-leaf API |

---

### Task 1: The green bench and the materials

**Files:**
- Modify: `tools/studio/build_materials.luau`, `assets/manifest.json`
- Create: `assets/rbxm/metro_bench_green.b64`

**Interfaces:**
- Produces:
  - `MaterialService.metro_paint_teal` (Metal, 6 studs per tile; make-map ids: color `rbxassetid://121527923921161`, metalness `rbxassetid://89566414844597`, normal `rbxassetid://127396018766012`, roughness `rbxassetid://115581997392323`);
  - `ServerStorage.Assets.Models.metro_bench_green` (a three-seat bench, visual only).

- [ ] **Step 1:** ForgeGUI job `pl-m15b-bench-1` (already started): poll it. Then `python -I tools/assets/forge_import.py metro_bench_green "<glb url>" max 1.55 --tris 8000`, `bash tools/assets/fetch_slim_b64.sh metro_bench_green=<id>`, and `python -I tools/assets/make_load_payload.py ServerStorage.Assets.Models metro_bench_green`. Send the payload. Expected: `loaded metro_bench_green`.
- [ ] **Step 2:** Add `metro_paint_teal` to `DEFS` in `build_materials.luau` (base `Enum.Material.Metal`, studs 6, the four maps above) and run it. Expected: `metro_paint_teal: created`.
- [ ] **Step 3:** Record both in `assets/manifest.json` (`materials`: `metro_paint_teal` with source `ambientcg:PaintedMetal004`, tint `#3d6762`; `models`: `metro_bench_green` with asset id and forge job). Commit.

### Task 2: Flicker

**Files:**
- Create: `src/shared/FlickerSchedule.luau`, `tests/unit/flicker.spec.luau`, `src/server/LampDirector.luau`
- Modify: `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/server/RunSession.luau`

**Interfaces:**
- Produces:
  - `FlickerSchedule.next(rng, cfg) -> { wait: number, kind: "dip" | "blackout", steps: { { level: number, duration: number } } }`;
  - `Config.FLICKER = { minGap = 30, maxGap = 60, blackoutChance = 0.25, blackoutMin = 1, blackoutMax = 2 }`;
  - `LampDirector.run(builder, rng, cfg, alive: () -> boolean)`, which spawns its own thread;
  - Studio-only Run attribute `DebugFlickerNow = "dip" | "blackout"`, which starts that event at once (it is read and cleared by the director).
- Consumes: `CarBuilder:setLights(level)` (Task 3). Until Task 3 lands, booleans: level > 0.5 means on.

- [ ] **Step 1: Write the failing tests.** `tests/unit/flicker.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local Rng = require("../../src/shared/Rng")
local FlickerSchedule = require("../../src/shared/FlickerSchedule")

local function total(ev, pred)
	local s = 0
	for _, st in ev.steps do
		if pred(st) then
			s += st.duration
		end
	end
	return s
end

T.test("events come every 30-60 s", function()
	local rng = Rng.new(11)
	for _ = 1, 200 do
		local ev = FlickerSchedule.next(rng, Config)
		T.ok(ev.wait >= Config.FLICKER.minGap and ev.wait <= Config.FLICKER.maxGap, "gap " .. ev.wait)
	end
end)

T.test("levels stay between 0 and 1 and every event ends fully lit", function()
	local rng = Rng.new(12)
	for _ = 1, 200 do
		local ev = FlickerSchedule.next(rng, Config)
		for _, st in ev.steps do
			T.ok(st.level >= 0 and st.level <= 1 and st.duration >= 0, "step in range")
		end
		T.eq(ev.steps[#ev.steps].level, 1, "ends lit")
	end
end)

T.test("blackouts go fully dark for 1-2 s; dips never go fully dark", function()
	local rng = Rng.new(13)
	local blackouts, dips = 0, 0
	for _ = 1, 400 do
		local ev = FlickerSchedule.next(rng, Config)
		local dark = total(ev, function(st)
			return st.level == 0
		end)
		if ev.kind == "blackout" then
			blackouts += 1
			T.ok(dark >= Config.FLICKER.blackoutMin and dark <= Config.FLICKER.blackoutMax + 0.2, "blackout dark " .. dark)
		else
			dips += 1
			T.eq(dark, 0, "a dip never goes fully dark")
		end
	end
	T.ok(blackouts > 50 and blackouts < 160, "about a quarter are blackouts (" .. blackouts .. ")")
	T.ok(dips > 0, "dips happen")
end)

T.test("the same seed gives the same schedule", function()
	local a, b = FlickerSchedule.next(Rng.new(5), Config), FlickerSchedule.next(Rng.new(5), Config)
	T.eq(a.wait, b.wait, "wait")
	T.eq(#a.steps, #b.steps, "steps")
end)

T.finish()
```
Add to `config.spec`: `Config.FLICKER` exists with `minGap < maxGap` and `0 < blackoutChance < 1`. Run: expect `flicker.spec` failing to require `FlickerSchedule`, and the config test failing.

- [ ] **Step 2: Implement `FlickerSchedule`.**
  - `wait = rng:nextFloat() * (maxGap - minGap) + minGap`.
  - Blackout (when `rng:nextFloat() < blackoutChance`): steps `{0.2, 0.06}, {1, 0.05}, {0, d}, {0.6, 0.05}, {1, 0}`, where `d` is uniform in [blackoutMin, blackoutMax].
  - Dip: 2-4 stutters of `{level uniform 0.12-0.5, 0.04-0.14 s}, {1, 0.03-0.18 s}`, then `{1, 0}`.
  - Add `Config.FLICKER`. Run the tests. Expected: `ALL LOCAL TESTS PASS`.
- [ ] **Step 3: Implement `LampDirector.run`.** A `task.spawn` loop:
  1. Get the next event.
  2. Wait in 0.2 s slices while `alive()`. A Studio `DebugFlickerNow` cuts the wait short and forces the kind.
  3. Play the steps with `builder:setLights(level)`, stopping if `alive()` turns false.
  4. Always finish with `setLights(1)` if it is still alive.
- [ ] **Step 4: RunSession wiring.** At the end of `startCar`, call `LampDirector.run(self.builder, self.rng, Config, function() return token == self.token and self.state.phase == "running" end)`. Fails and clears end it by changing phase or token. Run the tests and push.
- [ ] **Steps 5-7: Play check.**
  - Set `DebugFlickerNow = "blackout"`, sample the lamp `PointLight.Enabled` and brightness every 0.1 s for 3 s. Expected: lights fully off for 1-2 s, then back on.
  - Set `"dip"`. Expected: brightness drops below 50% at least twice, and the lights never go off.
  - Review Focus 1: trigger a blackout, then a wrong shot during it. Expected: after the fail sequence the next car is lit.
  - Commit.

### Task 3: The night carriage template

**Files:**
- Modify: `src/shared/CarSpec.luau`, `tests/unit/carspec.spec.luau`, `tools/studio/build_car.luau`, `src/server/CarBuilder.luau`, `tests/studio/CarTemplate.spec.luau`, `tests/studio/CarBuilder.spec.luau`, `src/server/RunSession.luau`, `tools/studio/build_world.luau`

**Interfaces:**
- `CarSpec` changes:
  - `LAMPS = { x = { -21, -7, 7, 21 }, y = 8.25, range = 13, brightness = 1.6 }` replaces `LIGHTS`;
  - `GLASS_Z = INNER_HALF_WIDTH + WALL / 2` (5.0);
  - `TUNNEL = { halfWidth = 17, floor = -2.5, top = 13, halfLength = 100 }`;
  - `GHOST_OFFSETS = { -62, 62 }`;
  - `NUMBER_PLATES = { { x = -29.75, z = -3.5 }, { x = 29.75, z = 3.5 } }` (on the end walls, beside each door, facing in);
  - `DOOR_WINDOW = { width = 1.4, bottom = 4.0, top = 5.9 }`.
- Template:
  - `Car.Lamps` holds one `Lamp_<i>` per `LAMPS.x`: a Neon disc with a `PointLight` (Shadows true) carrying attribute `BaseBrightness`;
  - `Car.NumberPlates.Plate_<i>` has `SurfaceGui.Text`;
  - `Car.ExitLeaf` and `Car.EntryLeaf` are models: painted panels around a `Glass` window; `ExitDoor` and `EntryDoor` are invisible colliders, and the prompt stays on `ExitDoor`;
  - `Car.Ghosts` holds static copies of the shell, benches, fittings and lamps at `GHOST_OFFSETS`, with no `SeatSlots` and no colliders;
  - `Car.Gangways` holds the dark passages between the cars;
  - `Car.Tunnel` is bigger, with `Cable` parts.
- `CarBuilder`:
  - `setLights(on: boolean | number)`: a boolean means 1 or 0. It sets each lamp's `PointLight.Brightness = base * level`, `Enabled = level > 0.02`, and lerps the Neon colour from (40, 36, 30) to (255, 214, 150);
  - `setCarNumber(n: number?)`: nil clears the plates;
  - `setDoorLocked` and `openDoor` move `ExitLeaf` with the collider and never change the collider's transparency.

- [ ] **Step 1: Write the failing tests.**
  - `carspec.spec` adds:
    - `#CarSpec.LAMPS.x == 4`;
    - `CarSpec.TUNNEL.halfWidth > 2 * CarSpec.GLASS_Z + CarSpec.INNER_HALF_WIDTH` (a reflection of the far bench fits inside the tunnel);
    - `CarSpec.TUNNEL.halfLength >= 62 + CarSpec.LENGTH / 2 + 5` (the ghost cars sit inside the tunnel).
  - `CarTemplate.spec`:
    - replaces the strip checks with: `car.Lamps` has 4 children, each with a `PointLight` (Shadows true) and a number attribute `BaseBrightness`;
    - adds: `car.NumberPlates` has 2 plates, each with `SurfaceGui.Text`; `car.ExitLeaf` and `car.EntryLeaf` are Models, each with a part named `Glass`; `car.ExitDoor.Transparency == 1`; `car.Ghosts` has 2 children; no `BasePart` under `Ghosts` has `CanCollide` or `CanQuery`;
    - replaces the "Shell…Tunnel" child list check with the new names (`Lamps` instead of `Lights`, plus `NumberPlates`, `ExitLeaf`, `EntryLeaf`, `Ghosts`, `Gangways`).
  - `CarBuilder.spec`:
    - replaces the light-strip check with `setLights(0.3)` (every lamp Brightness ≈ 0.3 × BaseBrightness and Enabled), `setLights(false)` (all disabled) and `setLights(true)` (all at base);
    - adds `setCarNumber(7)` (every plate reads "7") and `setCarNumber(nil)` ("");
    - adds a door leaf check: `openDoor()` moves the `ExitLeaf` pivot by the door width along z; `setDoorLocked(true)` brings it back within 1e-3.
  - Run local and Studio specs. Expected: the new checks fail.
- [ ] **Step 2: CarSpec.** Make the `CarSpec` changes above. Remove `LIGHTS` and update every user (`grep -rn "LIGHTS" src tools tests`). Run the local tests. Expected: pass.
- [ ] **Step 3: Rewrite `build_car.luau`** with:
  - **Looks:**
    - walls, piers, end walls and window frames: Metal plus `metro_paint_teal`, colour (215, 215, 215);
    - floor: `metro_floor_rubber`, colour (52, 50, 48);
    - ceiling: `metro_panel_white`, colour (150, 140, 118) (aged cream);
    - mullions and frames: (58, 60, 58) metal;
    - glass: Transparency 0.45, colour (8, 10, 12), Reflectance 0.05;
    - tunnel: concrete (22, 22, 24).
  - **Benches:** `metro_bench_green` placed exactly like the old seat rows (same centres and sides), with `BenchCollider` unchanged.
  - **Lamps:** one per `LAMPS.x` at z 0 and y = `LAMPS.y`. Each is a dark metal cylinder housing (1.6 diameter, 0.2 thick) with a Neon disc under it (1.2 diameter) and a `PointLight` (Range `LAMPS.range`, Brightness `LAMPS.brightness`, colour (255, 184, 110), Shadows true) with attribute `BaseBrightness`.
  - **Number plates:** thin parts flush with the end walls' inner faces. Each `SurfaceGui` has a TextLabel "10" (Font Oswald Bold, cream (222, 208, 172), TextScaled, size 1.6 × 2 studs, y 4.6).
  - **Doors:** `EntryDoor` and `ExitDoor` stay as colliders (Transparency 1, CanQuery true so they still stop bullets). `EntryLeaf` and `ExitLeaf` are visual models in the door opening, made of four panels around a `DOOR_WINDOW` gap and a `Glass` pane, with no collision.
  - **Gangways:** dark rubber boxes (floor, sides and roof, colour (18, 18, 20)) 2 studs long between the car and each ghost.
  - **Ghosts:** a clone of the finished `Shell`, `Benches`, `Fittings` and `Lamps` per offset. Every `BasePart` gets CanCollide/CanQuery/CanTouch false. Ghost lamps keep their PointLight with Shadows false and Brightness 0.9.
  - **Tunnel:** `TUNNEL` sizes, no fixed lamps (TunnelClient moves them), and three `Cable` cylinders per wall at y 3.6, 4.0 and 4.4 along the full length.

  Then run `build_car.luau`. Expected: `built ServerStorage.Assets.Car: …`.
- [ ] **Step 4: CarBuilder and RunSession.** Make the `setLights`, `setCarNumber` and door-leaf changes. In `RunSession.startCar`, call `self.builder:setCarNumber(carNumber)`; in `ending` and `destroy`, call `setCarNumber(nil)`.
- [ ] **Step 5: World.** In `build_world.luau`:
  - Ambient (4, 4, 5), OutdoorAmbient (5, 5, 6), Brightness 0;
  - EnvironmentDiffuseScale 0.05, EnvironmentSpecularScale 0.3;
  - Bloom Intensity 0.6, Size 24, Threshold 1.1 (made if missing);
  - a `ColorCorrectionEffect` named `NightGrade`: TintColor (255, 236, 205), Saturation -0.15, Contrast 0.12, Brightness -0.02 (made if missing).

  Run it.
- [ ] **Step 6:** Push. Run local and Studio specs. Expected: all pass.
- [ ] **Step 7: Screenshots in Play.**
  - `car-entry`: from the entry, looking down the aisle;
  - `car-bench`: a seated passenger at 3 studs;
  - `car-door`: the exit door window from 2 studs.

  Check: dark teal walls, green benches, pools of warm light under each lamp with darkness between, readable passengers, the cream car number, the next car's lamps through the door window. Tune lamp brightness or range once if the passengers don't read (ledger it). Commit.

### Task 4: The tunnel rushes past

**Files:** Create `src/client/TunnelClient.luau`. Modify `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/client/Main.client.luau`.

**Interfaces:**
- `Config.TUNNEL_SPEED = 45` (studs/s), `Config.TUNNEL_LAMP_GAP = 25`, `Config.STATION_EVERY = { 45, 80 }` (seconds).
- `TunnelClient.start()` builds a client-only folder `workspace.TunnelFx`:
  - per wall, `2 * halfLength / TUNNEL_LAMP_GAP` lamps: Neon (0.5 × 0.3 × 0.2) with a PointLight (Range 9, Brightness 1.2, colour (255, 170, 90), Shadows false) at y 6.5;
  - per wall, a rib every 10 studs: a dark concrete slab (0.6 deep, full height).
  
  Every frame it moves them along -X at `TUNNEL_SPEED`, wrapped to [-halfLength, halfLength] relative to the car origin (with `workspace:BulkMoveTo`). Every 45-80 s it slides a lit station platform past one side (a 50-stud platform block, three bright lamps, four pillars), then removes it.

- [ ] **Step 1:** Write a failing `config.spec` test (`TUNNEL_SPEED > 0`, `TUNNEL_LAMP_GAP > 0`, `STATION_EVERY[1] < STATION_EVERY[2]`). Run it and see it fail. Add the Config entries. Run it and see it pass.
- [ ] **Step 2:** Write `TunnelClient` and start it from `Main`. Push, then run the Studio specs.
- [ ] **Step 3: Play check.**
  - Client: sample one tunnel lamp's X twice, 0.5 s apart. Expected: it moved about 22 studs along -X, modulo the wrap.
  - Screenshot `window-tunnel` (looking out of a side window): lamps passing, cables, dark concrete.
  
  Commit.

### Task 5: The rumble

**Files:** Modify `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/client/Fx.luau`, `assets/manifest.json`.

- [ ] **Step 1:** In `config.spec`, add `"rumble"` to the sound-keys list. Run it and see it fail.
- [ ] **Step 2:** Upload the ForgeGUI job `pl-m15b-sfx-rumble-1` (`upload_audio.py rumble=…`, then `grant_asset_use.py`). Add `SOUNDS.rumble` and `SOUND_VOLUME.rumble = 0.6`.
- [ ] **Step 3:** In `Fx.ensure`, the `rumble` player gets `Looping = true` and starts playing once it's created. Run the tests and push.
- [ ] **Step 4: Play check.** `Fx_rumble` is `IsPlaying == true` and `Looping == true`, 5 s after joining. Commit.

### Task 6: Reflections in the windows

**Files:** Create `src/shared/Mirror.luau`, `tests/unit/mirror.spec.luau`, `src/client/ReflectionClient.luau`. Modify `src/shared/Config.luau`, `src/client/Main.client.luau`.

**Interfaces:**
- `Mirror.planeFor(lookZ: number, glassZ: number) -> number`: the window plane a passenger faces. It returns +glassZ when `lookZ >= 0`, otherwise -glassZ.
- `Mirror.z(z: number, planeZ: number) -> number`: the reflected z, `2 * planeZ - z`.
- `Config.REFLECTION = { transparency = 0.35 }`.
- `ReflectionClient.start()`:
  - For each passenger in `workspace.Run.Car.Passengers`, it makes a local clone in `workspace.Reflections`. The clone loses its hitboxes and scripts; every part gets CanQuery/CanCollide/CanTouch false and `Transparency = REFLECTION.transparency` (decals keep their own transparency each frame).
  - Every RenderStepped:
    - the clone's root CFrame = the original's, mirrored across `Mirror.planeFor(original look Z)`: position z → `Mirror.z`, look vector z negated, up unchanged;
    - every joint Transform is copied from the original by name;
    - the transparency of `DeathFace` and `FrontCue` is copied too.
  - Mirrored lamps: for each car lamp, a client-only Neon disc and PointLight at the lamp's position mirrored into both window planes. Their brightness is copied from the real lamp every frame, so flicker shows in the reflection too.
  - A passenger removed from `Passengers` takes its clone with it.

- [ ] **Step 1: Write the failing `mirror.spec`.**
```luau
local T = require("./t")
local Mirror = require("../../src/shared/Mirror")

T.test("a passenger reflects in the window they face", function()
	T.eq(Mirror.planeFor(1, 5), 5, "facing +Z: the right window")
	T.eq(Mirror.planeFor(-1, 5), -5, "facing -Z: the left window")
	T.eq(Mirror.planeFor(0, 5), 5, "side-on: the right window")
end)

T.test("the reflection stands as far behind the glass as the person stands in front", function()
	T.eq(Mirror.z(-3.85, 5), 13.85, "left bench seen in the right window")
	T.eq(Mirror.z(3.85, -5), -13.85, "right bench seen in the left window")
	T.eq(Mirror.z(5, 5), 5, "on the glass")
end)

T.finish()
```
Run it and see it fail.
- [ ] **Step 2:** Implement `Mirror`. Run it and see it pass.
- [ ] **Step 3:** Write `ReflectionClient` and start it from `Main`. Push, then run the Studio specs.
- [ ] **Step 4: Screenshot** `window-reflection`: from the aisle, looking at a window across from a seated passenger. Their reflection is dim behind the glass, and the reflected lamps line up.
- [ ] **Step 5: Seat Shuffle check.** Force `SeatShuffle`, wait for the shuffle, and compare the fake's reflection position with `Mirror.z` of its new seat. Expected: within 0.1 studs.
- [ ] **Step 6: Removal check (Review Focus 3 and 4).** `ForceDoor` after a kill. Then client: `workspace.Reflections` has exactly as many models as `Passengers`. The console has no `[ReflectionClient]` errors. Commit.

### Task 7: End to end and the phone sheet

- [ ] Run the timeout check again (Task 1 of M1.5a). Expected: PASS.
- [ ] Play: kill, door, wrong shot, idle heartbeat. Screenshots `night-entry`, `night-kill`, `night-lunge`, `night-blackout`.
- [ ] Count the car's BaseParts, MeshParts and lights; estimate triangles from the asset manifest. Expected: under budget.
- [ ] Make the phone sheet `docs/qa/2026-11-16-night-carriage-sheet.jpg`. Save the place and commit.

## Spec coverage (M1.5b)

§7:
- the car (teal walls, green benches, tungsten lamps, number, door windows, chain of cars): Task 3;
- flicker: Task 2;
- outside the windows: Task 4;
- reflections: Task 6;
- audio (rumble): Task 5.

Not here: rain (M2), the special cars (M2), the commuter redesign (M1.5c).
