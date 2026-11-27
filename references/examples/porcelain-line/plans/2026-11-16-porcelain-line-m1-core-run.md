# Porcelain Line [Anomaly] M1: Core Run (Solo) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A solo run that plays end to end in Studio: 10 cars counting down on the LED display, 2-4 porcelain commuters per car with exactly one fake carrying one of six anomalies, one server-validated bullet per car, a 45 s timer with a warning, and a placeholder reveal that sends the player back to car 10.

**Architecture:** Code lives in `src/` and is the source of truth. `tools/push.py` turns changed files into `execute_luau` payloads that create or replace the scripts in the Studio place (Rojo and HTTP relays are blocked). Pure modules (`Rng`, `Config`, `CarSpec`, `CarLayout`, `AnomalyCatalog`, `AnomalyDirector`, `RunState`, `ShotRules`, the anomaly definitions) avoid Roblox globals and are unit-tested in Lune; Roblox modules are tested by Studio specs (`tools/studio/run_specs.luau`) and by Play checks through the Studio MCP. One physical car is cloned from a template built by a committed script and re-dressed between stops; the server owns the run, the timer, the fake and the bullet, and clients only render poses and effects (joint Transforms don't replicate).

**Tech Stack:** Luau (Roblox 2026 APIs: AnimationConstraint, Audio API, `Lighting.LightingStyle`), Lune 0.10.5, Python 3.14, Roblox Studio MCP, ForgeGUI MCP, Open Cloud uploads through make-map's `kit/tools/upload.py`, git.

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md` (§13 item 1 is M1). Also read `docs/anomaly-list-draft.md` (anomalies #3, #4, #11, #12, #14, #28) and `docs/brainstorm-decisions.md`.

## Global Constraints

- Original content only: the game is **Porcelain Line [Anomaly]**. Never use Metro Anomaly's name, its clerks (bald men in black suits with red ties), its 52 anomalies, its mustard carriage look or its driver-cabin ending.
- Solo only in M1 (one player per server; duo is M3).
- Server authority on shots: the client sends only fire requests (origin + direction); the server validates, raycasts and decides.
- `CAR_COUNT` 10, `CAR_TIME` ~45 s, a warning plays before the fake attacks.
- 2-4 passengers per car, mostly 3; exactly one fake per car.
- Every tell must be readable at 844 px wide.
- Phones: under 500k triangles and under 500 draw calls per view.
- `Lighting.LightingStyle = Realistic` and `PrioritizeLightingQuality = true`; never read or write `Lighting.Technology`.
- ForgeGUI makes all props and characters; CC0 (ambientCG) only for tiled surfaces.
- Studio MCP only: no desktop screenshots, clicks or window focus (TJ uses the PC).
- Never overwrite `Workspace._LookTest` (clone from it only). The place rename happens in M5, not here.
- Luau: tab indentation, `--!strict` on pure modules, `--!nonstrict` on Roblox glue that reaches into instances by name.
- If ForgeGUI answers `insufficient_credits`, stop paid calls and tell TJ to top up at https://forgegui.com/plans; never retry an `outcome_unknown` job.

## Review Focus

1. **The character dies or resets mid-car**: it respawns at the current car's entry; car number, timer and bullet carry on; nothing soft-locks. Test: Task 13, Step 8.
2. **Fire spam or a second shot in the same car**: rejected, no extra bullet, the car's outcome doesn't change. Tests: Task 4 (`runstate.spec` "second shot"), Task 12 (`shotrules.spec` "fire spam" and the Play check in Step 6), Task 13 Step 6.
3. **Leaving the car (open door, through a wall, falling)**: the player is put back at the current car's entry within a quarter second. Tests: Task 2 (`carspec.spec` "isInside"), Task 13 Step 9.
4. **The timer runs out at the moment a correct shot lands**: a shot the server handles before the deadline wins; at or after the deadline it's late and fails. Test: Task 4 (`runstate.spec` "shot before the deadline").
5. **The player leaves mid-run**: the server stops the anomaly loops, empties and locks the car and resets the run. Test: Task 13 Step 12.

(Checked and covered elsewhere: an anomaly whose requirements don't fit the layout is never picked, `director.spec` in Task 3.)

## Conventions used by every task

- **Project root:** `C:\claude stuff\horror-game` (bash: `cd "/c/claude stuff/horror-game"`). All paths below are relative to it.
- **Run local tests:** `bash tools/test.sh` (everything) or `bash tools/test.sh <filter>` (only `tests/unit/*<filter>*.spec.luau`). Lune is called directly at `~/.rokit/tool-storage/lune-org/lune/0.10.5/lune.exe`; rokit shims don't work here.
- **Push:** Studio must be in Edit mode. Run `python -I tools/push.py`. For each `.push/payload_N.luau` it prints, Read the file and call `mcp__Roblox_Studio__execute_luau` with `code` = the file's full text, `datamodel_type` = `"Edit"`, `studio_id` = STUDIO_ID. Expect `payload N/M: K change(s) applied`. When all payloads are applied, run `python -I tools/push.py --ack`. If a payload fails, fix and push again without `--ack`.
- **Run Studio specs:** Read `tools/studio/run_specs.luau` and pass its full text as `code` to `execute_luau` (`"Edit"`, STUDIO_ID). The last line is `ALL STUDIO SPECS PASS` or `STUDIO SPECS FAILED: n`. To run one spec, change `local ONLY: string? = nil` to e.g. `local ONLY: string? = "CarBuilder"` in the code you send (not in the file).
- **Run a Studio tool script:** Read `tools/studio/<name>.luau` and pass its full text as `code` to `execute_luau` (`"Edit"`, STUDIO_ID).
- **Play checks:** `mcp__Roblox_Studio__start_stop_play` with `is_start: true`, then `execute_luau` with `datamodel_type` `"Server"` or `"Client"`. Each call can only yield about 10 s; code keeps running after the call returns, so long waits are split across calls. Stop with `is_start: false`. Never push or run tool scripts while playing. `execute_luau` has its own `require` cache: a module required there is a separate copy from the one the game's scripts use.
- **Screenshots:** first park the camera with `execute_luau` (Edit: set `workspace.CurrentCamera.CFrame`; Play/Client: also set `CameraType = Enum.CameraType.Scriptable`), then call `mcp__Roblox_Studio__screen_capture` with only `capture_id` and `studio_id` (camera arguments make lit rooms render dark). Then `bash tools/assets/latest_capture.sh <name>` copies the image to `assets/work/shots/<name>.jpg`. Look at it with Read.
- **ForgeGUI:** `generation_model_3d` / `generation_sound_effect` with `delivery: {"mode": "direct"}`. Poll `generation_status` with the returned job id about every 30 s until it is complete, then take the file URL of the GLB (or MP3) from the result.
- **Commit:** end every commit message with a blank line and `Co-Authored-By: Claude Opus 5.5 <[email]>`, e.g. `git commit -m "feat: ..." -m "Co-Authored-By: Claude Opus 5.5 <[email]>"`.

## File Structure

| Path | Responsibility |
|---|---|
| `.gitignore`, `.gitattributes` | ignore `assets/work/`, `.push/`, raw rbxm; LF line endings |
| `tools/test.sh` | runs the Lune compile check, every Lune unit spec and the Python tool tests |
| `tools/compile_check.luau` | Lune: compiles every `.luau` under `src/`, `tests/`, `tools/studio/` |
| `tools/push.py`, `tools/test_push.py` | `src/` + `tests/studio/` → `.push/payload_N.luau` (≤ 40 KB, changed files only, hash cache) |
| `tools/studio/run_specs.luau` | Studio spec runner: fresh clones, every `*.spec`, compile check |
| `tools/studio/build_world.luau` | Lighting (Realistic + PrioritizeLightingQuality, night), streaming off, first person |
| `tools/studio/build_materials.luau` | the three CC0 MaterialVariants |
| `tools/studio/build_car.luau` | builds `ServerStorage.Assets.Car` from `CarSpec` + ForgeGUI models |
| `tools/studio/normalize_commuter.luau` | turns a rigged commuter into `ServerStorage.Assets.Commuters.Commuter_<v>` |
| `tools/studio/convert_joints.luau` | fallback only: AnimationConstraint → Motor6D |
| `tools/assets/forge_import.py` (modify) | GLB → scale → make-map prep → upload; adds `max` axis |
| `tools/assets/make_load_payload.py` | `assets/rbxm/*.b64` → `.push/load_<folder>.luau` |
| `tools/assets/upload_audio.py` | ForgeGUI MP3 → Roblox Audio |
| `tools/assets/latest_capture.sh` | newest Studio capture → `assets/work/shots/<name>.jpg` |
| `src/shared/Config.luau` | every tunable (pure) |
| `src/shared/Rng.luau` | seeded xorshift32 (pure) |
| `src/shared/CarSpec.luau` | car geometry, seats, adjacency, bounds (pure) |
| `src/shared/CarLayout.luau` | seeded passengers, seats, outfits, fake (pure) |
| `src/shared/AnomalyCatalog.luau` | validates and indexes anomaly definitions (pure) |
| `src/shared/AnomalyDirector.luau` | selection rules (pure) |
| `src/shared/AnomalyRegistry.luau` | loads `Shared.Anomalies` into a catalog (Roblox) |
| `src/shared/RunState.luau` | the run state machine, time passed in (pure) |
| `src/shared/ShotRules.luau` | fire-request validation (pure) |
| `src/shared/Pose.luau` | joint Transform math and base poses (client use) |
| `src/shared/Anomalies/*.luau` | OverTurn, LongReach, Tracker, SeatShuffle, WrongSeason, StandUp |
| `src/server/CarBuilder.luau` | the reused car: dress, seat, stand, glide, hitboxes, door, LED, lights |
| `src/server/AnomalyHost.luau` | the server ctx for anomalies |
| `src/server/GunServer.luau` | validate + raycast fire requests |
| `src/server/Reveal.luau` | placeholder reveal sequence |
| `src/server/RunSession.luau` | one solo run: timer, shots, door, fail, reset, ending |
| `src/server/RunManager.server.luau` | server entry: remotes, car, session, ticks, Studio debug hooks |
| `src/client/Main.client.luau` | client entry: Fx remote + PassengerVisuals |
| `src/client/PassengerVisuals.luau` | poses, anomaly visuals, reveal tint per commuter |
| `src/client/Fx.luau` | fade, flash, shake, warning, shatter, reveal lock-on, sounds |
| `src/client/GunClient.client.luau` | pistol viewmodel, HUD, fire/aim input, phone buttons |
| `tests/unit/*.spec.luau`, `tests/unit/t.luau` | Lune unit tests + helper |
| `tests/studio/*.spec.luau`, `tests/studio/_t.luau` | Studio specs + helper |

Push mapping: `src/shared/**` → `ReplicatedStorage.Shared` (ModuleScripts); `src/server/**` → `ServerScriptService.Server` (`*.server.luau` = Script); `src/client/**` → `StarterPlayer.StarterPlayerScripts.Client` (`*.client.luau` = LocalScript); `tests/studio/*` → `ServerStorage.Tests`.

---

### Task 1: Repository, tooling and the first spec end to end

**Files:**
- Create: `.gitignore`, `.gitattributes`
- Create: `tests/unit/t.luau`, `tests/unit/config.spec.luau`
- Create: `tools/compile_check.luau`, `tools/test.sh`
- Create: `src/shared/Config.luau`
- Create: `tools/push.py`, `tools/test_push.py`
- Create: `tests/studio/_t.luau`, `tests/studio/Smoke.spec.luau`, `tools/studio/run_specs.luau`

**Interfaces:**
- Consumes: nothing.
- Produces: `Config` (fields used later: `PLACE_ID`, `CAR_COUNT`, `CAR_TIME`, `WARN_AT`, `TRANSITION_FADE`, `REVEAL_TIME`, `REVEAL_DISTANCE`, `ENDING_TIME`, `PASSENGER_WEIGHTS: {{value: number, weight: number}}`, `COMMUTER_VARIANTS: {string}`, `NO_REPEAT_WITHIN`, `MAX_DIFFICULTY_BY_CAR: {[number]: number}`, `SHOT_RANGE`, `SHOT_MAX_ORIGIN_OFFSET`, `FIRE_COOLDOWN`, `LONG_REACH_*`, `TRACKER_*`, `SHUFFLE_*`, `STANDUP_*`, `CAR_ORIGIN: {x, y, z}`, `WALK_SPEED`, `SOUNDS: {[string]: string}`, `SOUND_VOLUME`, `VIEWMODEL_*`, `FOV_HIP`, `FOV_ADS`, `DEBUG_EXPOSE_FAKE`, `DEBUG_SEED`). Lune helper `T` (`test`, `eq`, `ok`, `near`, `errors`, `finish`). Studio helper `_t` (`T.new(name)`, `t:ok`, `t:eq`, `t:near`, `t:done()`); a Studio spec is a ModuleScript returning `function(T): string`. `tools/push.py` CLI (`--all`, `--status`, `--ack`).

- [ ] **Step 1: Create the repository and branch**

```bash
cd "/c/claude stuff/horror-game"
git init -b main
git checkout -b feature/m1-core-run
```

Expected: `Switched to a new branch 'feature/m1-core-run'`.

- [ ] **Step 2: Write `.gitignore` and `.gitattributes`**

`.gitignore`:
```
assets/work/
.push/
assets/rbxm/*.rbxm
__pycache__/
```

`.gitattributes`:
```
* text=auto eol=lf
*.jpg binary
*.png binary
*.glb binary
*.mp3 binary
```

- [ ] **Step 3: Write the Lune test helper and the failing Config test**

`tests/unit/t.luau`:
```luau
-- Tiny Lune test helper. Each spec file runs in its own Lune process and calls T.finish() last.
local process = require("@lune/process")

local T = { passed = 0, failed = 0 }

local function show(v: any): string
	if type(v) == "string" then
		return string.format("%q", v)
	end
	return tostring(v)
end

function T.test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		T.passed += 1
	else
		T.failed += 1
		print("  FAIL " .. name .. ": " .. tostring(err))
	end
end

function T.eq(actual: any, expected: any, msg: string?)
	if actual ~= expected then
		error(string.format("%s: expected %s, got %s", msg or "values differ", show(expected), show(actual)), 2)
	end
end

function T.ok(value: any, msg: string?)
	if not value then
		error(msg or "expected a truthy value", 2)
	end
end

function T.near(actual: number, expected: number, eps: number, msg: string?)
	if math.abs(actual - expected) > eps then
		error(string.format("%s: expected %s +/- %s, got %s", msg or "not near", tostring(expected), tostring(eps), tostring(actual)), 2)
	end
end

function T.errors(fn: () -> (), pattern: string, msg: string?)
	local ok, err = pcall(fn)
	if ok then
		error((msg or "expected an error") .. " (none raised)", 2)
	end
	if not string.find(tostring(err), pattern, 1, true) then
		error(string.format("%s: error %q does not contain %q", msg or "wrong error", tostring(err), pattern), 2)
	end
end

function T.finish()
	print(string.format("  %d passed, %d failed", T.passed, T.failed))
	if T.failed > 0 then
		process.exit(1)
	end
end

return T
```

`tests/unit/config.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")

T.test("run length and timer match the spec", function()
	T.eq(Config.CAR_COUNT, 10, "CAR_COUNT")
	T.eq(Config.CAR_TIME, 45, "CAR_TIME")
	T.ok(Config.WARN_AT > 0 and Config.WARN_AT < Config.CAR_TIME, "warning plays before time runs out")
	T.eq(Config.PLACE_ID, 129381669307387, "PLACE_ID")
end)

T.test("passenger weights give 2-4 commuters, mostly 3", function()
	local total, best, bestWeight = 0, 0, -1
	for _, e in Config.PASSENGER_WEIGHTS do
		T.ok(e.value >= 2 and e.value <= 4, "count " .. e.value .. " outside 2-4")
		total += e.weight
		if e.weight > bestWeight then
			best, bestWeight = e.value, e.weight
		end
	end
	T.near(total, 1, 1e-9, "weights sum")
	T.eq(best, 3, "most common count")
end)

T.test("every car has a difficulty cap", function()
	for car = 1, Config.CAR_COUNT do
		local cap = Config.MAX_DIFFICULTY_BY_CAR[car]
		T.ok(cap ~= nil and cap >= 1 and cap <= 3, "car " .. car)
	end
end)

T.test("sound keys exist and hold strings", function()
	for _, key in { "gunshot", "warning", "reveal", "shatter", "chime" } do
		T.eq(type(Config.SOUNDS[key]), "string", "SOUNDS." .. key)
		T.eq(type(Config.SOUND_VOLUME[key]), "number", "SOUND_VOLUME." .. key)
	end
end)

T.finish()
```

- [ ] **Step 4: Write the compile check and the test runner**

`tools/compile_check.luau`:
```luau
-- Lune: compile every .luau under src/, tests/ and tools/studio/ so syntax errors never reach Studio.
-- usage: lune run tools/compile_check.luau <project root>
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local process = require("@lune/process")

local root = process.args[1] or "."
local bad, count = {}, 0

local function walk(dir: string)
	for _, name in fs.readDir(dir) do
		local path = dir .. "/" .. name
		if fs.isDir(path) then
			walk(path)
		elseif string.sub(name, -5) == ".luau" then
			count += 1
			local ok, err = pcall(luau.compile, fs.readFile(path))
			if not ok then
				table.insert(bad, path .. ": " .. tostring(err))
			end
		end
	end
end

for _, sub in { "src", "tests", "tools/studio" } do
	if fs.isDir(root .. "/" .. sub) then
		walk(root .. "/" .. sub)
	end
end
if #bad > 0 then
	print("compile check: " .. #bad .. " of " .. count .. " files FAILED")
	for _, line in bad do
		print("  " .. line)
	end
	process.exit(1)
end
print("compile check: " .. count .. " files ok")
```

`tools/test.sh`:
```bash
#!/usr/bin/env bash
# Runs the local checks: Lune compile check, every tests/unit/*.spec.luau, and the Python tool tests.
# usage: bash tools/test.sh [name-filter]
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LUNE="$HOME/.rokit/tool-storage/lune-org/lune/0.10.5/lune.exe"
[ -x "$LUNE" ] || LUNE="$HOME/.rokit/tool-storage/lune-org/lune/0.10.5/lune"
fail=0
"$LUNE" run "$ROOT/tools/compile_check.luau" "$ROOT" || fail=1
for spec in "$ROOT"/tests/unit/*.spec.luau; do
	[ -e "$spec" ] || continue
	if [ $# -gt 0 ] && [[ "$(basename "$spec")" != *"$1"* ]]; then continue; fi
	echo "== $(basename "$spec")"
	"$LUNE" run "$spec" || fail=1
done
if [ $# -eq 0 ]; then
	for pyt in "$ROOT"/tools/test_*.py "$ROOT"/tools/assets/test_*.py; do
		[ -e "$pyt" ] || continue
		echo "== $(basename "$pyt")"
		python -I "$pyt" || fail=1
	done
fi
if [ $fail -eq 0 ]; then echo "ALL LOCAL TESTS PASS"; else echo "LOCAL TESTS FAILED"; exit 1; fi
```

- [ ] **Step 5: Run the test to verify it fails**

Run: `bash tools/test.sh config`
Expected: FAIL with `Error requiring module "../../src/shared/Config": could not resolve child component "Config"` and `LOCAL TESTS FAILED`.

- [ ] **Step 6: Write `src/shared/Config.luau`**

```luau
--!strict
-- Porcelain Line [Anomaly] tunables for M1 (the solo core run). Pure data, no Roblox globals: Lune loads it too.
local Config = {
	PLACE_ID = 129381669307387,

	-- run (spec section 4)
	CAR_COUNT = 10,
	CAR_TIME = 45, -- seconds per car; tune in playtests
	WARN_AT = 10, -- seconds left when the warning plays, before the fake attacks
	TRANSITION_FADE = 0.6,
	REVEAL_TIME = 2.5,
	REVEAL_DISTANCE = 2.6, -- studs in front of the player where the fake ends its lunge
	ENDING_TIME = 6, -- M1 placeholder ending; the terminus ending is M5

	-- passengers: 2-4 per car, mostly 3
	PASSENGER_WEIGHTS = {
		{ value = 2, weight = 0.2 },
		{ value = 3, weight = 0.7 },
		{ value = 4, weight = 0.1 },
	},
	COMMUTER_VARIANTS = { "A", "B", "C" },

	-- anomaly selection
	NO_REPEAT_WITHIN = 2, -- the same anomaly never appears twice within this many cars
	MAX_DIFFICULTY_BY_CAR = { [10] = 1, [9] = 1, [8] = 1, [7] = 2, [6] = 2, [5] = 2, [4] = 3, [3] = 3, [2] = 3, [1] = 3 },

	-- gun (server authority)
	SHOT_RANGE = 200,
	SHOT_MAX_ORIGIN_OFFSET = 4, -- studs between the claimed origin and the server's head position
	FIRE_COOLDOWN = 0.25,

	-- anomalies
	LONG_REACH_STRETCH = 0.85, -- studs each of elbow and wrist move apart
	LONG_REACH_FORWARD = 0.45, -- radians the hanging arms lean forward, clear of the cushion
	TRACKER_MAX_YAW = 1.75,
	TRACKER_MAX_PITCH = 0.6,
	TRACKER_SPEED = 6,
	SHUFFLE_MIN_DELAY = 8,
	SHUFFLE_MAX_DELAY = 16,
	SHUFFLE_BLACKOUT = 0.6,
	STANDUP_DELAY = 6,
	STANDUP_SPEED = 2.2,
	STANDUP_STEP = 0.05,
	STANDUP_CATCH = 3,

	-- world
	CAR_ORIGIN = { x = 0, y = 60, z = -300 }, -- floor-top centre of the run car, away from Workspace._LookTest
	WALK_SPEED = 11,

	-- audio: rbxassetid strings; "" stays silent (Task 12 fills them)
	SOUNDS = { gunshot = "", warning = "", reveal = "", shatter = "", chime = "" },
	SOUND_VOLUME = { gunshot = 1.2, warning = 1.5, reveal = 2, shatter = 1.2, chime = 1 },

	-- first-person pistol
	VIEWMODEL_ROTATION = { x = 0, y = 0, z = 0 }, -- degrees, applied after the barrel is aligned (Task 11)
	VIEWMODEL_HIP = { x = 0.9, y = -0.9, z = -2.0 },
	VIEWMODEL_ADS = { x = 0, y = -0.55, z = -1.5 },
	FOV_HIP = 70,
	FOV_ADS = 50,

	-- debug, honoured only when RunService:IsStudio()
	DEBUG_EXPOSE_FAKE = true,
	DEBUG_SEED = nil :: number?,
}

return Config
```

- [ ] **Step 7: Run the test to verify it passes**

Run: `bash tools/test.sh config`
Expected: `4 passed, 0 failed` and `ALL LOCAL TESTS PASS`.

- [ ] **Step 8: Write the failing push tests**

`tools/test_push.py`:
```python
"""Tests for tools/push.py.  usage: python -I tools/test_push.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import push  # noqa: E402


def make(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


class PushTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_classify(self):
        self.assertEqual(push.classify("RunManager.server.luau"), ("RunManager", "Script"))
        self.assertEqual(push.classify("Main.client.luau"), ("Main", "LocalScript"))
        self.assertEqual(push.classify("Config.luau"), ("Config", "ModuleScript"))
        self.assertEqual(push.classify("Config.spec.luau"), ("Config.spec", "ModuleScript"))
        self.assertEqual(push.classify("notes.md"), (None, None))

    def test_mapping(self):
        make(self.root, "src/shared/Anomalies/OverTurn.luau", "return 1\n")
        make(self.root, "src/server/RunManager.server.luau", "print(1)\n")
        make(self.root, "src/client/Main.client.luau", "print(2)\n")
        make(self.root, "tests/studio/Smoke.spec.luau", "return 3\n")
        got = {e["rel"]: (e["service"], e["names"], e["cls"]) for e in push.collect(self.root)}
        self.assertEqual(got["src/shared/Anomalies/OverTurn.luau"],
                         ("ReplicatedStorage", ["Shared", "Anomalies", "OverTurn"], "ModuleScript"))
        self.assertEqual(got["src/server/RunManager.server.luau"],
                         ("ServerScriptService", ["Server", "RunManager"], "Script"))
        self.assertEqual(got["src/client/Main.client.luau"],
                         ("StarterPlayer", ["StarterPlayerScripts", "Client", "Main"], "LocalScript"))
        self.assertEqual(got["tests/studio/Smoke.spec.luau"],
                         ("ServerStorage", ["Tests", "Smoke.spec"], "ModuleScript"))

    def test_long_string_level_avoids_the_source(self):
        src = "local a = t[b[1]]\nlocal s = [=[x]=]\n"
        lit = push.long_string(src)
        self.assertTrue(lit.startswith("[==[\n"))
        self.assertTrue(lit.endswith("]==]"))
        self.assertEqual(lit[len("[==[\n"):-len("]==]")], src)

    def test_crlf_is_normalised_and_newline_added(self):
        make(self.root, "src/shared/A.luau", "return 1\r\nlocal x = 2")
        (entry,) = push.collect(self.root)
        self.assertEqual(entry["source"], "return 1\nlocal x = 2\n")

    def test_only_changed_files_after_ack(self):
        make(self.root, "src/shared/A.luau", "return 1\n")
        make(self.root, "src/shared/B.luau", "return 2\n")
        paths, changed, _ = push.write_payloads(self.root)
        self.assertEqual(len(changed), 2)
        self.assertEqual(len(paths), 1)
        text = paths[0].read_text(encoding="utf-8")
        self.assertIn("assert(game.PlaceId == 129381669307387", text)
        self.assertIn('put("ReplicatedStorage", {"Shared", "A"}, "ModuleScript"', text)
        push.ack(self.root)
        make(self.root, "src/shared/B.luau", "return 22\n")
        paths, changed, removed = push.write_payloads(self.root)
        self.assertEqual([e["rel"] for e in changed], ["src/shared/B.luau"])
        self.assertEqual(removed, [])

    def test_unacked_changes_are_pushed_again(self):
        make(self.root, "src/shared/A.luau", "return 1\n")
        push.write_payloads(self.root)
        _, changed, _ = push.write_payloads(self.root)
        self.assertEqual(len(changed), 1, "without --ack the file is still pending")

    def test_deleted_file_is_dropped(self):
        make(self.root, "src/shared/A.luau", "return 1\n")
        push.write_payloads(self.root)
        push.ack(self.root)
        (self.root / "src/shared/A.luau").unlink()
        paths, changed, removed = push.write_payloads(self.root)
        self.assertEqual(changed, [])
        self.assertEqual(removed[0]["names"], ["Shared", "A"])
        self.assertIn('drop("ReplicatedStorage", {"Shared", "A"})', paths[0].read_text(encoding="utf-8"))

    def test_payloads_stay_under_the_size_limit(self):
        for i in range(12):
            make(self.root, f"src/shared/M{i}.luau", "-- " + "x" * 9000 + "\nreturn 1\n")
        paths, _, _ = push.write_payloads(self.root)
        self.assertGreater(len(paths), 1)
        for p in paths:
            self.assertLess(p.stat().st_size, push.MAX_BYTES + 3000)


if __name__ == "__main__":
    unittest.main()
```

Run: `python -I tools/test_push.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'push'`.

- [ ] **Step 9: Write `tools/push.py`**

```python
"""Turn src/ and tests/studio/ into execute_luau payloads for Roblox Studio (Studio MCP only: no HTTP, no Rojo).

usage:
  python -I tools/push.py            write .push/payload_N.luau for files changed since the last --ack
  python -I tools/push.py --all      write payloads for every file
  python -I tools/push.py --status   list changed files, write nothing
  python -I tools/push.py --ack      record the payloads last written as applied in Studio

Paste each payload, in order, as the code of execute_luau (datamodel_type "Edit", the Metro Anomaly studio id),

Mapping (a new instance replaces the old one, which also sidesteps execute_luau's require cache):
  src/shared/**/X.luau            -> ReplicatedStorage.Shared/**/X               ModuleScript
  src/server/**/X.server.luau     -> ServerScriptService.Server/**/X             Script
  src/server/**/X.luau            -> ServerScriptService.Server/**/X             ModuleScript
  src/client/**/X.client.luau     -> StarterPlayer.StarterPlayerScripts.Client/**/X   LocalScript
  src/client/**/X.luau            -> StarterPlayer.StarterPlayerScripts.Client/**/X   ModuleScript
  tests/studio/X.luau             -> ServerStorage.Tests/X                       ModuleScript (X.spec stays X.spec)
"""
import hashlib
import json
import sys
from pathlib import Path

PLACE_ID = 129381669307387
MAX_BYTES = 40_000
MAPPINGS = [
    ("src/shared", "ReplicatedStorage", ["Shared"]),
    ("src/server", "ServerScriptService", ["Server"]),
    ("src/client", "StarterPlayer", ["StarterPlayerScripts", "Client"]),
    ("tests/studio", "ServerStorage", ["Tests"]),
]


def classify(filename):
    """Return (instance name, class name) for a source file name."""
    if filename.endswith(".server.luau"):
        return filename[: -len(".server.luau")], "Script"
    if filename.endswith(".client.luau"):
        return filename[: -len(".client.luau")], "LocalScript"
    if filename.endswith(".luau"):
        return filename[: -len(".luau")], "ModuleScript"
    return None, None


def collect(root):
    """Every pushable file as a dict: rel, service, names (container path + instance name), cls, source."""
    entries = []
    for src_dir, service, container in MAPPINGS:
        base = root / src_dir
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.luau")):
            name, cls = classify(path.name)
            if cls is None:
                continue
            sub = list(path.relative_to(base).parent.parts)
            source = path.read_bytes().decode("utf-8").replace("\r\n", "\n")
            if not source.endswith("\n"):
                source += "\n"
            entries.append({
                "rel": path.relative_to(root).as_posix(),
                "service": service,
                "names": container + sub + [name],
                "cls": cls,
                "source": source,
            })
    return entries


def digest(entry):
    return hashlib.sha256((entry["cls"] + "\n" + entry["source"]).encode("utf-8")).hexdigest()


def long_string(source):
    """A Luau long-bracket literal whose closing bracket can't appear in the source."""
    level = 1
    while ("]" + "=" * level + "]") in source:
        level += 1
    eq = "=" * level
    return f"[{eq}[\n{source}]{eq}]"


def lua_names(names):
    return "{" + ", ".join(json.dumps(n) for n in names) + "}"


HEADER = """-- generated by tools/push.py: payload {index}/{total}, {count} change(s). Edit datamodel, Metro Anomaly studio only.
assert(game.PlaceId == {place}, "push refused: this is not the Metro Anomaly [HORRROR] place")
local function container(serviceName: string, names: {{string}}): Instance
\tlocal node: Instance = game:GetService(serviceName)
\tfor _, n in names do
\t\tlocal child = node:FindFirstChild(n)
\t\tif not child then
\t\t\tchild = Instance.new("Folder")
\t\t\tchild.Name = n
\t\t\tchild.Parent = node
\t\tend
\t\tnode = child :: Instance
\tend
\treturn node
end
local done = 0
local function put(serviceName: string, names: {{string}}, className: string, source: string)
\tlocal path = table.clone(names)
\tlocal name = table.remove(path) :: string
\tlocal parent = container(serviceName, path)
\tlocal old = parent:FindFirstChild(name)
\tlocal inst = Instance.new(className) :: any
\tinst.Name = name
\tlocal ok = pcall(function()
\t\tinst.Source = source
\tend)
\tif old then
\t\told:Destroy()
\tend
\tinst.Parent = parent
\tif not ok then
\t\tgame:GetService("ScriptEditorService"):UpdateSourceAsync(inst, function()
\t\t\treturn source
\t\tend)
\tend
\tdone += 1
end
local function drop(serviceName: string, names: {{string}})
\tlocal node: Instance? = game:GetService(serviceName)
\tfor _, n in names do
\t\tnode = node and node:FindFirstChild(n)
\tend
\tif node then
\t\tnode:Destroy()
\tend
\tdone += 1
end
"""


def call_put(entry):
    return (f'put({json.dumps(entry["service"])}, {lua_names(entry["names"])}, {json.dumps(entry["cls"])}, '
            f'{long_string(entry["source"])})\n')


def call_drop(item):
    return f'drop({json.dumps(item["service"])}, {lua_names(item["names"])})\n'


def pack(calls):
    """Group call strings into payload bodies of at most MAX_BYTES (a single oversized call gets its own)."""
    groups, current, size = [], [], 0
    for c in calls:
        if current and size + len(c) > MAX_BYTES:
            groups.append(current)
            current, size = [], 0
        current.append(c)
        size += len(c)
    if current:
        groups.append(current)
    return groups


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def plan(root, everything=False):
    """Return (changed entries, removed items, new state) against .push/state.json."""
    state = load(root / ".push" / "state.json")
    entries = collect(root)
    changed = [e for e in entries if everything or state.get(e["rel"], {}).get("hash") != digest(e)]
    present = {e["rel"] for e in entries}
    removed = [v for k, v in state.items() if k not in present]
    new_state = {e["rel"]: {"hash": digest(e), "service": e["service"], "names": e["names"]} for e in entries}
    return changed, removed, new_state


def write_payloads(root, everything=False):
    push = root / ".push"
    push.mkdir(exist_ok=True)
    for old in push.glob("payload_*.luau"):
        old.unlink()
    changed, removed, new_state = plan(root, everything)
    calls = [call_put(e) for e in changed] + [call_drop(r) for r in removed]
    groups = pack(calls)
    paths = []
    for i, group in enumerate(groups, 1):
        body = HEADER.format(index=i, total=len(groups), count=len(group), place=PLACE_ID) + "".join(group)
        body += f'return string.format("payload {i}/{len(groups)}: %d change(s) applied", done)\n'
        path = push / f"payload_{i}.luau"
        path.write_text(body, encoding="utf-8", newline="\n")
        paths.append(path)
    (push / "pending.json").write_text(json.dumps(new_state, indent=1), encoding="utf-8")
    return paths, changed, removed


def ack(root):
    push = root / ".push"
    pending = push / "pending.json"
    if not pending.exists():
        raise SystemExit("nothing to ack: run tools/push.py first")
    (push / "state.json").write_text(pending.read_text(encoding="utf-8"), encoding="utf-8")
    pending.unlink()


def main(argv):
    root = Path(__file__).resolve().parents[1]
    if "--ack" in argv:
        ack(root)
        print("acked: .push/state.json updated")
        return
    if "--status" in argv:
        changed, removed, _ = plan(root, "--all" in argv)
        for e in changed:
            print("changed", e["rel"])
        for r in removed:
            print("removed", ".".join([r["service"]] + r["names"]))
        print(f"{len(changed)} changed, {len(removed)} removed")
        return
    paths, changed, removed = write_payloads(root, "--all" in argv)
    if not paths:
        print("nothing to push")
        return
    for p in paths:
        print(f"{p.relative_to(root).as_posix()}  {p.stat().st_size} bytes")
    print(f"{len(changed)} changed, {len(removed)} removed; paste each payload into execute_luau, then: "
          f"python -I tools/push.py --ack")


if __name__ == "__main__":
    main(sys.argv[1:])
```

Run: `python -I tools/test_push.py`
Expected: `Ran 8 tests ... OK`.

- [ ] **Step 10: Write the Studio spec helper, the smoke spec and the runner**

`tests/studio/_t.luau`:
```luau
--!nonstrict
-- Check helper for Studio specs. A spec returns function(T) and ends with `return t:done()`; a failed check errors,
-- and tools/studio/run_specs.luau reports it as FAIL.
local T = {}
T.__index = T

function T.new(name: string)
	return setmetatable({ name = name, n = 0 }, T)
end

function T:ok(value: any, msg: string?)
	self.n += 1
	if not value then
		error(self.name .. ": " .. (msg or "expected a truthy value"), 2)
	end
end

function T:eq(actual: any, expected: any, msg: string?)
	self.n += 1
	if actual ~= expected then
		error(string.format("%s: %s: expected %s, got %s", self.name, msg or "values differ", tostring(expected), tostring(actual)), 2)
	end
end

function T:near(actual: number, expected: number, eps: number, msg: string?)
	self.n += 1
	if math.abs(actual - expected) > eps then
		error(string.format("%s: %s: expected %s +/- %s, got %s", self.name, msg or "not near", tostring(expected), tostring(eps), tostring(actual)), 2)
	end
end

function T:done(): string
	return "ok (" .. self.n .. " checks)"
end

return T
```

`tests/studio/Smoke.spec.luau`:
```luau
-- The pushed Shared modules load inside Studio and point at this place.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(T)
	local t = T.new("Smoke")
	local Config = require(ReplicatedStorage.Shared.Config)
	t:eq(Config.PLACE_ID, game.PlaceId, "Config.PLACE_ID is this place")
	t:eq(Config.CAR_COUNT, 10, "CAR_COUNT")
	t:eq(Config.CAR_TIME, 45, "CAR_TIME")
	return t:done()
end
```

`tools/studio/run_specs.luau`:
```luau
-- tools/studio/run_specs.luau: paste as the code of execute_luau (datamodel_type "Edit", the Metro Anomaly studio
-- id). Swaps every pushed ModuleScript for a fresh clone first (execute_luau's require cache survives edits), runs each
-- ServerStorage.Tests.*.spec, then compile-checks every pushed script. Set ONLY to run the specs whose name contains it.
assert(game.PlaceId == 129381669307387, "run_specs refused: this is not the Metro Anomaly [HORRROR] place")
local ONLY: string? = nil
local RunService = game:GetService("RunService")
local SS = game:GetService("ServerStorage")
local roots = {
	game:GetService("ReplicatedStorage"):FindFirstChild("Shared"),
	game:GetService("ServerScriptService"):FindFirstChild("Server"),
	game:GetService("StarterPlayer").StarterPlayerScripts:FindFirstChild("Client"),
	SS:FindFirstChild("Tests"),
}
local tests = SS:FindFirstChild("Tests")
assert(tests, "ServerStorage.Tests is missing: push first (python -I tools/push.py)")

if not RunService:IsRunning() then
	for _, root in roots do
		if root then
			local modules = {}
			for _, d in root:GetDescendants() do
				if d:IsA("ModuleScript") then
					table.insert(modules, d)
				end
			end
			for _, m in modules do
				local fresh = m:Clone()
				fresh.Parent = m.Parent
				m:Destroy()
			end
		end
	end
end

local helper = tests:FindFirstChild("_t")
assert(helper, "ServerStorage.Tests._t is missing")
local T = require(helper)
local lines, failed = {}, 0
local specs = {}
for _, s in tests:GetChildren() do
	if s:IsA("ModuleScript") and string.sub(s.Name, -5) == ".spec" and (ONLY == nil or string.find(s.Name, ONLY, 1, true)) then
		table.insert(specs, s)
	end
end
table.sort(specs, function(a, b)
	return a.Name < b.Name
end)
for _, spec in specs do
	local ok, res = pcall(function()
		return require(spec)(T)
	end)
	if not ok then
		failed += 1
	end
	table.insert(lines, spec.Name .. ": " .. (if ok then tostring(res) else "FAIL " .. tostring(res)))
end

local bad = {}
if loadstring then
	for _, root in roots do
		if root then
			for _, d in root:GetDescendants() do
				if d:IsA("LuaSourceContainer") then
					local fn, err = loadstring((d :: any).Source)
					if not fn then
						table.insert(bad, d:GetFullName() .. ": " .. tostring(err))
					end
				end
			end
		end
	end
	table.insert(lines, "compile: " .. (if #bad == 0 then "all ok" else table.concat(bad, "\n")))
else
	table.insert(lines, "compile: skipped (loadstring unavailable here)")
end
table.insert(lines, if failed == 0 and #bad == 0 then "ALL STUDIO SPECS PASS" else ("STUDIO SPECS FAILED: " .. (failed + #bad)))
return table.concat(lines, "\n")
```

- [ ] **Step 11: Run the Studio specs before pushing (expected to fail)**

Call `mcp__Roblox_Studio__list_roblox_studios`, note STUDIO_ID (the "Metro Anomaly [HORRROR]" entry). Run Studio specs (Conventions).
Expected: an error containing `ServerStorage.Tests is missing: push first`.

- [ ] **Step 12: Push everything**

Run: `python -I tools/push.py --all`
Expected: `.push/payload_1.luau  <n> bytes` and `3 changed, 0 removed` (`src/shared/Config.luau`, `tests/studio/_t.luau`, `tests/studio/Smoke.spec.luau`; `tests/unit/` and `tools/` are never pushed).
Paste the payload into `execute_luau` (Edit, STUDIO_ID). Expected: `payload 1/1: 3 change(s) applied`. Then `python -I tools/push.py --ack`.

- [ ] **Step 13: Run the Studio specs to verify they pass**

Run Studio specs. Expected:
```
Smoke.spec: ok (3 checks)
compile: all ok
ALL STUDIO SPECS PASS
```

- [ ] **Step 14: Run all local tests**

Run: `bash tools/test.sh`
Expected: `ALL LOCAL TESTS PASS`.

- [ ] **Step 15: Commit**

```bash
git add -A
git commit -m "chore: tooling for M1 (push payloads, Lune tests, Studio spec runner) and Config" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 2: Rng, CarSpec and CarLayout

**Files:**
- Create: `src/shared/Rng.luau`, `src/shared/CarSpec.luau`, `src/shared/CarLayout.luau`
- Test: `tests/unit/rng.spec.luau`, `tests/unit/carspec.spec.luau`, `tests/unit/carlayout.spec.luau`

**Interfaces:**
- Consumes: `Config.PASSENGER_WEIGHTS`, `Config.COMMUTER_VARIANTS` (Task 1).
- Produces:
  - `Rng.new(seed: number) -> Rng`; methods `nextU32(): number`, `nextFloat(): number` in [0,1), `int(lo, hi): number` inclusive, `pick(list) -> T`, `weighted({{value, weight}}) -> T`, `shuffle(list) -> {T}` (copy).
  - `CarSpec` constants (`LENGTH` 60, `WIDTH` 10, `HEIGHT` 8.5, `WALL`, `INNER_HALF_WIDTH`, `BENCH`, `BENCH_CENTERS_X`, `BENCH_BAY`, `SEATS_PER_BENCH`, `SEAT_PITCH`, `SEAT_CUSHION_HEIGHT`, `SEAT_HIP_HEIGHT`, `SEAT_HIP_FROM_WALL`, `ENTRY`, `END_DOOR`, `SIDE_DOOR_HEIGHT`, `WINDOW`, `WALL_SEGMENTS`, `LIGHTS`, `POLES`, `HANDRAILS`, `POSTER_Y`, `POSTER_SIZE`, `POSTERS`, `PROPS`, `LED`, `TUNNEL`, `HITBOX_SEATED {size, offset}`, `HITBOX_STANDING {size}`, `STAND_FORWARD`, `BOUNDS_MARGIN`), `CarSpec.SEATS: {Seat}` where `Seat = {id, side "L"|"R", index, bay "A"|"C", x, y, z, facing}`; functions `seat(id) -> Seat?`, `seatIds() -> {string}`, `adjacent(id) -> {string}`, `freeAdjacent(id, occupied: {string}) -> {string}`, `isInside(p: {X,Y,Z}, margin) -> boolean`.
  - `CarLayout.generate(rng, config, carSpec) -> Layout` with `Layout = {count: number, slots: {string}, outfits: {string}, fakeIndex: number}`; `CarLayout.fakeSlot(layout) -> string`.

- [ ] **Step 1: Write the failing Rng test**

`tests/unit/rng.spec.luau`:
```luau
local T = require("./t")
local Rng = require("../../src/shared/Rng")

T.test("xorshift32 reference sequence for seed 1", function()
	local r = Rng.new(1)
	T.eq(r:nextU32(), 270369, "1st")
	T.eq(r:nextU32(), 67634689, "2nd")
	T.eq(r:nextU32(), 2647435461, "3rd")
end)

T.test("seed 0 does not lock the generator at 0", function()
	local r = Rng.new(0)
	T.ok(r:nextU32() ~= 0, "non-zero output")
end)

T.test("same seed, same sequence", function()
	local a, b = Rng.new(987654), Rng.new(987654)
	for i = 1, 50 do
		T.eq(a:nextU32(), b:nextU32(), "draw " .. i)
	end
end)

T.test("int stays inclusive and hits every value", function()
	local r = Rng.new(42)
	local seen = {}
	for _ = 1, 2000 do
		local v = r:int(1, 6)
		T.ok(v >= 1 and v <= 6 and v == math.floor(v), "value " .. v)
		seen[v] = true
	end
	for v = 1, 6 do
		T.ok(seen[v], "never drew " .. v)
	end
end)

T.test("nextFloat is in [0, 1)", function()
	local r = Rng.new(7)
	for _ = 1, 2000 do
		local f = r:nextFloat()
		T.ok(f >= 0 and f < 1, "float " .. f)
	end
end)

T.test("weighted follows the weights", function()
	local r = Rng.new(2026)
	local entries = { { value = "a", weight = 0.2 }, { value = "b", weight = 0.7 }, { value = "c", weight = 0.1 } }
	local n = { a = 0, b = 0, c = 0 }
	for _ = 1, 10000 do
		local v = r:weighted(entries)
		n[v] += 1
	end
	T.near(n.a / 10000, 0.2, 0.03, "a")
	T.near(n.b / 10000, 0.7, 0.03, "b")
	T.near(n.c / 10000, 0.1, 0.03, "c")
end)

T.test("shuffle returns a permutation and leaves the input alone", function()
	local r = Rng.new(5)
	local input = { 1, 2, 3, 4, 5, 6, 7, 8 }
	local out = r:shuffle(input)
	T.eq(#out, 8, "length")
	table.sort(out)
	for i = 1, 8 do
		T.eq(out[i], i, "element " .. i)
		T.eq(input[i], i, "input untouched " .. i)
	end
end)

T.test("pick and int reject bad input", function()
	local r = Rng.new(3)
	T.errors(function()
		r:pick({})
	end, "empty list")
	T.errors(function()
		r:int(5, 1)
	end, "hi < lo")
end)

T.finish()
```

Run: `bash tools/test.sh rng`
Expected: FAIL with `could not resolve child component "Rng"`.

- [ ] **Step 2: Write `src/shared/Rng.luau`**

```luau
--!strict
-- Seeded xorshift32. Pure Luau (no Roblox Random) so the server and the Lune tests share one sequence per seed.
local Rng = {}
Rng.__index = Rng

local TWO32 = 4294967296
local FALLBACK_SEED = 2463534242 -- xorshift32 must never hold 0

function Rng.new(seed: number)
	local s = math.floor(seed) % TWO32
	if s == 0 then
		s = FALLBACK_SEED
	end
	return setmetatable({ state = s }, Rng)
end

export type Rng = typeof(Rng.new(1))

function Rng.nextU32(self: Rng): number
	local x = self.state
	x = bit32.bxor(x, bit32.lshift(x, 13))
	x = bit32.bxor(x, bit32.rshift(x, 17))
	x = bit32.bxor(x, bit32.lshift(x, 5))
	self.state = x
	return x
end

-- [0, 1)
function Rng.nextFloat(self: Rng): number
	return self:nextU32() / TWO32
end

-- inclusive integer range
function Rng.int(self: Rng, lo: number, hi: number): number
	assert(hi >= lo, "Rng.int: hi < lo")
	return lo + self:nextU32() % (hi - lo + 1)
end

function Rng.pick<T>(self: Rng, list: { T }): T
	assert(#list > 0, "Rng.pick: empty list")
	return list[self:int(1, #list)]
end

function Rng.weighted<T>(self: Rng, entries: { { value: T, weight: number } }): T
	local total = 0
	for _, e in entries do
		total += e.weight
	end
	assert(total > 0, "Rng.weighted: weights sum to 0")
	local r = self:nextFloat() * total
	for _, e in entries do
		r -= e.weight
		if r < 0 then
			return e.value
		end
	end
	return entries[#entries].value
end

-- returns a shuffled copy (Fisher-Yates); the input is not changed
function Rng.shuffle<T>(self: Rng, list: { T }): { T }
	local out = table.clone(list)
	for i = #out, 2, -1 do
		local j = self:int(1, i)
		out[i], out[j] = out[j], out[i]
	end
	return out
end

return Rng
```

Run: `bash tools/test.sh rng`
Expected: `8 passed, 0 failed`.

- [ ] **Step 3: Write the failing CarSpec test (includes Review Focus 3: leaving the car)**

`tests/unit/carspec.spec.luau`:
```luau
local T = require("./t")
local CarSpec = require("../../src/shared/CarSpec")

local PER_SIDE = #CarSpec.BENCH_CENTERS_X * CarSpec.SEATS_PER_BENCH
local PER_BAY = 2 * CarSpec.SEATS_PER_BENCH -- two benches per bay

T.test("one seat per bench place, unique ids", function()
	T.eq(#CarSpec.SEATS, 2 * PER_SIDE, "seat count")
	local seen = {}
	for _, s in CarSpec.SEATS do
		T.ok(not seen[s.id], "duplicate " .. s.id)
		seen[s.id] = true
		T.eq(CarSpec.seat(s.id), s, "lookup " .. s.id)
	end
	T.eq(#CarSpec.seatIds(), 2 * PER_SIDE, "seatIds")
end)

T.test("seats sit inside the car, facing the aisle", function()
	for _, s in CarSpec.SEATS do
		T.ok(CarSpec.isInside({ X = s.x, Y = s.y, Z = s.z }, 0), s.id .. " outside")
		T.ok(math.abs(s.z) < CarSpec.INNER_HALF_WIDTH, s.id .. " inside the wall")
		T.eq(s.facing, if s.z < 0 then 1 else -1, s.id .. " faces the aisle")
	end
end)

T.test("adjacency is symmetric and stays inside a bay", function()
	for _, s in CarSpec.SEATS do
		for _, a in CarSpec.adjacent(s.id) do
			T.ok(table.find(CarSpec.adjacent(a), s.id) ~= nil, s.id .. " <-> " .. a)
			T.eq(CarSpec.seat(a).bay, s.bay, "bay of " .. a)
		end
	end
	T.eq(table.concat(CarSpec.adjacent("L1"), ","), "L2", "end seat")
	T.eq(table.concat(CarSpec.adjacent("L" .. PER_BAY), ","), "L" .. (PER_BAY - 1), "bay A ends at L" .. PER_BAY)
	T.eq(table.concat(CarSpec.adjacent("L" .. (PER_BAY + 1)), ","), "L" .. (PER_BAY + 2), "bay C starts after it")
	T.eq(#CarSpec.adjacent("nope"), 0, "unknown id")
end)

T.test("freeAdjacent skips occupied seats", function()
	T.eq(table.concat(CarSpec.freeAdjacent("L3", { "L2" }), ","), "L4", "L2 taken")
	T.eq(#CarSpec.freeAdjacent("L3", { "L2", "L4" }), 0, "both taken")
end)

T.test("wall segments cover the car end to end", function()
	local x = -CarSpec.LENGTH / 2
	for i, seg in CarSpec.WALL_SEGMENTS do
		T.near(seg.x0, x, 1e-9, "segment " .. i .. " start")
		T.ok(seg.x1 > seg.x0, "segment " .. i .. " length")
		x = seg.x1
	end
	T.near(x, CarSpec.LENGTH / 2, 1e-9, "last segment end")
end)

T.test("isInside keeps the player in the car (Review Focus: leaving the car)", function()
	T.ok(CarSpec.isInside({ X = 0, Y = 3, Z = 0 }, CarSpec.BOUNDS_MARGIN), "aisle")
	T.ok(not CarSpec.isInside({ X = 31.5, Y = 3, Z = 0 }, CarSpec.BOUNDS_MARGIN), "past the exit door")
	T.ok(not CarSpec.isInside({ X = 0, Y = 3, Z = 6 }, CarSpec.BOUNDS_MARGIN), "through a side wall")
	T.ok(not CarSpec.isInside({ X = 0, Y = -5, Z = 0 }, CarSpec.BOUNDS_MARGIN), "under the floor")
	T.ok(not CarSpec.isInside({ X = 0, Y = 20, Z = 0 }, CarSpec.BOUNDS_MARGIN), "above the roof")
end)

T.test("seated hitboxes of neighbours don't overlap", function()
	T.ok(CarSpec.HITBOX_SEATED.size.x < CarSpec.SEAT_PITCH, "hitbox narrower than seat pitch")
end)

T.finish()
```

Run: `bash tools/test.sh carspec`
Expected: FAIL with `could not resolve child component "CarSpec"`.

- [ ] **Step 4: Write `src/shared/CarSpec.luau`**

```luau
--!strict
-- Geometry of the one metro car, in car space: origin at the floor-top centre, X along the car (entry door at -X,
-- exit door at +X), Y up, Z across. Pure data so tools/studio/build_car.luau, the server and Lune all agree.
local CarSpec = {}

CarSpec.LENGTH = 60
CarSpec.WIDTH = 10
CarSpec.HEIGHT = 8.5
CarSpec.WALL = 0.4
CarSpec.INNER_HALF_WIDTH = 4.8

-- ForgeGUI seat row (assets/manifest.json metro_seats): front faces -Z, pivot bottom-centre
CarSpec.BENCH = { width = 5.536, depth = 2.158, height = 2.834 }
CarSpec.BENCH_CENTERS_X = { -23.0, -17.4, 17.4, 23.0 }
CarSpec.BENCH_BAY = { "A", "A", "C", "C" }
CarSpec.SEATS_PER_BENCH = 3
CarSpec.SEAT_PITCH = 1.85
CarSpec.SEAT_CUSHION_HEIGHT = 1.6
CarSpec.SEAT_HIP_HEIGHT = 1.95 -- hip-joint midpoint of a seated commuter above the floor
CarSpec.SEAT_HIP_FROM_WALL = 0.95

CarSpec.ENTRY = { x = -27, y = 3.2, z = 0 } -- HumanoidRootPart position; the player faces +X
CarSpec.END_DOOR = { width = 4, height = 7 }
CarSpec.SIDE_DOOR_HEIGHT = 7
CarSpec.WINDOW = { bottom = 3.4, top = 6.6, maxPane = 5.6, mullion = 0.3 }
CarSpec.WALL_SEGMENTS = {
	{ x0 = -30, x1 = -28.5, kind = "pier" },
	{ x0 = -28.5, x1 = -12, kind = "window" },
	{ x0 = -12, x1 = -10, kind = "pier" },
	{ x0 = -10, x1 = -6, kind = "door" },
	{ x0 = -6, x1 = 6, kind = "window" },
	{ x0 = 6, x1 = 10, kind = "door" },
	{ x0 = 10, x1 = 12, kind = "pier" },
	{ x0 = 12, x1 = 28.5, kind = "window" },
	{ x0 = 28.5, x1 = 30, kind = "pier" },
}
CarSpec.LIGHTS = { x = { -21, -7, 7, 21 }, z = 2.2, length = 13.5 }
CarSpec.POLES = { { x = -8, z = -2.4 }, { x = -8, z = 2.4 }, { x = 8, z = -2.4 }, { x = 8, z = 2.4 } }
CarSpec.HANDRAILS = { { x = -20, z = -2.3 }, { x = -20, z = 2.3 }, { x = 20, z = -2.3 }, { x = 20, z = 2.3 } }
CarSpec.POSTER_Y = 7.55
CarSpec.POSTER_SIZE = { x = 3.04, y = 1.7 }
CarSpec.POSTERS = {
	{ x = -20, side = "L", image = "ad_stillwater" },
	{ x = 20, side = "L", image = "ad_harbour" },
	{ x = -20, side = "R", image = "ad_harbour" },
	{ x = 20, side = "R", image = "ad_stillwater" },
}
CarSpec.PROPS = {
	{ model = "metro_bin", x = -28.6, z = 3.9 },
	{ model = "metro_extinguisher", x = 28.9, z = -4.4 },
}
CarSpec.LED = { x = 29.7, y = 7.75, width = 5, height = 1 }
CarSpec.TUNNEL = { halfWidth = 9, floor = -2.5, top = 13, halfLength = 45 }

-- shot targets: seated box in seat-slot space (slot faces the aisle, forward = -Z), standing box around the root
CarSpec.HITBOX_SEATED = { size = { x = 1.8, y = 5.35, z = 2.7 }, offset = { x = 0, y = 0.725, z = -0.75 } }
CarSpec.HITBOX_STANDING = { size = { x = 1.8, y = 6.4, z = 1.6 } }
CarSpec.STAND_FORWARD = 1.6 -- studs into the aisle when a seated commuter stands up
CarSpec.BOUNDS_MARGIN = 0.5

export type Seat = { id: string, side: string, index: number, bay: string, x: number, y: number, z: number, facing: number }

local seats: { Seat } = {}
local byId: { [string]: Seat } = {}
for _, side in { "L", "R" } do
	local sign = if side == "L" then -1 else 1
	local index = 0
	for b, cx in CarSpec.BENCH_CENTERS_X do
		for k = 1, CarSpec.SEATS_PER_BENCH do
			index += 1
			local seat: Seat = {
				id = side .. index,
				side = side,
				index = index,
				bay = CarSpec.BENCH_BAY[b],
				x = cx + (k - (CarSpec.SEATS_PER_BENCH + 1) / 2) * CarSpec.SEAT_PITCH,
				y = CarSpec.SEAT_HIP_HEIGHT,
				z = sign * (CarSpec.INNER_HALF_WIDTH - CarSpec.SEAT_HIP_FROM_WALL),
				facing = -sign, -- left seats look toward +Z, right seats toward -Z
			}
			table.insert(seats, seat)
			byId[seat.id] = seat
		end
	end
end
CarSpec.SEATS = seats

function CarSpec.seat(id: string): Seat?
	return byId[id]
end

function CarSpec.seatIds(): { string }
	local ids = {}
	for i, s in seats do
		ids[i] = s.id
	end
	return ids
end

function CarSpec.adjacent(id: string): { string }
	local s = byId[id]
	local out = {}
	if not s then
		return out
	end
	for _, o in seats do
		if o.side == s.side and o.bay == s.bay and math.abs(o.index - s.index) == 1 then
			table.insert(out, o.id)
		end
	end
	return out
end

function CarSpec.freeAdjacent(id: string, occupied: { string }): { string }
	local out = {}
	for _, a in CarSpec.adjacent(id) do
		if not table.find(occupied, a) then
			table.insert(out, a)
		end
	end
	return out
end

-- p in car space (plain table or Vector3: only .X/.Y/.Z are read)
function CarSpec.isInside(p: any, margin: number): boolean
	return math.abs(p.X) <= CarSpec.LENGTH / 2 + margin
		and math.abs(p.Z) <= CarSpec.WIDTH / 2 + margin
		and p.Y >= -2
		and p.Y <= CarSpec.HEIGHT + 2
end

return CarSpec
```

Run: `bash tools/test.sh carspec`
Expected: `7 passed, 0 failed`.

- [ ] **Step 5: Write the failing CarLayout test**

`tests/unit/carlayout.spec.luau`:
```luau
local T = require("./t")
local Rng = require("../../src/shared/Rng")
local Config = require("../../src/shared/Config")
local CarSpec = require("../../src/shared/CarSpec")
local CarLayout = require("../../src/shared/CarLayout")

T.test("2-4 passengers on distinct real seats, one fake", function()
	local rng = Rng.new(11)
	for _ = 1, 500 do
		local l = CarLayout.generate(rng, Config, CarSpec)
		T.ok(l.count >= 2 and l.count <= 4, "count " .. l.count)
		T.eq(#l.slots, l.count, "slots")
		T.eq(#l.outfits, l.count, "outfits")
		T.ok(l.fakeIndex >= 1 and l.fakeIndex <= l.count, "fakeIndex")
		local seen = {}
		for _, id in l.slots do
			T.ok(CarSpec.seat(id) ~= nil, "unknown seat " .. id)
			T.ok(not seen[id], "seat used twice " .. id)
			seen[id] = true
		end
		T.eq(CarLayout.fakeSlot(l), l.slots[l.fakeIndex], "fakeSlot")
	end
end)

T.test("mostly 3 passengers", function()
	local rng = Rng.new(99)
	local n = { [2] = 0, [3] = 0, [4] = 0 }
	for _ = 1, 10000 do
		local l = CarLayout.generate(rng, Config, CarSpec)
		n[l.count] += 1
	end
	T.near(n[3] / 10000, 0.7, 0.03, "share of 3")
	T.near(n[2] / 10000, 0.2, 0.03, "share of 2")
	T.near(n[4] / 10000, 0.1, 0.03, "share of 4")
end)

T.test("up to 3 passengers never share an outfit", function()
	local rng = Rng.new(5)
	for _ = 1, 300 do
		local l = CarLayout.generate(rng, Config, CarSpec)
		if l.count <= 3 then
			local seen = {}
			for _, o in l.outfits do
				T.ok(not seen[o], "outfit repeated " .. o)
				seen[o] = true
			end
		end
	end
end)

T.test("same seed, same layout", function()
	local a = CarLayout.generate(Rng.new(1234), Config, CarSpec)
	local b = CarLayout.generate(Rng.new(1234), Config, CarSpec)
	T.eq(a.count, b.count, "count")
	T.eq(table.concat(a.slots, ","), table.concat(b.slots, ","), "slots")
	T.eq(table.concat(a.outfits, ","), table.concat(b.outfits, ","), "outfits")
	T.eq(a.fakeIndex, b.fakeIndex, "fake")
end)

T.finish()
```

Run: `bash tools/test.sh carlayout`
Expected: FAIL with `could not resolve child component "CarLayout"`.

- [ ] **Step 6: Write `src/shared/CarLayout.luau`**

```luau
--!strict
-- One car's seeded layout: how many commuters, which seats, which outfit each wears, and which one is fake.
-- Dependencies are passed in (rng, config, carSpec) so this stays pure and Lune-testable.
local CarLayout = {}

export type Layout = {
	count: number,
	slots: { string },
	outfits: { string },
	fakeIndex: number,
}

function CarLayout.generate(rng: any, config: any, carSpec: any): Layout
	local count = rng:weighted(config.PASSENGER_WEIGHTS)
	local ids = rng:shuffle(carSpec.seatIds())
	local slots = {}
	for i = 1, count do
		slots[i] = ids[i]
	end
	local variants = rng:shuffle(config.COMMUTER_VARIANTS)
	local outfits = {}
	for i = 1, count do
		outfits[i] = variants[(i - 1) % #variants + 1]
	end
	return { count = count, slots = slots, outfits = outfits, fakeIndex = rng:int(1, count) }
end

function CarLayout.fakeSlot(layout: Layout): string
	return layout.slots[layout.fakeIndex]
end

return CarLayout
```

Run: `bash tools/test.sh carlayout`
Expected: `4 passed, 0 failed`.

- [ ] **Step 7: Push and run the Studio specs**

Push (Conventions), then run Studio specs. Expected: `Smoke.spec: ok (3 checks)`, `compile: all ok`, `ALL STUDIO SPECS PASS`.

- [ ] **Step 8: Commit**

```bash
git add src/shared/Rng.luau src/shared/CarSpec.luau src/shared/CarLayout.luau tests/unit/rng.spec.luau tests/unit/carspec.spec.luau tests/unit/carlayout.spec.luau
git commit -m "feat: seeded Rng, car geometry spec and seeded car layouts" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 3: AnomalyCatalog, AnomalyDirector and AnomalyRegistry

**Files:**
- Create: `src/shared/AnomalyCatalog.luau`, `src/shared/AnomalyDirector.luau`, `src/shared/AnomalyRegistry.luau`
- Test: `tests/unit/catalog.spec.luau`, `tests/unit/director.spec.luau`, `tests/studio/Registry.spec.luau`

**Interfaces:**
- Consumes: `Rng`, `Config.NO_REPEAT_WITHIN`, `Config.MAX_DIFFICULTY_BY_CAR`, `CarSpec.freeAdjacent`, `CarLayout.generate` (Tasks 1-2).
- Produces:
  - Anomaly definition shape (every module in `src/shared/Anomalies/`): `{id: string (= module name), name: string, group: "body"|"behaviour"|"props"|"reflection"|"rule"|"duo"|"attacker", difficulty: 1|2|3, soloOk: boolean, duoOnly: boolean, requires: {minPassengers: number?, needsFreeAdjacentSeat: boolean?}, server: ((ctx) -> (() -> ())?)?, client: ((ctx) -> (() -> ())?)?}`. At least one of `server`/`client`. Roblox globals only inside those functions.
  - `AnomalyCatalog.new(defs) -> Catalog` (errors on bad definitions); `catalog.list` (sorted by id), `catalog.byId`, `catalog:get(id) -> Def?`.
  - `AnomalyDirector.fits(def, args) -> boolean`, `AnomalyDirector.candidates(catalog, args, capDifficulty) -> {Def}`, `AnomalyDirector.pick(catalog, args) -> Def?` with `args = {layout, carNumber, history: {string}, found: {[string]: boolean}, duo: boolean, rng, config, carSpec}`.
  - `require(ReplicatedStorage.Shared.AnomalyRegistry)` returns the catalog of every module in `Shared.Anomalies`.

- [ ] **Step 1: Write the failing catalog test**

`tests/unit/catalog.spec.luau`:
```luau
local T = require("./t")
local AnomalyCatalog = require("../../src/shared/AnomalyCatalog")

local function def(id: string, extra: { [string]: any }?): any
	local d: { [string]: any } = {
		id = id,
		name = id,
		group = "body",
		difficulty = 1,
		soloOk = true,
		duoOnly = false,
		requires = {},
		client = function() end,
	}
	for k, v in extra or {} do
		d[k] = v
	end
	return d
end

T.test("indexes by id and sorts the list", function()
	local c = AnomalyCatalog.new({ def("Zed"), def("Alpha"), def("Mid") })
	T.eq(#c.list, 3, "count")
	T.eq(c.list[1].id, "Alpha", "first")
	T.eq(c.list[3].id, "Zed", "last")
	T.eq(c:get("Mid").id, "Mid", "get")
	T.eq(c:get("Nope"), nil, "missing id")
end)

T.test("rejects bad definitions", function()
	T.errors(function()
		AnomalyCatalog.new({ def("A"), def("A") })
	end, "duplicate anomaly id A")
	T.errors(function()
		AnomalyCatalog.new({ def("A", { group = "weird" }) })
	end, "unknown group")
	T.errors(function()
		AnomalyCatalog.new({ def("A", { difficulty = 4 }) })
	end, "difficulty must be 1-3")
	T.errors(function()
		AnomalyCatalog.new({ def("A", { requires = { minPasengers = 3 } }) })
	end, "unknown requirement minPasengers")
	T.errors(function()
		AnomalyCatalog.new({ def("A", { requires = { minPassengers = "3" } }) })
	end, "must be a number")
	T.errors(function()
		AnomalyCatalog.new({ def("A", { client = false }) })
	end, "client must be a function")
	T.errors(function()
		local d = def("A")
		d.client = nil
		AnomalyCatalog.new({ d })
	end, "needs a server or client function")
end)

T.finish()
```

Run: `bash tools/test.sh catalog`
Expected: FAIL with `could not resolve child component "AnomalyCatalog"`.

- [ ] **Step 2: Write `src/shared/AnomalyCatalog.luau`**

```luau
--!strict
-- Validates anomaly definitions and indexes them by id. Pure: the Roblox loader is AnomalyRegistry.
local AnomalyCatalog = {}
AnomalyCatalog.__index = AnomalyCatalog

AnomalyCatalog.GROUPS = {
	body = true,
	behaviour = true,
	props = true,
	reflection = true,
	rule = true,
	duo = true,
	attacker = true,
}
AnomalyCatalog.REQUIREMENTS = { minPassengers = "number", needsFreeAdjacentSeat = "boolean" }

export type Def = {
	id: string,
	name: string,
	group: string,
	difficulty: number,
	soloOk: boolean,
	duoOnly: boolean,
	requires: { minPassengers: number?, needsFreeAdjacentSeat: boolean? },
	server: ((ctx: any) -> (() -> ())?)?,
	client: ((ctx: any) -> (() -> ())?)?,
}

local function check(def: any)
	local id = def.id
	assert(type(id) == "string" and id ~= "", "anomaly without an id")
	assert(type(def.name) == "string" and def.name ~= "", id .. ": name missing")
	assert(AnomalyCatalog.GROUPS[def.group], id .. ": unknown group " .. tostring(def.group))
	assert(def.difficulty == 1 or def.difficulty == 2 or def.difficulty == 3, id .. ": difficulty must be 1-3")
	assert(type(def.soloOk) == "boolean" and type(def.duoOnly) == "boolean", id .. ": soloOk/duoOnly must be booleans")
	assert(type(def.requires) == "table", id .. ": requires must be a table")
	for key, value in def.requires do
		local kind = AnomalyCatalog.REQUIREMENTS[key]
		assert(kind ~= nil, id .. ": unknown requirement " .. tostring(key))
		assert(type(value) == kind, id .. ": requirement " .. key .. " must be a " .. kind)
	end
	assert(def.server == nil or type(def.server) == "function", id .. ": server must be a function")
	assert(def.client == nil or type(def.client) == "function", id .. ": client must be a function")
	assert(def.server ~= nil or def.client ~= nil, id .. ": needs a server or client function")
end

function AnomalyCatalog.new(defs: { any })
	local byId: { [string]: Def } = {}
	local list: { Def } = {}
	for _, def in defs do
		check(def)
		assert(byId[def.id] == nil, "duplicate anomaly id " .. def.id)
		byId[def.id] = def
		table.insert(list, def)
	end
	table.sort(list, function(a, b)
		return a.id < b.id
	end)
	return setmetatable({ list = list, byId = byId }, AnomalyCatalog)
end

export type Catalog = typeof(AnomalyCatalog.new({}))

function AnomalyCatalog.get(self: Catalog, id: string): Def?
	return self.byId[id]
end

return AnomalyCatalog
```

Run: `bash tools/test.sh catalog`
Expected: `2 passed, 0 failed`.

- [ ] **Step 3: Write the failing director test**

`tests/unit/director.spec.luau`:
```luau
local T = require("./t")
local Rng = require("../../src/shared/Rng")
local Config = require("../../src/shared/Config")
local CarSpec = require("../../src/shared/CarSpec")
local CarLayout = require("../../src/shared/CarLayout")
local AnomalyCatalog = require("../../src/shared/AnomalyCatalog")
local AnomalyDirector = require("../../src/shared/AnomalyDirector")

local function def(id: string, difficulty: number, extra: { [string]: any }?): any
	local d: { [string]: any } = {
		id = id,
		name = id,
		group = "body",
		difficulty = difficulty,
		soloOk = true,
		duoOnly = false,
		requires = {},
		client = function() end,
	}
	for k, v in extra or {} do
		d[k] = v
	end
	return d
end

local function args(layout: any, carNumber: number, history: { string }?, found: { [string]: boolean }?, rng: any?): any
	return {
		layout = layout,
		carNumber = carNumber,
		history = history or {},
		found = found or {},
		duo = false,
		rng = rng or Rng.new(1),
		config = Config,
		carSpec = CarSpec,
	}
end

local THREE = { count = 3, slots = { "L2", "L5", "R7" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }

T.test("never picks a duo-only or non-solo anomaly in a solo run", function()
	local c = AnomalyCatalog.new({
		def("Duo", 1, { duoOnly = true, soloOk = false, group = "duo" }),
		def("NotSolo", 1, { soloOk = false }),
		def("Solo", 1),
	})
	for i = 1, 50 do
		T.eq(AnomalyDirector.pick(c, args(THREE, 10, {}, {}, Rng.new(i))).id, "Solo", "seed " .. i)
	end
end)

T.test("never picks an anomaly whose requirements don't fit the layout", function()
	local c = AnomalyCatalog.new({
		def("NeedsSeat", 1, { requires = { needsFreeAdjacentSeat = true } }),
		def("NeedsFour", 1, { requires = { minPassengers = 4 } }),
		def("Plain", 1),
	})
	-- fake on L2 with L1 and L3 taken: no free neighbour; only 3 passengers
	local boxedIn = { count = 3, slots = { "L2", "L1", "L3" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }
	for i = 1, 50 do
		T.eq(AnomalyDirector.pick(c, args(boxedIn, 10, {}, {}, Rng.new(i))).id, "Plain", "seed " .. i)
	end
	T.ok(AnomalyDirector.fits(c:get("NeedsSeat"), args(THREE, 10)), "L2 has free neighbours in THREE")
end)

T.test("no repeat within 2 cars over a long random run", function()
	local c = AnomalyCatalog.new({ def("A", 1), def("B", 1), def("C", 1), def("D", 2), def("E", 2), def("F", 3) })
	local rng = Rng.new(77)
	local history = {}
	for car = 1, 300 do
		local carNumber = 10 - (car - 1) % 10
		local layout = CarLayout.generate(rng, Config, CarSpec)
		local d = AnomalyDirector.pick(c, args(layout, carNumber, history, {}, rng))
		T.ok(d ~= nil, "car " .. car .. " got nothing")
		T.ok(history[#history] ~= d.id and history[#history - 1] ~= d.id, "repeat of " .. d.id .. " at car " .. car)
		table.insert(history, d.id)
	end
end)

T.test("early cars only get easy anomalies while easy ones are available", function()
	local c = AnomalyCatalog.new({ def("Easy1", 1), def("Easy2", 1), def("Easy3", 1), def("Hard", 3) })
	for i = 1, 50 do
		T.ok(AnomalyDirector.pick(c, args(THREE, 10, {}, {}, Rng.new(i))).id ~= "Hard", "seed " .. i)
	end
end)

T.test("relaxes the difficulty cap rather than repeating", function()
	local c = AnomalyCatalog.new({ def("Easy1", 1), def("Easy2", 1), def("Hard", 3) })
	local d = AnomalyDirector.pick(c, args(THREE, 10, { "Easy1", "Easy2" }))
	T.eq(d.id, "Hard", "only Hard is allowed by the repeat rule")
end)

T.test("undiscovered anomalies come first", function()
	local c = AnomalyCatalog.new({ def("A", 1), def("B", 1), def("C", 1) })
	for i = 1, 50 do
		T.eq(AnomalyDirector.pick(c, args(THREE, 10, {}, { A = true, B = true }, Rng.new(i))).id, "C", "seed " .. i)
	end
end)

T.test("returns nil when nothing fits at all", function()
	local c = AnomalyCatalog.new({ def("Only", 1) })
	T.eq(AnomalyDirector.pick(c, args(THREE, 10, { "Only" })), nil, "blocked by the repeat rule")
end)

T.finish()
```

Run: `bash tools/test.sh director`
Expected: FAIL with `could not resolve child component "AnomalyDirector"`.

- [ ] **Step 4: Write `src/shared/AnomalyDirector.luau`**

```luau
--!strict
-- Picks the anomaly for a car (spec section 4, Selection): only anomalies whose requirements fit the layout, never
-- the same one twice within NO_REPEAT_WITHIN cars, undiscovered ones first, harder ones only in later cars.
local AnomalyDirector = {}

export type Args = {
	layout: { count: number, slots: { string }, fakeIndex: number },
	carNumber: number,
	history: { string }, -- anomaly ids of earlier cars, most recent last
	found: { [string]: boolean },
	duo: boolean,
	rng: any,
	config: any,
	carSpec: any,
}

function AnomalyDirector.fits(def: any, args: Args): boolean
	if def.duoOnly and not args.duo then
		return false
	end
	if not args.duo and not def.soloOk then
		return false
	end
	local req = def.requires
	if req.minPassengers and args.layout.count < req.minPassengers then
		return false
	end
	if req.needsFreeAdjacentSeat then
		local fakeSlot = args.layout.slots[args.layout.fakeIndex]
		if #args.carSpec.freeAdjacent(fakeSlot, args.layout.slots) == 0 then
			return false
		end
	end
	return true
end

local function recent(history: { string }, n: number): { [string]: boolean }
	local out = {}
	for i = math.max(1, #history - n + 1), #history do
		out[history[i]] = true
	end
	return out
end

function AnomalyDirector.candidates(catalog: any, args: Args, capDifficulty: boolean): { any }
	local blocked = recent(args.history, args.config.NO_REPEAT_WITHIN)
	local cap = args.config.MAX_DIFFICULTY_BY_CAR[args.carNumber] or 3
	local out = {}
	for _, def in catalog.list do
		if not blocked[def.id] and AnomalyDirector.fits(def, args) and (not capDifficulty or def.difficulty <= cap) then
			table.insert(out, def)
		end
	end
	return out
end

-- returns nil only when nothing fits even without the difficulty cap; the caller then rolls a new layout
function AnomalyDirector.pick(catalog: any, args: Args): any?
	local pool = AnomalyDirector.candidates(catalog, args, true)
	if #pool == 0 then
		pool = AnomalyDirector.candidates(catalog, args, false)
	end
	if #pool == 0 then
		return nil
	end
	local fresh = {}
	for _, def in pool do
		if not args.found[def.id] then
			table.insert(fresh, def)
		end
	end
	if #fresh > 0 then
		pool = fresh
	end
	return args.rng:pick(pool)
end

return AnomalyDirector
```

Run: `bash tools/test.sh director`
Expected: `7 passed, 0 failed`.

- [ ] **Step 5: Write the failing Studio registry spec and push it**

`tests/studio/Registry.spec.luau`:
```luau
-- Every module in Shared.Anomalies is in the catalog, and the director can pick from it inside Studio.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(T)
	local t = T.new("Registry")
	local Shared = ReplicatedStorage.Shared
	local catalog = require(Shared.AnomalyRegistry)
	local folder = Shared:FindFirstChild("Anomalies")
	local modules = 0
	for _, m in (if folder then folder:GetChildren() else {}) do
		if m:IsA("ModuleScript") then
			modules += 1
			t:ok(catalog:get(m.Name), "module " .. m.Name .. " is in the catalog under its own name")
		end
	end
	t:eq(#catalog.list, modules, "catalog size matches Shared.Anomalies")
	if modules > 0 then
		local Rng = require(Shared.Rng)
		local Config = require(Shared.Config)
		local CarSpec = require(Shared.CarSpec)
		local CarLayout = require(Shared.CarLayout)
		local AnomalyDirector = require(Shared.AnomalyDirector)
		local rng = Rng.new(5)
		local def = AnomalyDirector.pick(catalog, {
			layout = CarLayout.generate(rng, Config, CarSpec),
			carNumber = 10,
			history = {},
			found = {},
			duo = false,
			rng = rng,
			config = Config,
			carSpec = CarSpec,
		})
		t:ok(def ~= nil, "the director picks an anomaly for car 10")
	end
	return t:done()
end
```

Push, then run Studio specs.
Expected: `Registry.spec: FAIL ... AnomalyRegistry is not a valid member of Folder "ReplicatedStorage.Shared"` and `STUDIO SPECS FAILED: 1`.

- [ ] **Step 6: Write `src/shared/AnomalyRegistry.luau`**

```luau
--!nonstrict
-- Loads every ModuleScript in Shared.Anomalies into one AnomalyCatalog. Adding an anomaly = adding a module there.
local AnomalyCatalog = require(script.Parent.AnomalyCatalog)

local defs = {}
local folder = script.Parent:FindFirstChild("Anomalies")
if folder then
	for _, m in folder:GetChildren() do
		if m:IsA("ModuleScript") then
			table.insert(defs, (require :: any)(m))
		end
	end
end

return AnomalyCatalog.new(defs)
```

Push, then run Studio specs.
Expected: `Registry.spec: ok (1 checks)` (no anomaly modules yet), `ALL STUDIO SPECS PASS`.

- [ ] **Step 7: Run all local tests and commit**

Run: `bash tools/test.sh` → `ALL LOCAL TESTS PASS`.

```bash
git add src/shared/AnomalyCatalog.luau src/shared/AnomalyDirector.luau src/shared/AnomalyRegistry.luau tests/unit/catalog.spec.luau tests/unit/director.spec.luau tests/studio/Registry.spec.luau
git commit -m "feat: anomaly catalog, selection director and Studio registry" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 4: RunState

**Files:**
- Create: `src/shared/RunState.luau`
- Test: `tests/unit/runstate.spec.luau`

**Interfaces:**
- Consumes: `Config.CAR_COUNT`, `Config.CAR_TIME`, `Config.WARN_AT`.
- Produces: `RunState.new(config) -> RunState` with fields `car: number`, `phase: "idle"|"running"|"cleared"|"failed"|"ending"`, `deadline`, `warned`, `bullets: number`, `failReason: string?`; methods `startCar(now)`, `timeLeft(now) -> number`, `tick(now) -> {string}` (events `"warn"`, `"expired"`), `shoot(now, hitFake: boolean) -> "correct"|"wrong"|"late"|"rejected"`, `fail(reason) -> boolean`, `advance() -> "next"|"ending"|"invalid"`, `reset()`.

- [ ] **Step 1: Write the failing test (Review Focus 2 and 4 live here)**

`tests/unit/runstate.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local RunState = require("../../src/shared/RunState")

local function running(now: number?): any
	local s = RunState.new(Config)
	s:startCar(now or 0)
	return s
end

T.test("starts at car 10, idle", function()
	local s = RunState.new(Config)
	T.eq(s.car, 10, "car")
	T.eq(s.phase, "idle", "phase")
	T.eq(s.bullets, 0, "no bullet before the car starts")
end)

T.test("startCar arms one bullet and a 45 s timer", function()
	local s = running(100)
	T.eq(s.phase, "running", "phase")
	T.eq(s.bullets, 1, "bullets")
	T.eq(s:timeLeft(100), 45, "time left")
	T.errors(function()
		s:startCar(101)
	end, "startCar from phase running")
end)

T.test("warns once at WARN_AT, then expires", function()
	local s = running(0)
	T.eq(#s:tick(30), 0, "nothing at 15 s left")
	local e = s:tick(35)
	T.eq(e[1], "warn", "warn at 10 s left")
	T.eq(#s:tick(36), 0, "warns only once")
	e = s:tick(45)
	T.eq(e[1], "expired", "expired at the deadline")
	T.eq(s.phase, "failed", "phase")
	T.eq(s.failReason, "timeout", "reason")
	T.eq(#s:tick(46), 0, "no events after failing")
end)

T.test("a correct shot clears the car and stops the timer", function()
	local s = running(0)
	T.eq(s:shoot(10, true), "correct", "outcome")
	T.eq(s.phase, "cleared", "phase")
	T.eq(s.bullets, 0, "bullet spent")
	T.eq(#s:tick(60), 0, "no expiry after clearing")
end)

T.test("a wrong shot fails", function()
	local s = running(0)
	T.eq(s:shoot(10, false), "wrong", "outcome")
	T.eq(s.phase, "failed", "phase")
	T.eq(s.failReason, "wrong", "reason")
end)

T.test("Review Focus: a second shot in the same car is rejected and changes nothing", function()
	local s = running(0)
	T.eq(s:shoot(5, true), "correct", "first")
	T.eq(s:shoot(5.1, false), "rejected", "second after a hit")
	T.eq(s.phase, "cleared", "still cleared")
	T.eq(s.bullets, 0, "no extra bullet")
	local w = running(0)
	T.eq(w:shoot(5, false), "wrong", "first")
	T.eq(w:shoot(5.1, true), "rejected", "second after a miss cannot rescue the run")
	T.eq(w.phase, "failed", "still failed")
	local idle = RunState.new(Config)
	T.eq(idle:shoot(1, true), "rejected", "no shot before the car starts")
end)

T.test("Review Focus: a shot before the deadline wins, one at the deadline is late", function()
	local s = running(0)
	T.eq(s:shoot(44.999, true), "correct", "just in time")
	T.eq(#s:tick(45), 0, "the timer can't fail a cleared car")
	local late = running(0)
	T.eq(late:shoot(45, true), "late", "at the deadline")
	T.eq(late.phase, "failed", "phase")
	T.eq(late.failReason, "timeout", "reason")
	local ticked = running(0)
	ticked:tick(45)
	T.eq(ticked:shoot(45, true), "rejected", "after the expiry tick the shot is ignored")
end)

T.test("fail from outside only while running", function()
	local s = running(0)
	T.ok(s:fail("caught"), "fails while running")
	T.eq(s.failReason, "caught", "reason")
	T.ok(not s:fail("again"), "second fail ignored")
	T.eq(s.failReason, "caught", "reason kept")
end)

T.test("advance walks 10 -> 1 then reaches the ending", function()
	local s = RunState.new(Config)
	local now = 0
	for car = 10, 1, -1 do
		T.eq(s.car, car, "car")
		s:startCar(now)
		T.eq(s:shoot(now + 5, true), "correct", "car " .. car)
		local r = s:advance()
		T.eq(r, if car == 1 then "ending" else "next", "advance from car " .. car)
		now += 20
	end
	T.eq(s.phase, "ending", "phase")
	T.eq(s:advance(), "invalid", "nothing after the ending")
end)

T.test("advance only from cleared; reset goes back to car 10", function()
	local s = running(0)
	T.eq(s:advance(), "invalid", "running")
	s:shoot(1, true)
	s:advance()
	T.eq(s.car, 9, "car 9")
	s:startCar(10)
	s:shoot(11, false)
	T.eq(s:advance(), "invalid", "failed")
	s:reset()
	T.eq(s.car, 10, "back to car 10")
	T.eq(s.phase, "idle", "idle")
	T.eq(s.bullets, 0, "no bullet")
end)

T.finish()
```

Run: `bash tools/test.sh runstate`
Expected: FAIL with `could not resolve child component "RunState"`.

- [ ] **Step 2: Write `src/shared/RunState.luau`**

```luau
--!strict
-- The run as a pure state machine. Time is always passed in (never read here), so a shot and the timer can be
-- ordered exactly: a shot that arrives before the deadline wins, one at or after it is late.
--   idle --startCar--> running --shoot correct--> cleared --advance--> idle (next car) | ending (after car 1)
--                         |--shoot wrong / timeout / fail--> failed --reset--> idle (car CAR_COUNT)
local RunState = {}
RunState.__index = RunState

function RunState.new(config: any)
	return setmetatable({
		config = config,
		car = config.CAR_COUNT,
		phase = "idle",
		deadline = 0,
		warned = false,
		bullets = 0,
		failReason = nil :: string?,
	}, RunState)
end

export type RunState = typeof(RunState.new({ CAR_COUNT = 10 }))

function RunState.startCar(self: RunState, now: number)
	assert(self.phase == "idle", "startCar from phase " .. self.phase)
	self.phase = "running"
	self.deadline = now + self.config.CAR_TIME
	self.warned = false
	self.bullets = 1
	self.failReason = nil
end

function RunState.timeLeft(self: RunState, now: number): number
	if self.phase ~= "running" then
		return 0
	end
	return math.max(0, self.deadline - now)
end

-- returns the events this tick produced: "warn" once, then "expired"
function RunState.tick(self: RunState, now: number): { string }
	local events = {}
	if self.phase ~= "running" then
		return events
	end
	if now >= self.deadline then
		self.phase = "failed"
		self.failReason = "timeout"
		self.bullets = 0
		table.insert(events, "expired")
		return events
	end
	if not self.warned and self.deadline - now <= self.config.WARN_AT then
		self.warned = true
		table.insert(events, "warn")
	end
	return events
end

-- "correct" | "wrong" | "late" | "rejected" (no bullet, or not running: nothing changes)
function RunState.shoot(self: RunState, now: number, hitFake: boolean): string
	if self.phase ~= "running" or self.bullets < 1 then
		return "rejected"
	end
	self.bullets = 0
	if now >= self.deadline then
		self.phase = "failed"
		self.failReason = "timeout"
		return "late"
	end
	if hitFake then
		self.phase = "cleared"
		return "correct"
	end
	self.phase = "failed"
	self.failReason = "wrong"
	return "wrong"
end

-- a fail from outside the timer (an attacker reached the player, a broken rule later); false if not running
function RunState.fail(self: RunState, reason: string): boolean
	if self.phase ~= "running" then
		return false
	end
	self.phase = "failed"
	self.failReason = reason
	self.bullets = 0
	return true
end

-- "next" | "ending" | "invalid"
function RunState.advance(self: RunState): string
	if self.phase ~= "cleared" then
		return "invalid"
	end
	if self.car <= 1 then
		self.phase = "ending"
		return "ending"
	end
	self.car -= 1
	self.phase = "idle"
	return "next"
end

function RunState.reset(self: RunState)
	self.car = self.config.CAR_COUNT
	self.phase = "idle"
	self.deadline = 0
	self.warned = false
	self.bullets = 0
	self.failReason = nil
end

return RunState
```

- [ ] **Step 3: Run the test to verify it passes**

Run: `bash tools/test.sh runstate`
Expected: `10 passed, 0 failed`.

- [ ] **Step 4: Push, run the Studio specs, commit**

Push; run Studio specs → `ALL STUDIO SPECS PASS`.

```bash
git add src/shared/RunState.luau tests/unit/runstate.spec.luau
git commit -m "feat: pure run state machine (timer, one bullet, shot-vs-expiry order)" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 5: Asset library, world settings and the car template

**Files:**
- Modify: `tools/assets/forge_import.py` (axis `max`, upload label)
- Create: `tools/assets/test_forge_import.py`, `tools/assets/make_load_payload.py`, `tools/assets/test_make_load_payload.py`, `tools/assets/latest_capture.sh`
- Create: `tools/studio/build_world.luau`, `tools/studio/build_materials.luau`, `tools/studio/build_car.luau`
- Create: `tests/studio/CarTemplate.spec.luau`
- Modify: `assets/manifest.json` (three new models); Create: `assets/rbxm/metro_pole.b64`, `assets/rbxm/metro_handrail.b64`, `assets/rbxm/pistol.b64`

**Interfaces:**
- Consumes: `CarSpec` (Task 2).
- Produces (Studio): `ServerStorage.Assets.Models.{metro_seats, metro_bin, metro_extinguisher, metro_backpack, metro_pole, metro_handrail}`, `ReplicatedStorage.Assets.pistol`, MaterialVariants `metro_floor_rubber`, `metro_wall_alu`, `metro_panel_white`, and the template `ServerStorage.Assets.Car` (Model, pivot = floor-top centre) with children `Shell`, `Benches`, `Fittings`, `Props`, `Lights` (Folder of `Strip` parts, each with a `SurfaceLight`), `SeatSlots` (Folder of parts named by seat id, attributes `Side`, `Index`, `Bay`, CFrame = hip point looking at the aisle), `Passengers` (empty Folder), `Dressing` (empty Folder), `Tunnel`, `ExitDoor` (Part with a disabled `ProximityPrompt`), `EntryDoor`, `LEDDisplay` (`SurfaceGui.Text` TextLabel), `EntryPoint`, `Bounds`.
- Produces (tools): `python -I tools/assets/make_load_payload.py <Service.Folder.Path> <name>...` → `.push/load_<last folder>.luau`; `bash tools/assets/latest_capture.sh <name>`; `forge_import.py` accepts axis `max`.

- [ ] **Step 1: Write the failing forge_import axis test**

`tools/assets/test_forge_import.py`:
```python
"""Tests for forge_import.axis_index.  usage: python -I tools/assets/test_forge_import.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forge_import  # noqa: E402


class AxisTests(unittest.TestCase):
    def test_named_axes(self):
        self.assertEqual(forge_import.axis_index("x", [1, 2, 3]), 0)
        self.assertEqual(forge_import.axis_index("y", [1, 2, 3]), 1)
        self.assertEqual(forge_import.axis_index("z", [1, 2, 3]), 2)

    def test_max_picks_the_longest_side(self):
        self.assertEqual(forge_import.axis_index("max", [0.04, 0.12, 3.0]), 2)
        self.assertEqual(forge_import.axis_index("max", [0.2, 0.13, 0.03]), 0)


if __name__ == "__main__":
    unittest.main()
```

Run: `python -I tools/assets/test_forge_import.py`
Expected: FAIL with `AttributeError: module 'forge_import' has no attribute 'axis_index'`.

- [ ] **Step 2: Add the `max` axis to `tools/assets/forge_import.py`**

Replace the two usage lines of the docstring:
```python
usage: python -I forge_import.py <name> <glb url or path> <axis x|y|z> <target metres> [--tris 18000]
  axis/target: the model's real size along that axis (y = height), e.g. "y 0.55" for a 55 cm extinguisher.
```
with:
```python
usage: python -I forge_import.py <name> <glb url or path> <axis x|y|z|max> <target metres> [--tris 18000]
  axis/target: the model's real size along that axis (y = height), e.g. "y 0.55" for a 55 cm extinguisher;
  "max" means the longest side, for things like a rail or a pistol whose orientation isn't known yet.
```
Insert above `def main():`:
```python
def axis_index(axis, extent):
    """Index of the axis to scale by: "x", "y", "z", or "max" for the longest side."""
    if axis == "max":
        return extent.index(max(extent))
    return "xyz".index(axis)


```
Replace `    idx = "xyz".index(axis)` with `    idx = axis_index(axis, ext)`, and in the upload line replace `(ForgeGUI, metro spike)` with `(ForgeGUI, Porcelain Line)`.

Run: `python -I tools/assets/test_forge_import.py`
Expected: `Ran 2 tests ... OK`.

- [ ] **Step 3: Write the failing model-loader test, then the loader and the capture helper**

`tools/assets/test_make_load_payload.py`:
```python
"""Tests for make_load_payload.py.  usage: python -I tools/assets/test_make_load_payload.py"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_load_payload as mlp  # noqa: E402


class LoadPayloadTests(unittest.TestCase):
    def test_payload_targets_the_folder_and_guards_the_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "metro_bin.b64").write_text("QUJD\n", encoding="utf-8")
            text = mlp.build("ServerStorage.Assets.Models", ["metro_bin"], tmp)
        self.assertIn("assert(game.PlaceId == 129381669307387", text)
        self.assertIn('local node: Instance = game:GetService("ServerStorage")', text)
        self.assertIn('for _, n in {"Assets", "Models"} do', text)
        self.assertIn('load("metro_bin", "QUJD")', text)
        self.assertIn("DeserializeInstancesAsync", text)


if __name__ == "__main__":
    unittest.main()
```

Run: `python -I tools/assets/test_make_load_payload.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'make_load_payload'`.

`tools/assets/make_load_payload.py`:
```python
"""Write an execute_luau payload that loads slim model payloads (assets/rbxm/<name>.b64) into Studio.

usage: python -I tools/assets/make_load_payload.py <Service.Folder.Path> <name> [<name> ...]
Writes .push/load_<last folder>.luau and prints its path. Each model lands at <path>/<name>, replacing an older copy.
Uses SerializationService:DeserializeInstancesAsync because InsertService:LoadAsset refuses TJ's uploads in Edit.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACE_ID = 129381669307387


def build(target, names, rbxm_dir=None):
    rbxm_dir = rbxm_dir or ROOT / "assets" / "rbxm"
    service, *folders = target.split(".")
    lines = [
        f"-- generated by tools/assets/make_load_payload.py: {', '.join(names)} -> {target}",
        f'assert(game.PlaceId == {PLACE_ID}, "load refused: this is not the Metro Anomaly [HORRROR] place")',
        'local SS = game:GetService("SerializationService")',
        'local ES = game:GetService("EncodingService")',
        f"local node: Instance = game:GetService({json.dumps(service)})",
        "for _, n in {" + ", ".join(json.dumps(f) for f in folders) + "} do",
        "\tlocal c = node:FindFirstChild(n)",
        "\tif not c then",
        '\t\tc = Instance.new("Folder")',
        "\t\tc.Name = n",
        "\t\tc.Parent = node",
        "\tend",
        "\tnode = c :: Instance",
        "end",
        "local loaded = {}",
        "local function load(name: string, b64: string)",
        "\tlocal items = SS:DeserializeInstancesAsync(ES:Base64Decode(buffer.fromstring(b64)))",
        "\tlocal model = items[1]",
        '\tif #items ~= 1 or not model:IsA("Model") then',
        '\t\tmodel = Instance.new("Model")',
        "\t\tfor _, it in items do",
        "\t\t\tit.Parent = model",
        "\t\tend",
        "\tend",
        "\tmodel.Name = name",
        "\tlocal old = node:FindFirstChild(name)",
        "\tif old then",
        "\t\told:Destroy()",
        "\tend",
        "\tmodel.Parent = node",
        "\ttable.insert(loaded, name)",
        "end",
    ]
    for name in names:
        b64 = (Path(rbxm_dir) / f"{name}.b64").read_text(encoding="utf-8").strip()
        lines.append(f"load({json.dumps(name)}, {json.dumps(b64)})")
    lines.append('return "loaded " .. table.concat(loaded, ", ") .. " into " .. node:GetFullName()')
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) < 3:
        raise SystemExit("usage: make_load_payload.py <Service.Folder.Path> <name> [<name> ...]")
    target, names = sys.argv[1], sys.argv[2:]
    out = ROOT / ".push" / f"load_{target.split('.')[-1]}.luau"
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(target, names), encoding="utf-8", newline="\n")
    print(out.relative_to(ROOT).as_posix(), out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
```

`tools/assets/latest_capture.sh`:
```bash
#!/usr/bin/env bash
# Copy the newest Studio MCP screen capture to assets/work/shots/<name>.jpg. Claude Code saves every screen_capture
# image as ~/.claude/projects/<project>/<session>/tool-results/mcp-Roblox_Studio-blob-*.jpg.
# usage: bash tools/assets/latest_capture.sh <name>
set -eu
S="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$S/assets/work/shots"
src="$(ls -t "$HOME"/.claude/projects/*/*/tool-results/mcp-Roblox_Studio-blob-* 2>/dev/null | head -1 || true)"
if [ -z "$src" ]; then
	echo "no Studio capture found under ~/.claude/projects/*/*/tool-results" >&2
	exit 1
fi
cp "$src" "$S/assets/work/shots/$1.jpg"
echo "$S/assets/work/shots/$1.jpg <- $src"
```

Run: `python -I tools/assets/test_make_load_payload.py`
Expected: `Ran 1 test ... OK`.

- [ ] **Step 4: Generate the pole, the handrail and the pistol with ForgeGUI**

Three `mcp__cb546e94-0505-4d73-be5a-74db247c1789__generation_model_3d` calls, each with `quality: "high"`, `game_style: "realistic"`, `delivery: {"mode": "direct"}`:

| request_id | prompt |
|---|---|
| `pl-m1-metro-pole-1` | A single vertical stainless-steel grab pole from a modern metro train car, 2.4 m tall: a straight brushed-steel tube about 3.5 cm thick with a round flanged mounting plate at the bottom and another at the top. Lightly scuffed matte finish, realistic PBR materials, isolated object, no text, no logos. |
| `pl-m1-metro-handrail-1` | A modern metro train overhead handrail: one straight horizontal brushed stainless-steel tube about 3 m long and 3 cm thick, hanging 15 cm below two short vertical ceiling brackets with round mounting plates on top. Realistic PBR materials, isolated object, no text, no logos. |
| `pl-m1-pistol-1` | A compact modern semi-automatic handgun: matte black polymer frame, dark grey steel slide, plain and unbranded, no engravings, no text, no logos. Realistic PBR materials, isolated object, barrel straight along the object's long axis. |

Poll each job with `generation_status` until complete (about 2 minutes) and note each GLB file URL.

- [ ] **Step 5: Scale, prep and upload them**

```bash
python -I tools/assets/forge_import.py metro_pole "<pole GLB URL>" y 2.38 --tris 3000
python -I tools/assets/forge_import.py metro_handrail "<handrail GLB URL>" max 3.0 --tris 3000
python -I tools/assets/forge_import.py pistol "<pistol GLB URL>" max 0.19 --tris 8000
```
Expected: one JSON line each, e.g. `{"name": "metro_pole", "assetId": "rbxassetid://<id>", "size": [...], "tris": ...}`. 2.38 m is the 8.5-stud floor-to-ceiling height.

- [ ] **Step 6: Fetch and slim them into payloads**

```bash
bash tools/assets/fetch_slim_b64.sh metro_pole=<pole id> metro_handrail=<handrail id> pistol=<pistol id>
```
(ids are the numbers after `rbxassetid://`). Expected: `assets/rbxm/metro_pole.b64`, `metro_handrail.b64`, `pistol.b64` written, a few KB each.

- [ ] **Step 7: Record them in `assets/manifest.json`**

Add to `"models"` (values from the Step 5 JSON lines and Step 4 job ids):
```json
"metro_pole": {"assetId": <pole id>, "forgeJob": "<pole job id>", "sizeStuds": <size>, "tris": <tris>, "pivot": "bottom-centre"},
"metro_handrail": {"assetId": <handrail id>, "forgeJob": "<handrail job id>", "sizeStuds": <size>, "tris": <tris>},
"pistol": {"assetId": <pistol id>, "forgeJob": "<pistol job id>", "sizeStuds": <size>, "tris": <tris>, "note": "loaded into ReplicatedStorage.Assets for the client viewmodel"}
```
Run: `python -I -c "import json; json.load(open('assets/manifest.json')); print('manifest ok')"` → `manifest ok`.

- [ ] **Step 8: Write and run the world settings script**

`tools/studio/build_world.luau`:
```luau
-- tools/studio/build_world.luau: place-wide settings for M1. Paste as execute_luau code (Edit, Metro Anomaly id).
-- Prints the old Lighting values first so they can be put back. Never touches Lighting.Technology (script-locked).
assert(game.PlaceId == 129381669307387, "build_world refused: this is not the Metro Anomaly [HORRROR] place")
local Lighting = game:GetService("Lighting")
local StarterPlayer = game:GetService("StarterPlayer")
local old = string.format(
	"old: LightingStyle=%s Prioritize=%s ClockTime=%s Brightness=%s Ambient=%s OutdoorAmbient=%s Streaming=%s",
	tostring(Lighting.LightingStyle), tostring(Lighting.PrioritizeLightingQuality), tostring(Lighting.ClockTime),
	tostring(Lighting.Brightness), tostring(Lighting.Ambient), tostring(Lighting.OutdoorAmbient),
	tostring(workspace.StreamingEnabled)
)
Lighting.LightingStyle = Enum.LightingStyle.Realistic
Lighting.PrioritizeLightingQuality = true
Lighting.GlobalShadows = true
Lighting.ClockTime = 0
Lighting.Brightness = 0.5
Lighting.Ambient = Color3.fromRGB(8, 8, 10)
Lighting.OutdoorAmbient = Color3.fromRGB(12, 12, 14)
Lighting.EnvironmentDiffuseScale = 0.2
Lighting.EnvironmentSpecularScale = 0.6
Lighting.ExposureCompensation = 0
for _, fx in Lighting:GetChildren() do
	if fx:IsA("Atmosphere") then
		fx.Density = 0
		fx.Haze = 0
	elseif fx:IsA("DepthOfFieldEffect") or fx:IsA("SunRaysEffect") then
		fx.Enabled = false -- blur and sun rays hide tells at phone size
	elseif fx:IsA("BloomEffect") then
		fx.Intensity = 0.35
		fx.Size = 20
		fx.Threshold = 1.4
	end
end
workspace.StreamingEnabled = false -- one small car; every passenger must exist on the client
StarterPlayer.CameraMode = Enum.CameraMode.LockFirstPerson
StarterPlayer.CharacterWalkSpeed = 11
StarterPlayer.EnableMouseLockOption = false
return old .. "\nnew: Realistic + PrioritizeLightingQuality, night, streaming off, first person, walk 11"
```

Run it as a Studio tool script. Expected: an `old: ...` line (keep it in the task notes so the old lighting can be restored) and `new: Realistic + PrioritizeLightingQuality, night, streaming off, first person, walk 11`. If the `LightingStyle` or `PrioritizeLightingQuality` line errors, ask TJ to set both in the Lighting Properties window (Realistic, on), drop those two lines from the code you send, and run it again.

- [ ] **Step 9: Write and run the materials script**

`tools/studio/build_materials.luau`:
```luau
-- tools/studio/build_materials.luau: makes sure the three CC0 MaterialVariants from assets/manifest.json exist in
-- MaterialService. Keeps existing ones. Paste as execute_luau code (Edit, Metro Anomaly id).
assert(game.PlaceId == 129381669307387, "build_materials refused: this is not the Metro Anomaly [HORRROR] place")
local MaterialService = game:GetService("MaterialService")
local DEFS = {
	metro_floor_rubber = { base = Enum.Material.Rubber, studs = 8, ColorMap = "rbxassetid://137093502225010", NormalMap = "rbxassetid://101640432250451", RoughnessMap = "rbxassetid://90280304734792" },
	metro_wall_alu = { base = Enum.Material.Metal, studs = 6, ColorMap = "rbxassetid://79056813457913", NormalMap = "rbxassetid://100387348322450", RoughnessMap = "rbxassetid://98419200896981", MetalnessMap = "rbxassetid://105919950025760" },
	metro_panel_white = { base = Enum.Material.Plastic, studs = 8, ColorMap = "rbxassetid://77216437474523", NormalMap = "rbxassetid://125844425386051", RoughnessMap = "rbxassetid://99019603923651" },
}
local function setMap(mv: any, prop: string, id: string?)
	if not id then
		return
	end
	local ok = pcall(function()
		mv[prop .. "Content"] = Content.fromUri(id)
	end)
	if not ok then
		mv[prop] = id
	end
end
local out = {}
for name, d in DEFS do
	if MaterialService:FindFirstChild(name) then
		table.insert(out, name .. ": kept")
	else
		local mv = Instance.new("MaterialVariant")
		mv.Name = name
		mv.BaseMaterial = d.base
		mv.StudsPerTile = d.studs
		for _, prop in { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" } do
			setMap(mv, prop, (d :: any)[prop])
		end
		mv.Parent = MaterialService
		table.insert(out, name .. ": created")
	end
end
table.sort(out)
return table.concat(out, "\n")
```

Run it. Expected: `metro_floor_rubber: kept`, `metro_panel_white: kept`, `metro_wall_alu: kept` (or `created` for any that were missing).

- [ ] **Step 10: Load the models into Studio**

```bash
python -I tools/assets/make_load_payload.py ServerStorage.Assets.Models metro_seats metro_bin metro_extinguisher metro_backpack metro_pole metro_handrail
python -I tools/assets/make_load_payload.py ReplicatedStorage.Assets pistol
```
Paste `.push/load_Models.luau`, then `.push/load_Assets.luau`, into `execute_luau` (Edit, STUDIO_ID).
Expected: `loaded metro_seats, metro_bin, metro_extinguisher, metro_backpack, metro_pole, metro_handrail into ServerStorage.Assets.Models` and `loaded pistol into ReplicatedStorage.Assets`.

- [ ] **Step 11: Write the failing template spec**

`tests/studio/CarTemplate.spec.luau`:
```luau
-- ServerStorage.Assets.Car matches CarSpec and has every part the server code looks up by name.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

return function(T)
	local t = T.new("CarTemplate")
	local CarSpec = require(ReplicatedStorage.Shared.CarSpec)
	local car = ServerStorage.Assets:FindFirstChild("Car")
	t:ok(car and car:IsA("Model"), "ServerStorage.Assets.Car exists")
	for _, name in { "Shell", "Benches", "Fittings", "Props", "Lights", "SeatSlots", "Passengers", "Dressing", "Tunnel", "ExitDoor", "EntryDoor", "LEDDisplay", "EntryPoint", "Bounds" } do
		t:ok(car:FindFirstChild(name), "child " .. name)
	end
	t:eq(#car.SeatSlots:GetChildren(), #CarSpec.SEATS, "one slot per CarSpec seat")
	for _, s in CarSpec.SEATS do
		local slot = car.SeatSlots:FindFirstChild(s.id)
		t:ok(slot, "slot " .. s.id)
		t:near((slot.Position - Vector3.new(s.x, s.y, s.z)).Magnitude, 0, 1e-3, s.id .. " position")
		t:near(slot.CFrame.LookVector.Z, s.facing, 1e-3, s.id .. " faces the aisle")
		t:eq(slot.CanQuery, false, s.id .. " can't stop a bullet")
	end
	local prompt = car.ExitDoor:FindFirstChildOfClass("ProximityPrompt")
	t:ok(prompt, "exit door prompt")
	t:eq(prompt.Enabled, false, "exit door starts locked")
	t:eq(car.ExitDoor.CanCollide, true, "exit door blocks the way")
	t:ok(car.LEDDisplay:FindFirstChild("SurfaceGui") and car.LEDDisplay.SurfaceGui:FindFirstChild("Text"), "LED text label")
	t:eq(#car.Lights:GetChildren(), #CarSpec.LIGHTS.x * 2, "light strips")
	for _, strip in car.Lights:GetChildren() do
		t:ok(strip:FindFirstChildOfClass("SurfaceLight"), "strip has a SurfaceLight")
	end
	t:near((car:GetPivot().Position - Vector3.zero).Magnitude, 0, 1e-3, "pivot at the floor-top centre")
	for _, d in car.Benches:GetDescendants() do
		if d:IsA("MeshPart") then
			t:eq(d.CanQuery, false, "bench mesh is visual only")
		end
	end
	return t:done()
end
```

Push, run Studio specs. Expected: `CarTemplate.spec: FAIL CarTemplate: ServerStorage.Assets.Car exists`.

- [ ] **Step 12: Write and run the car build script**

`tools/studio/build_car.luau`:
```luau
-- tools/studio/build_car.luau: builds the car template ServerStorage.Assets.Car from ReplicatedStorage.Shared.CarSpec
-- and the ForgeGUI models in ServerStorage.Assets.Models. Paste as execute_luau code (Edit, Metro Anomaly id).
-- Safe to re-run: it replaces the old template and never touches Workspace._LookTest.
assert(game.PlaceId == 129381669307387, "build_car refused: this is not the Metro Anomaly [HORRROR] place")
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local MaterialService = game:GetService("MaterialService")
local CarSpec = require(RS.Shared.CarSpec:Clone())
local assets = SS:FindFirstChild("Assets")
local models = assets and assets:FindFirstChild("Models")
assert(models, "ServerStorage.Assets.Models is missing: run .push/load_Models.luau first")
for _, name in { "metro_seats", "metro_bin", "metro_extinguisher", "metro_pole", "metro_handrail" } do
	assert(models:FindFirstChild(name), "ServerStorage.Assets.Models." .. name .. " is missing")
end
for _, mv in { "metro_floor_rubber", "metro_wall_alu", "metro_panel_white" } do
	assert(MaterialService:FindFirstChild(mv), "MaterialVariant " .. mv .. " is missing: run build_materials.luau")
end
local IMAGES = { ad_stillwater = "rbxassetid://117593038576607", ad_harbour = "rbxassetid://139262630878205" }

local L, H, WALL = CarSpec.LENGTH, CarSpec.HEIGHT, CarSpec.WALL
local LOOKS = {
	floor = { material = Enum.Material.Rubber, variant = "metro_floor_rubber", color = Color3.fromRGB(110, 112, 116) },
	alu = { material = Enum.Material.Metal, variant = "metro_wall_alu", color = Color3.fromRGB(205, 207, 210) },
	panel = { material = Enum.Material.Plastic, variant = "metro_panel_white", color = Color3.fromRGB(236, 237, 239) },
	glass = { material = Enum.Material.Glass, color = Color3.fromRGB(16, 20, 24), transparency = 0.3, reflectance = 0.15, shadow = false },
	tunnel = { material = Enum.Material.Concrete, color = Color3.fromRGB(30, 30, 32) },
	led = { material = Enum.Material.SmoothPlastic, color = Color3.fromRGB(8, 8, 8) },
	strip = { material = Enum.Material.Neon, color = Color3.fromRGB(236, 241, 255), shadow = false },
	lamp = { material = Enum.Material.Neon, color = Color3.fromRGB(255, 170, 90), shadow = false },
	solid = { transparency = 1, shadow = false }, -- invisible collider: blocks players and shots
	marker = { transparency = 1, collide = false, query = false, shadow = false }, -- invisible anchor
}

local function part(parent: Instance, name: string, size: Vector3, cf: CFrame, look: string): Part
	local s = LOOKS[look]
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cf
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Material = s.material or Enum.Material.SmoothPlastic
	if s.variant then
		p.MaterialVariant = s.variant
	end
	p.Color = s.color or Color3.new(1, 1, 1)
	p.Transparency = s.transparency or 0
	p.Reflectance = s.reflectance or 0
	p.CastShadow = s.shadow ~= false
	p.CanCollide = s.collide ~= false
	p.CanQuery = s.query ~= false
	p.CanTouch = false
	p.Parent = parent
	return p
end

local function container(parent: Instance, name: string, class: string?): Instance
	local f = Instance.new(class or "Folder")
	f.Name = name
	f.Parent = parent
	return f
end

-- imported ForgeGUI meshes are visual only; invisible "solid" parts do collision and shot blocking
local function prep(model: Model)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
		end
	end
end

-- puts the bottom-centre (or top-centre) of the model's bounding box at cf
local function placeAt(model: Model, cf: CFrame, edge: number)
	local pivot = model:GetPivot()
	local boxCF, size = model:GetBoundingBox()
	local anchor = pivot:ToObjectSpace(boxCF * CFrame.new(0, edge * size.Y / 2, 0))
	model:PivotTo(cf * anchor:Inverse())
end

local function lengthAlongX(model: Model): CFrame
	local _, size = model:GetBoundingBox()
	return if size.Z > size.X then CFrame.Angles(0, math.pi / 2, 0) else CFrame.identity
end

local function setTexture(decal: Decal, id: string)
	local ok = pcall(function()
		(decal :: any).TextureContent = Content.fromUri(id)
	end)
	if not ok then
		decal.Texture = id
	end
end

local car = Instance.new("Model")
car.Name = "Car"
local shell = container(car, "Shell", "Model")
local benches = container(car, "Benches", "Model")
local fittings = container(car, "Fittings", "Model")
local props = container(car, "Props", "Model")
local lights = container(car, "Lights")
local slots = container(car, "SeatSlots")
container(car, "Passengers")
container(car, "Dressing")
local tunnel = container(car, "Tunnel", "Model")

-- floor, ceiling
local floor = part(shell, "Floor", Vector3.new(L + 0.4, 0.4, CarSpec.WIDTH + 0.4), CFrame.new(0, -0.2, 0), "floor")
part(shell, "Ceiling", Vector3.new(L + 0.4, 0.4, CarSpec.WIDTH + 0.4), CFrame.new(0, H + 0.2, 0), "panel")

-- side walls
local W = CarSpec.WINDOW
local wallZ = CarSpec.INNER_HALF_WIDTH + WALL / 2
for _, sign in { -1, 1 } do
	local z = sign * wallZ
	for _, seg in CarSpec.WALL_SEGMENTS do
		local len = seg.x1 - seg.x0
		local cx = (seg.x0 + seg.x1) / 2
		if seg.kind == "pier" then
			part(shell, "Pier", Vector3.new(len, H, WALL), CFrame.new(cx, H / 2, z), "panel")
		elseif seg.kind == "window" then
			part(shell, "WallLow", Vector3.new(len, W.bottom, WALL), CFrame.new(cx, W.bottom / 2, z), "alu")
			part(shell, "WallHigh", Vector3.new(len, H - W.top, WALL), CFrame.new(cx, (W.top + H) / 2, z), "panel")
			local panes = math.ceil(len / W.maxPane)
			local paneLen = (len - W.mullion * (panes - 1)) / panes
			local midY, glassH = (W.bottom + W.top) / 2, W.top - W.bottom
			for i = 1, panes do
				local x0 = seg.x0 + (i - 1) * (paneLen + W.mullion)
				part(shell, "Glass", Vector3.new(paneLen, glassH, 0.15), CFrame.new(x0 + paneLen / 2, midY, z), "glass")
				if i < panes then
					part(shell, "Mullion", Vector3.new(W.mullion, glassH, WALL), CFrame.new(x0 + paneLen + W.mullion / 2, midY, z), "alu")
				end
			end
		elseif seg.kind == "door" then
			local dh = CarSpec.SIDE_DOOR_HEIGHT
			part(shell, "SideDoorHead", Vector3.new(len, H - dh, WALL), CFrame.new(cx, (dh + H) / 2, z), "panel")
			for leaf = 0, 1 do
				local lx = seg.x0 + len / 4 + leaf * len / 2
				local lw = len / 2 - 0.06
				part(shell, "SideDoor", Vector3.new(lw, 3.6, WALL), CFrame.new(lx, 1.8, z), "alu")
				part(shell, "SideDoor", Vector3.new(lw, dh - 6.2, WALL), CFrame.new(lx, (6.2 + dh) / 2, z), "alu")
				part(shell, "SideDoorGlass", Vector3.new(lw, 2.6, 0.15), CFrame.new(lx, 4.9, z), "glass")
			end
		end
	end
end

-- end walls with the entry door (-X) and the exit door (+X)
local dw, dh = CarSpec.END_DOOR.width, CarSpec.END_DOOR.height
local sideW = (CarSpec.WIDTH - dw) / 2
for _, sign in { -1, 1 } do
	local x = sign * L / 2
	part(shell, "EndWall", Vector3.new(WALL, H, sideW), CFrame.new(x, H / 2, -(dw + sideW) / 2), "panel")
	part(shell, "EndWall", Vector3.new(WALL, H, sideW), CFrame.new(x, H / 2, (dw + sideW) / 2), "panel")
	part(shell, "EndWallHead", Vector3.new(WALL, H - dh, dw), CFrame.new(x, (dh + H) / 2, 0), "panel")
	part(car, if sign > 0 then "ExitDoor" else "EntryDoor", Vector3.new(0.3, dh, dw), CFrame.new(x, dh / 2, 0), "alu")
end
local prompt = Instance.new("ProximityPrompt")
prompt.ActionText = "Open"
prompt.ObjectText = "Next car"
prompt.HoldDuration = 0
prompt.MaxActivationDistance = 8
prompt.RequiresLineOfSight = false
prompt.Enabled = false -- unlocked only after a correct shot
prompt.Parent = car.ExitDoor

-- ceiling light strips
for _, lx in CarSpec.LIGHTS.x do
	for _, lz in { -CarSpec.LIGHTS.z, CarSpec.LIGHTS.z } do
		local strip = part(lights, "Strip", Vector3.new(CarSpec.LIGHTS.length, 0.12, 0.5), CFrame.new(lx, H - 0.06, lz), "strip")
		local light = Instance.new("SurfaceLight")
		light.Face = Enum.NormalId.Bottom
		light.Angle = 120
		light.Range = 14
		light.Brightness = 2.2
		light.Color = Color3.fromRGB(240, 244, 255)
		light.Shadows = true
		light.Parent = strip
	end
end

-- seat rows (front faces -Z in the model): left benches turn to face +Z
local bench = models.metro_seats
for i, bx in CarSpec.BENCH_CENTERS_X do
	for _, side in { "L", "R" } do
		local sign = if side == "L" then -1 else 1
		local zc = sign * (CarSpec.INNER_HALF_WIDTH - CarSpec.BENCH.depth / 2)
		local m = bench:Clone()
		m.Name = "Bench_" .. side .. i
		prep(m)
		placeAt(m, CFrame.new(bx, 0, zc) * (if side == "L" then CFrame.Angles(0, math.pi, 0) else CFrame.identity), -1)
		m.Parent = benches
		part(benches, "BenchCollider", Vector3.new(CarSpec.BENCH.width, CarSpec.SEAT_CUSHION_HEIGHT, CarSpec.BENCH.depth),
			CFrame.new(bx, CarSpec.SEAT_CUSHION_HEIGHT / 2, zc), "solid")
	end
end

-- seat slots: hip point of a seated commuter, looking at the aisle
for _, s in CarSpec.SEATS do
	local pos = Vector3.new(s.x, s.y, s.z)
	local slot = part(slots, s.id, Vector3.new(0.2, 0.2, 0.2), CFrame.lookAt(pos, pos + Vector3.new(0, 0, s.facing)), "marker")
	slot:SetAttribute("Side", s.side)
	slot:SetAttribute("Index", s.index)
	slot:SetAttribute("Bay", s.bay)
end

-- poles and overhead handrails
for _, p in CarSpec.POLES do
	local m = models.metro_pole:Clone()
	prep(m)
	placeAt(m, CFrame.new(p.x, 0, p.z), -1)
	m.Parent = fittings
	local c = part(fittings, "PoleCollider", Vector3.new(H, 0.3, 0.3), CFrame.new(p.x, H / 2, p.z) * CFrame.Angles(0, 0, math.pi / 2), "solid")
	c.Shape = Enum.PartType.Cylinder
end
for _, r in CarSpec.HANDRAILS do
	local m = models.metro_handrail:Clone()
	prep(m)
	placeAt(m, CFrame.new(r.x, H, r.z) * lengthAlongX(m), 1)
	m.Parent = fittings
end

-- props and ad posters
for _, p in CarSpec.PROPS do
	local m = models[p.model]:Clone()
	prep(m)
	placeAt(m, CFrame.new(p.x, 0, p.z), -1)
	m.Parent = props
end
for _, p in CarSpec.POSTERS do
	local sign = if p.side == "L" then -1 else 1
	local panel = part(props, "Poster", Vector3.new(CarSpec.POSTER_SIZE.x, CarSpec.POSTER_SIZE.y, 0.05),
		CFrame.new(p.x, CarSpec.POSTER_Y, sign * (CarSpec.INNER_HALF_WIDTH - 0.03)), "panel")
	local decal = Instance.new("Decal")
	decal.Face = if sign < 0 then Enum.NormalId.Back else Enum.NormalId.Front -- the face toward the aisle
	setTexture(decal, IMAGES[p.image])
	decal.Parent = panel
end

-- LED route display above the exit door, facing the car (-X)
local led = part(car, "LEDDisplay", Vector3.new(0.2, CarSpec.LED.height, CarSpec.LED.width), CFrame.new(CarSpec.LED.x, CarSpec.LED.y, 0), "led")
local gui = Instance.new("SurfaceGui")
gui.Face = Enum.NormalId.Left
gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
gui.PixelsPerStud = 60
gui.LightInfluence = 0
gui.Brightness = 2
gui.Parent = led
local label = Instance.new("TextLabel")
label.Name = "Text"
label.Size = UDim2.fromScale(1, 1)
label.BackgroundColor3 = Color3.new(0, 0, 0)
label.TextColor3 = Color3.fromRGB(255, 150, 20)
label.TextScaled = true
label.FontFace = Font.fromEnum(Enum.Font.Arcade)
label.Text = "PORCELAIN LINE"
label.Parent = gui

-- entry point, interior bounds
local e = CarSpec.ENTRY
part(car, "EntryPoint", Vector3.new(1, 1, 1), CFrame.lookAt(Vector3.new(e.x, e.y, e.z), Vector3.new(e.x + 1, e.y, e.z)), "marker")
part(car, "Bounds", Vector3.new(L, H, CarSpec.INNER_HALF_WIDTH * 2), CFrame.new(0, H / 2, 0), "marker")

-- dark tunnel around the car with two dim lamps per wall
local TN = CarSpec.TUNNEL
local tl, th = TN.halfLength * 2, TN.top - TN.floor
part(tunnel, "TunnelFloor", Vector3.new(tl, 1, TN.halfWidth * 2), CFrame.new(0, TN.floor - 0.5, 0), "tunnel")
part(tunnel, "TunnelRoof", Vector3.new(tl, 1, TN.halfWidth * 2), CFrame.new(0, TN.top + 0.5, 0), "tunnel")
for _, sign in { -1, 1 } do
	part(tunnel, "TunnelWall", Vector3.new(tl, th, 1), CFrame.new(0, (TN.floor + TN.top) / 2, sign * (TN.halfWidth + 0.5)), "tunnel")
	part(tunnel, "TunnelEnd", Vector3.new(1, th, TN.halfWidth * 2 + 2), CFrame.new(sign * (TN.halfLength + 0.5), (TN.floor + TN.top) / 2, 0), "tunnel")
	for _, lx in { -15, 15 } do
		local lamp = part(tunnel, "TunnelLamp", Vector3.new(0.6, 0.3, 0.2), CFrame.new(lx, 7, sign * (TN.halfWidth - 0.1)), "lamp")
		local pl = Instance.new("PointLight")
		pl.Brightness = 0.6
		pl.Range = 10
		pl.Color = Color3.fromRGB(255, 170, 90)
		pl.Parent = lamp
	end
end

car.PrimaryPart = floor
car.WorldPivot = CFrame.new(0, 0, 0) -- floor-top centre
local old = assets:FindFirstChild("Car")
if old then
	old:Destroy()
end
car.Parent = assets

local parts = 0
for _, d in car:GetDescendants() do
	if d:IsA("BasePart") then
		parts += 1
	end
end
return string.format("built ServerStorage.Assets.Car: %d parts, %d seat slots, %d lights", parts, #slots:GetChildren(), #lights:GetChildren())
```

Run it as a Studio tool script. Expected: `built ServerStorage.Assets.Car: <about 200> parts, 24 seat slots, 8 lights`.

- [ ] **Step 13: Run the Studio specs to verify they pass**

Expected: `CarTemplate.spec: ok (<n> checks)` and `ALL STUDIO SPECS PASS`.

- [ ] **Step 14: Look at the car**

Edit `execute_luau`:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local old = workspace:FindFirstChild("_CarPreview")
if old then
	old:Destroy()
end
local car = game:GetService("ServerStorage").Assets.Car:Clone()
car.Name = "_CarPreview"
car:PivotTo(CFrame.new(0, 60, -300))
car.Parent = workspace
workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(-27, 65.4, -300), Vector3.new(10, 62, -300))
return "preview placed; camera at the entry"
```
`screen_capture` (capture_id `car-entry`), then `bash tools/assets/latest_capture.sh car-entry`. Then park the camera on a bench:
```luau
workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(-20, 64, -298), Vector3.new(-20, 61.5, -303.7))
return "camera on bench L"
```
`screen_capture` (`car-bench`), `bash tools/assets/latest_capture.sh car-bench`. Read both images and check: benches stand against both side walls facing the aisle; strip lights lit; windows dark; LED reads PORCELAIN LINE; posters show; poles and overhead rails sit on floor and ceiling; nothing floats or clips.
**Count the seats on one bench.** If a bench shows 2 seats instead of 3, set `CarSpec.SEATS_PER_BENCH = 2` and `CarSpec.SEAT_PITCH = 2.6` in `src/shared/CarSpec.luau`, run `bash tools/test.sh`, push, run `build_car.luau` again (it now reports 16 seat slots) and the Studio specs. If a bench faces the wall, swap the two rotations in the bench loop of `build_car.luau` (`if side == "L"` → `if side == "R"`) and rebuild.
Remove the preview: Edit `execute_luau` `workspace._CarPreview:Destroy() return "removed"`.

- [ ] **Step 15: Commit**

```bash
git add tools/assets tools/studio tests/studio/CarTemplate.spec.luau assets/manifest.json assets/rbxm src/shared/CarSpec.luau
git commit -m "feat: asset loader, world settings and the scripted metro car template" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 6: Three rigged commuters

**Files:**
- Create: `tools/studio/normalize_commuter.luau`, `tests/studio/Commuters.spec.luau`
- Create: `assets/rbxm/commuter_b.b64`, `assets/rbxm/commuter_c.b64`
- Modify: `assets/manifest.json`

**Interfaces:**
- Consumes: `Workspace._LookTest.Commuter_Rigged` (exists; clone only), the pipeline from Task 5.
- Produces: `ServerStorage.Assets.Commuters.Commuter_A`, `Commuter_B`, `Commuter_C`. Each: `PrimaryPart` = `HumanoidRootPart` (the only anchored part); every BasePart `CanQuery = false`, `CanCollide = false`; AnimationConstraints `IsKinematic = true` (or Motor6D after the Task 7 fallback); BallSocketConstraints disabled; Humanoid name/health hidden, `EvaluateStateMachine = false`; attributes `Variant` ("A"/"B"/"C"), `HipOffset` (Vector3, hip-joint midpoint in root space at bind), `RestHrpHeight` (number, root height above the feet when standing), `SeatForward` (number, studs). Joint names: `Root, Waist, Neck, Left/RightShoulder, Left/RightElbow, Left/RightWrist, Left/RightHip, Left/RightKnee, Left/RightAnkle`.

- [ ] **Step 1: Write the failing Commuters spec**

`tests/studio/Commuters.spec.luau`:
```luau
-- The three commuter templates are rigged, anchored at the root only, invisible to bullets and fully textured.
local ServerStorage = game:GetService("ServerStorage")
local REQUIRED = { "Root", "Waist", "Neck", "LeftShoulder", "LeftElbow", "LeftWrist", "RightShoulder", "RightElbow", "RightWrist", "LeftHip", "LeftKnee", "LeftAnkle", "RightHip", "RightKnee", "RightAnkle" }

local function colorMapOf(sa: SurfaceAppearance): string
	local ok, uri = pcall(function()
		return (sa :: any).ColorMapContent.Uri
	end)
	if ok and type(uri) == "string" and uri ~= "" then
		return uri
	end
	return sa.ColorMap
end

return function(T)
	local t = T.new("Commuters")
	local folder = ServerStorage.Assets:FindFirstChild("Commuters")
	t:ok(folder, "ServerStorage.Assets.Commuters exists")
	for _, v in { "A", "B", "C" } do
		local rig = folder:FindFirstChild("Commuter_" .. v)
		t:ok(rig and rig:IsA("Model"), "Commuter_" .. v)
		local hrp = rig:FindFirstChild("HumanoidRootPart")
		t:ok(hrp and rig.PrimaryPart == hrp, v .. ": PrimaryPart is the HumanoidRootPart")
		t:eq(rig:GetAttribute("Variant"), v, v .. ": Variant attribute")
		t:eq(typeof(rig:GetAttribute("HipOffset")), "Vector3", v .. ": HipOffset")
		local h = rig:GetAttribute("RestHrpHeight")
		t:ok(type(h) == "number" and h > 2 and h < 4.5, v .. ": RestHrpHeight " .. tostring(h))
		t:eq(type(rig:GetAttribute("SeatForward")), "number", v .. ": SeatForward")
		local names = {}
		for _, d in rig:GetDescendants() do
			if d:IsA("AnimationConstraint") or d:IsA("Motor6D") then
				names[d.Name] = true
			elseif d:IsA("BasePart") then
				t:eq(d.Anchored, d == hrp, v .. ": only the root is anchored (" .. d.Name .. ")")
				t:eq(d.CanQuery, false, v .. ": mesh can't take a bullet (" .. d.Name .. ")")
			elseif d:IsA("SurfaceAppearance") then
				t:ok(colorMapOf(d) ~= "", v .. ": colour map restored on " .. d.Parent.Name)
			elseif d:IsA("BallSocketConstraint") then
				t:eq(d.Enabled, false, v .. ": ball socket limits off")
			end
		end
		for _, n in REQUIRED do
			t:ok(names[n], v .. ": joint " .. n)
		end
	end
	return t:done()
end
```

Push, run Studio specs. Expected: `Commuters.spec: FAIL Commuters: ServerStorage.Assets.Commuters exists`.

- [ ] **Step 2: Write the normalizer and make Commuter_A from the look-test rig**

`tools/studio/normalize_commuter.luau`:
```luau
-- tools/studio/normalize_commuter.luau: turns a rigged commuter into a template in ServerStorage.Assets.Commuters.
-- Paste as execute_luau code (Edit, Metro Anomaly id) after editing the ARGS line:
--   source      path of the rigged Model (Auto Setup output, or the _LookTest rig for A)
--   variant     "A" | "B" | "C" (template becomes Commuter_<variant>)
--   colorMap    rbxassetid of the source colour map to restore (Auto Setup empties it), or nil to keep
--   seatForward studs to sit forward of the seat slot (a backpack needs room against the backrest)
--   keepSource  true clones (never move anything out of Workspace._LookTest), false moves
local ARGS = { source = "Workspace._LookTest.Commuter_Rigged", variant = "A", colorMap = nil :: string?, seatForward = 0, keepSource = true }
assert(game.PlaceId == 129381669307387, "normalize refused: this is not the Metro Anomaly [HORRROR] place")
local SS = game:GetService("ServerStorage")
local REQUIRED = { "Root", "Waist", "Neck", "LeftShoulder", "LeftElbow", "LeftWrist", "RightShoulder", "RightElbow", "RightWrist", "LeftHip", "LeftKnee", "LeftAnkle", "RightHip", "RightKnee", "RightAnkle" }

local function find(path: string): Instance?
	local node: Instance? = game
	for seg in string.gmatch(path, "[^%.]+") do
		node = node and node:FindFirstChild(seg)
	end
	return node
end

local function pivotWorld(j: Instance): Vector3?
	if j:IsA("AnimationConstraint") and j.Attachment0 then
		return j.Attachment0.WorldPosition
	elseif j:IsA("Motor6D") and j.Part0 then
		return (j.Part0.CFrame * j.C0).Position
	end
	return nil
end

local function colorMapOf(sa: SurfaceAppearance): string
	local ok, uri = pcall(function()
		return (sa :: any).ColorMapContent.Uri
	end)
	if ok and type(uri) == "string" and uri ~= "" then
		return uri
	end
	return sa.ColorMap
end

local src = find(ARGS.source)
assert(src and src:IsA("Model"), ARGS.source .. " is not a Model")
local rig = if ARGS.keepSource then src:Clone() else src
rig.Name = "Commuter_" .. ARGS.variant
local hrp = rig:FindFirstChild("HumanoidRootPart")
assert(hrp and hrp:IsA("BasePart"), "no HumanoidRootPart: is this the Auto Setup output?")
rig.PrimaryPart = hrp

local joints = {}
for _, d in rig:GetDescendants() do
	if d:IsA("BasePart") then
		d.Anchored = d == hrp
		d.CanCollide = false
		d.CanQuery = false -- bullets hit the server's hitboxes, never the mesh
		d.CanTouch = false
	elseif d:IsA("AnimationConstraint") then
		d.IsKinematic = true
		joints[d.Name] = d
	elseif d:IsA("Motor6D") then
		joints[d.Name] = d
	elseif d:IsA("BallSocketConstraint") then
		d.Enabled = false -- cone limits would fight the 180-degree head turn; the root is anchored anyway
	elseif d:IsA("Humanoid") then
		d.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		d.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		d.EvaluateStateMachine = false
	elseif d:IsA("SurfaceAppearance") and ARGS.colorMap then
		local id = ARGS.colorMap :: string
		local ok = pcall(function()
			(d :: any).ColorMapContent = Content.fromUri(id)
		end)
		if not ok then
			d.ColorMap = id
		end
	end
end

local missing = {}
for _, name in REQUIRED do
	if not joints[name] then
		table.insert(missing, name)
	end
end
local lh, rh = joints.LeftHip and pivotWorld(joints.LeftHip), joints.RightHip and pivotWorld(joints.RightHip)
assert(lh and rh, "hip joints not found: " .. table.concat(missing, ", "))
rig:SetAttribute("HipOffset", hrp.CFrame:PointToObjectSpace((lh + rh) / 2))
local boxCF, size = rig:GetBoundingBox()
rig:SetAttribute("RestHrpHeight", hrp.Position.Y - (boxCF.Position.Y - size.Y / 2))
rig:SetAttribute("Variant", ARGS.variant)
rig:SetAttribute("SeatForward", ARGS.seatForward)
rig.ModelStreamingMode = Enum.ModelStreamingMode.Atomic

local assets = SS:FindFirstChild("Assets") or Instance.new("Folder")
assets.Name = "Assets"
assets.Parent = SS
local folder = assets:FindFirstChild("Commuters") or Instance.new("Folder")
folder.Name = "Commuters"
folder.Parent = assets
local old = folder:FindFirstChild(rig.Name)
if old and old ~= rig then
	old:Destroy()
end
rig.Parent = folder

local empty, sas = 0, 0
for _, d in rig:GetDescendants() do
	if d:IsA("SurfaceAppearance") then
		sas += 1
		if colorMapOf(d) == "" then
			empty += 1
		end
	end
end
return string.format("%s: %d joints, missing [%s], HipOffset %s, RestHrpHeight %.2f, %d SurfaceAppearances (%d with no colour map)",
	rig:GetFullName(), #REQUIRED - #missing, table.concat(missing, ", "), tostring(rig:GetAttribute("HipOffset")),
	rig:GetAttribute("RestHrpHeight"), sas, empty)
```

Run it as a Studio tool script with the ARGS line as written (variant A, clones `_LookTest.Commuter_Rigged`).
Expected: `ServerStorage.Assets.Commuters.Commuter_A: 15 joints, missing [], HipOffset <x, y, z>, RestHrpHeight <about 3>, <n> SurfaceAppearances (0 with no colour map)`.

- [ ] **Step 3: Generate commuters B and C with ForgeGUI**

Two `generation_model_3d` calls with `pose_mode: "a-pose"`, `quality: "high"`, `game_style: "realistic"`, `delivery: {"mode": "direct"}`:

| request_id | prompt |
|---|---|
| `pl-m1-commuter-b-1` | Full-body realistic adult woman commuter of normal adult height, standing in a relaxed A-pose with straight arms angled down and away from the body. Her head is a smooth, glossy white porcelain mannequin head with no face at all: no eyes, no nose, no mouth, no ears, no hair. She wears a tailored charcoal-grey skirt suit with a white blouse, dark tights and low black heels, small white wireless earbuds in both ears, and holds a slim tan leather tote bag in her left hand. Modern late-night city commuter, photorealistic fabric and leather, clean topology, whole body visible, neutral lighting, no text or logos. |
| `pl-m1-commuter-c-1` | Full-body realistic adult man commuter of normal adult height, standing in a relaxed A-pose with straight arms angled down and away from the body. His head is a smooth, glossy white porcelain mannequin head with no face at all: no eyes, no nose, no mouth, no ears, no hair. He wears an open beige knee-length trench coat over a grey crew-neck jumper, dark blue jeans and brown leather shoes, with a black backpack on both shoulders. Modern late-night city commuter, photorealistic fabric and leather, clean topology, whole body visible, neutral lighting, no text or logos. |

(The tote is held in the hand so it rests on the lap when seated; C's backpack is why C sits 0.6 studs forward.) Poll both jobs until complete; note the GLB URLs. Look at the ForgeGUI preview images: if a head has facial features, hair, a red tie or a black suit, generate again with the next request_id (`-2`) and the same prompt.

- [ ] **Step 4: Scale, prep, upload, fetch and slim**

```bash
python -I tools/assets/forge_import.py commuter_b "<B GLB URL>" y 1.68 --tris 18000
python -I tools/assets/forge_import.py commuter_c "<C GLB URL>" y 1.80 --tris 18000
bash tools/assets/fetch_slim_b64.sh commuter_b=<B id> commuter_c=<C id>
```
Expected: two JSON lines with asset ids and about 15k tris; `assets/rbxm/commuter_b.b64` and `commuter_c.b64`.

- [ ] **Step 5: Load the static models and read their colour maps**

```bash
python -I tools/assets/make_load_payload.py Workspace._RigWork commuter_b commuter_c
```
Paste `.push/load__RigWork.luau` (Edit). Expected: `loaded commuter_b, commuter_c into Workspace._RigWork`. Then Edit `execute_luau`:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local work = workspace._RigWork
local out = {}
for i, pair in { { "commuter_b", "Commuter_B" }, { "commuter_c", "Commuter_C" } } do
	local m = work:FindFirstChild(pair[1])
	m.Name = pair[2]
	local boxCF, size = m:GetBoundingBox()
	m:PivotTo(m:GetPivot() + (Vector3.new(140 + i * 8, size.Y / 2, 140) - boxCF.Position))
	local sa = m:FindFirstChildWhichIsA("SurfaceAppearance", true)
	local ok, uri = pcall(function()
		return (sa :: any).ColorMapContent.Uri
	end)
	table.insert(out, pair[2] .. " colorMap " .. tostring(if ok and uri and uri ~= "" then uri else sa and sa.ColorMap))
end
return table.concat(out, "\n")
```
Expected: `Commuter_B colorMap rbxassetid://<id>` and `Commuter_C colorMap rbxassetid://<id>`. Keep both ids.

- [ ] **Step 6: Rig both with Avatar Auto Setup**

Call `mcp__Roblox_Studio__auto_setup_avatar` with `instance_path: "Workspace._RigWork.Commuter_B"`, `setup_type: "Development"`, `r15_plus: true`, `studio_id: STUDIO_ID`. The call times out; that is expected (the job keeps running in Studio). Do the same for `Workspace._RigWork.Commuter_C`. Wait about 5 minutes, then poll with Edit `execute_luau` every minute:
```luau
local found = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("Model") and (d.Name == "Commuter_B_autosetup" or d.Name == "Commuter_C_autosetup") then
		table.insert(found, d:GetFullName())
	end
end
return if #found > 0 then table.concat(found, "\n") else "not yet"
```
Expected after a few polls: both full paths. If one is still missing after 15 minutes, call `get_console_output` and run its `auto_setup_avatar` once more.

- [ ] **Step 7: Normalize B and C**

Run `tools/studio/normalize_commuter.luau` with its ARGS line replaced by (paths from Step 6, colour maps from Step 5):
```luau
local ARGS = { source = "<full path of Commuter_B_autosetup>", variant = "B", colorMap = "<B colour map>" :: string?, seatForward = 0, keepSource = false }
```
then again with:
```luau
local ARGS = { source = "<full path of Commuter_C_autosetup>", variant = "C", colorMap = "<C colour map>" :: string?, seatForward = 0.6, keepSource = false }
```
Expected for each: `... missing [], ... (0 with no colour map)`. Then clean up with Edit `execute_luau`: `workspace._RigWork:Destroy() return "removed"`.

- [ ] **Step 8: Run the Studio specs to verify they pass**

Expected: `Commuters.spec: ok (<n> checks)` and `ALL STUDIO SPECS PASS`.

- [ ] **Step 9: Look at the three side by side**

Edit `execute_luau`:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local old = workspace:FindFirstChild("_Lineup")
if old then
	old:Destroy()
end
local f = Instance.new("Folder")
f.Name = "_Lineup"
for i, v in { "A", "B", "C" } do
	local m = game:GetService("ServerStorage").Assets.Commuters["Commuter_" .. v]:Clone()
	m:PivotTo(CFrame.new(150 + i * 4, m:GetAttribute("RestHrpHeight"), 120))
	m.Parent = f
end
local lamp = Instance.new("Part")
lamp.Anchored = true
lamp.Transparency = 1
lamp.CanCollide = false
lamp.Position = Vector3.new(158, 8, 112)
local light = Instance.new("PointLight")
light.Brightness = 3
light.Range = 24
light.Parent = lamp
lamp.Parent = f
f.Parent = workspace
workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(158, 4, 108), Vector3.new(158, 3, 120))
return "lineup placed"
```
`screen_capture` (`lineup`), `bash tools/assets/latest_capture.sh lineup`, Read it. Check: three faceless glossy white heads; A navy suit with lanyard and messenger bag, B charcoal skirt suit with earbuds and tote, C beige trench, grey jumper, backpack; full colour (not grey); normal heights; nothing that reads as a black suit with a red tie. Then `workspace._Lineup:Destroy() return "removed"`.

- [ ] **Step 10: Record, save and commit**

Add to `"models"` in `assets/manifest.json`:
```json
"commuter_b": {"assetId": <B id>, "forgeJob": "<B job id>", "tris": <tris>, "colorMap": "<B colour map>", "note": "rigged copy only in the place: ServerStorage.Assets.Commuters.Commuter_B"},
"commuter_c": {"assetId": <C id>, "forgeJob": "<C job id>", "tris": <tris>, "colorMap": "<C colour map>", "note": "rigged copy only in the place: ServerStorage.Assets.Commuters.Commuter_C (SeatForward 0.6 for the backpack)"}
```
The rigs exist only in the place, so save it: `mcp__Roblox_Studio__save_place` with `studio_id: STUDIO_ID` (expect `Saved`).

```bash
git add tools/studio/normalize_commuter.luau tests/studio/Commuters.spec.luau assets/rbxm/commuter_b.b64 assets/rbxm/commuter_c.b64 assets/manifest.json
git commit -m "feat: three rigged porcelain commuter templates (A from the look test, B and C new)" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 7: Pose and PassengerVisuals

**Files:**
- Create: `src/shared/Pose.luau`, `tests/studio/Pose.spec.luau`
- Create: `src/client/PassengerVisuals.luau`, `src/client/Main.client.luau`
- Create: `tools/studio/convert_joints.luau` (fallback, committed either way)

**Interfaces:**
- Consumes: the commuter templates and their attributes (Task 6); `AnomalyRegistry` (Task 3); `Config`.
- Produces:
  - `Pose.new(rig: Model) -> Pose` (errors without a `HumanoidRootPart`); `Pose.rotationBetween(a: Vector3, b: Vector3) -> CFrame`; `Pose.transformFor(bind0: CFrame, rot: CFrame, offset: Vector3?) -> CFrame`; methods `has(name)`, `bindDir(name) -> Vector3?`, `pivotWorld(name) -> Vector3?`, `rootCFrame() -> CFrame`, `setBase(name, rot, offset?)`, `setOverride(name, rot, offset?)`, `clearOverride(name)`, `clearOverrides()`, `transformOf(name) -> CFrame`, `apply()`, `applyBase("Seated" | "Standing")`. Rotations are in root space as if the parent joint were at bind; `pose.rotationBetween` is reachable from an instance.
  - Commuter attributes the client reacts to: `Pose` ("Seated"/"Standing"), `Anomaly` (anomaly id or ""), `Reveal` (boolean).
  - Client ctx given to an anomaly's `client(ctx)`: `{rig: Model, pose: Pose, config: Config, cameraPosition: () -> Vector3, onFrame: (fn: (dt: number) -> ()) -> (() -> ())}`; the anomaly returns an optional cleanup function.
  - `PassengerVisuals.start()` watches `workspace.Run.Car.Passengers` and writes every joint each `RunService.PreSimulation`.

- [ ] **Step 1: Prove in Play that `AnimationConstraint.Transform` poses the rig (do this first)**

Edit `execute_luau`:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local old = workspace:FindFirstChild("_PoseProbe")
if old then
	old:Destroy()
end
local rig = game:GetService("ServerStorage").Assets.Commuters.Commuter_A:Clone()
rig.Name = "_PoseProbe"
rig:PivotTo(CFrame.new(40, rig:GetAttribute("RestHrpHeight"), 40))
rig.Parent = workspace
return "probe at " .. tostring(rig:GetPivot().Position)
```
`start_stop_play` (`is_start: true`). Client `execute_luau`:
```luau
local RunService = game:GetService("RunService")
local rig = workspace:WaitForChild("_PoseProbe", 5)
assert(rig, "_PoseProbe missing")
local neck
for _, d in rig:GetDescendants() do
	if (d:IsA("AnimationConstraint") or d:IsA("Motor6D")) and d.Name == "Neck" then
		neck = d
	end
end
assert(neck, "no Neck joint")
local head = rig:FindFirstChild("Head")
local before = head.CFrame
local conn = RunService.PreSimulation:Connect(function()
	neck.Transform = CFrame.Angles(0, math.pi, 0)
end)
task.wait(1)
local after = head.CFrame
conn:Disconnect()
local _, angle = before:ToObjectSpace(after):ToAxisAngle()
local sockets = 0
for _, d in rig:GetDescendants() do
	if d:IsA("BallSocketConstraint") and d.Enabled then
		sockets += 1
	end
end
return string.format("%s Neck: head turned %.0f degrees (PASS if > 150); IsKinematic=%s; enabled ball sockets=%d",
	neck.ClassName, math.deg(angle), if neck:IsA("AnimationConstraint") then tostring(neck.IsKinematic) else "n/a", sockets)
```
Expected (PASS): `AnimationConstraint Neck: head turned 180 degrees (PASS if > 150); IsKinematic=true; enabled ball sockets=0`.

Fallback ladder if it does not pass:
1. Run the same Client code with `RunService.PreSimulation` replaced by `RunService.PreRender`, then by `RunService.Heartbeat`. If one passes, use that event in Step 6 (in `PassengerVisuals.start`, replace `RunService.PreSimulation:Connect(function(dt)` with the event that passed).
2. If none passes: `start_stop_play` (`is_start: false`); write `tools/studio/convert_joints.luau` (Step 2) and run it (expect `Commuter_A: <n> joints converted to Motor6D` for A, B and C); run the probe setup again, start Play and run the Client check again. It must now print `Motor6D Neck: head turned 180 degrees`. `Pose` works with either joint class, and the Studio specs accept both.
3. If Motor6D does not pass either: stop and report the outputs to TJ; don't start Task 8.

`start_stop_play` (`is_start: false`); Edit `execute_luau`: `workspace._PoseProbe:Destroy() return "removed"`.

- [ ] **Step 2: Write the fallback converter (kept in the repo either way)**

`tools/studio/convert_joints.luau`:
```luau
-- tools/studio/convert_joints.luau: FALLBACK ONLY (Task 7, if AnimationConstraint.Transform does not pose the rig).
-- Replaces every AnimationConstraint in the commuter templates with a Motor6D using the same frames, so the client
-- poses them through Motor6D.Transform instead. Paste as execute_luau code (Edit, Metro Anomaly id).
assert(game.PlaceId == 129381669307387, "convert refused: this is not the Metro Anomaly [HORRROR] place")
local folder = game:GetService("ServerStorage").Assets.Commuters
local out = {}
for _, rig in folder:GetChildren() do
	local n = 0
	for _, ac in rig:GetDescendants() do
		if ac:IsA("AnimationConstraint") and ac.Attachment0 and ac.Attachment1 then
			local m = Instance.new("Motor6D")
			m.Name = ac.Name
			m.Part0 = ac.Attachment0.Parent
			m.Part1 = ac.Attachment1.Parent
			m.C0 = ac.Attachment0.CFrame
			m.C1 = ac.Attachment1.CFrame
			m.Parent = ac.Parent
			ac:Destroy()
			n += 1
		end
	end
	table.insert(out, rig.Name .. ": " .. n .. " joints converted to Motor6D")
end
return table.concat(out, "\n")
```

- [ ] **Step 3: Write the failing Pose spec**

`tests/studio/Pose.spec.luau`:
```luau
-- Pose math on a real commuter rig (Edit mode: no physics, so the joint equation is applied by hand here; Task 7's
-- Play probe is what proves the engine applies Transform).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local REQUIRED = { "Root", "Waist", "Neck", "LeftShoulder", "LeftElbow", "LeftWrist", "RightShoulder", "RightElbow", "RightWrist", "LeftHip", "LeftKnee", "LeftAnkle", "RightHip", "RightKnee", "RightAnkle" }

return function(T)
	local t = T.new("Pose")
	local Pose = require(ReplicatedStorage.Shared.Pose)
	local rig = ServerStorage.Assets.Commuters.Commuter_A:Clone()
	local pose = Pose.new(rig)
	for _, n in REQUIRED do
		t:ok(pose:has(n), "joint " .. n)
	end

	-- transformFor: seen from the root, the child turns by exactly rot and moves by exactly offset
	local bind = CFrame.new(1, 2, 3) * CFrame.Angles(0.3, -0.7, 0.2)
	local rot = CFrame.Angles(0.5, 1.1, -0.4)
	local tr = Pose.transformFor(bind, rot)
	t:ok((bind.Rotation * tr * bind.Rotation:Inverse()):FuzzyEq(rot, 1e-4), "rotation lands in root space")
	local off = Vector3.new(0, -0.8, 0.2)
	local moved = bind * Pose.transformFor(bind, CFrame.identity, off)
	t:near((moved.Position - (bind.Position + off)).Magnitude, 0, 1e-4, "offset lands in root space")

	-- limb directions at bind: legs hang down, the A-pose left arm hangs down and out to the rig's left (-X)
	local knee = pose:bindDir("LeftKnee")
	t:ok(knee and knee.Y < -0.8, "left shin points down: " .. tostring(knee))
	local arm = pose:bindDir("LeftShoulder")
	t:ok(arm and arm.Y < -0.3 and arm.X < 0, "left arm hangs down-left: " .. tostring(arm))
	t:ok(pose:bindDir("Neck") == nil, "the neck has no single child joint")

	-- Over-Turn by hand: Head = UpperTorso * c0 * Transform * c1^-1 must face backwards
	local neck = pose.joints.Neck
	pose:setOverride("Neck", CFrame.Angles(0, math.pi, 0))
	local head = neck.part0.CFrame * neck.c0 * pose:transformOf("Neck") * neck.c1:Inverse()
	local rest = neck.part0.CFrame * neck.c0 * neck.c1:Inverse()
	t:near(head.LookVector:Dot(rest.LookVector), -1, 1e-3, "head turned 180 degrees")
	pose:clearOverrides()
	t:ok(pose:transformOf("Neck"):FuzzyEq(CFrame.identity, 1e-6), "cleared override returns to identity")

	-- seated base: the thigh turns from down to forward (-Z) in root space
	pose:applyBase("Seated")
	local hip = pose.joints.LeftHip
	local thighRot = hip.bind0.Rotation * pose:transformOf("LeftHip") * hip.bind0.Rotation:Inverse()
	local thigh = thighRot * (pose:bindDir("LeftHip") or Vector3.new(0, -1, 0))
	t:ok(thigh.Z < -0.9, "seated thigh points forward: " .. tostring(thigh))
	rig:Destroy()
	return t:done()
end
```

Push, run Studio specs. Expected: `Pose.spec: FAIL ... Pose is not a valid member of Folder "ReplicatedStorage.Shared"`.

- [ ] **Step 4: Write `src/shared/Pose.luau`**

```luau
--!strict
-- Scripted poses for the rigged commuters. Joint Transforms don't replicate, so only clients call apply().
-- A layer is a rotation (plus optional offset) in the rig's root space, "as if the parent were still in its bind
-- pose". transformFor turns it into the joint's Transform, using the kinematic joint equation
--   Part1 = Part0 * Attachment0 * Transform * Attachment1:Inverse()   (Motor6D: C0/C1 in place of the attachments)
-- Bind frames come from the attachments alone, so a rig can be measured in any current pose.
local Pose = {}
Pose.__index = Pose

type Layer = { rot: CFrame, offset: Vector3? }
type JointInfo = {
	name: string,
	joint: any,
	part0: BasePart,
	part1: BasePart,
	c0: CFrame,
	c1: CFrame,
	bind0: CFrame,
	child: string?,
}

local DOWN = Vector3.new(0, -1, 0)

local function frames(joint: Instance): (BasePart?, BasePart?, CFrame?, CFrame?)
	if joint:IsA("Motor6D") then
		return joint.Part0, joint.Part1, joint.C0, joint.C1
	elseif joint:IsA("AnimationConstraint") then
		local a0, a1 = joint.Attachment0, joint.Attachment1
		if a0 and a1 and a0.Parent and a1.Parent and a0.Parent:IsA("BasePart") and a1.Parent:IsA("BasePart") then
			return a0.Parent, a1.Parent, a0.CFrame, a1.CFrame
		end
	end
	return nil, nil, nil, nil
end

function Pose.rotationBetween(a: Vector3, b: Vector3): CFrame
	local ua, ub = a.Unit, b.Unit
	local dot = math.clamp(ua:Dot(ub), -1, 1)
	local axis = ua:Cross(ub)
	if axis.Magnitude < 1e-6 then
		if dot > 0 then
			return CFrame.identity
		end
		local helper = if math.abs(ua.X) < 0.9 then Vector3.xAxis else Vector3.yAxis
		return CFrame.fromAxisAngle(ua:Cross(helper).Unit, math.pi)
	end
	return CFrame.fromAxisAngle(axis.Unit, math.acos(dot))
end

function Pose.transformFor(bind0: CFrame, rot: CFrame, offset: Vector3?): CFrame
	local b = bind0.Rotation
	local t = b:Inverse() * rot.Rotation * b
	if offset then
		return CFrame.new(b:VectorToObjectSpace(offset)) * t
	end
	return t
end

function Pose.new(rig: Model)
	local root = rig:FindFirstChild("HumanoidRootPart")
	assert(root and root:IsA("BasePart"), rig:GetFullName() .. " has no HumanoidRootPart")
	local joints: { [string]: JointInfo } = {}
	local byPart0: { [BasePart]: { JointInfo } } = {}
	for _, d in rig:GetDescendants() do
		if (d:IsA("Motor6D") or d:IsA("AnimationConstraint")) and not joints[d.Name] then
			local p0, p1, c0, c1 = frames(d)
			if p0 and p1 and c0 and c1 then
				local info: JointInfo = { name = d.Name, joint = d, part0 = p0, part1 = p1, c0 = c0, c1 = c1, bind0 = CFrame.identity, child = nil }
				joints[d.Name] = info
				byPart0[p0] = byPart0[p0] or {}
				table.insert(byPart0[p0], info)
			end
		end
	end
	-- bind frame of every part relative to the root, walking out from the root with Transform = identity
	local bindPart: { [BasePart]: CFrame } = { [root] = CFrame.identity }
	local queue: { BasePart } = { root }
	local i = 1
	while i <= #queue do
		local p = queue[i]
		i += 1
		local list = byPart0[p]
		if list then
			for _, info in list do
				info.bind0 = bindPart[p] * info.c0
				if not bindPart[info.part1] then
					bindPart[info.part1] = info.bind0 * info.c1:Inverse()
					table.insert(queue, info.part1)
				end
			end
		end
	end
	-- a limb joint's child is the single joint that starts on its Part1 (Shoulder -> Elbow -> Wrist, Hip -> Knee)
	for _, info in joints do
		local nexts = byPart0[info.part1]
		if nexts and #nexts == 1 then
			info.child = nexts[1].name
		end
	end
	return setmetatable({
		rig = rig,
		root = root,
		joints = joints,
		base = {} :: { [string]: Layer },
		overrides = {} :: { [string]: Layer },
	}, Pose)
end

export type Pose = typeof(Pose.new(Instance.new("Model")))

function Pose.has(self: Pose, name: string): boolean
	return self.joints[name] ~= nil
end

-- direction from this joint to its child joint in root space at bind (nil for joints with no single child)
function Pose.bindDir(self: Pose, name: string): Vector3?
	local info = self.joints[name]
	local child = info and info.child and self.joints[info.child]
	if not (info and child) then
		return nil
	end
	local d = child.bind0.Position - info.bind0.Position
	if d.Magnitude < 1e-4 then
		return nil
	end
	return d.Unit
end

function Pose.pivotWorld(self: Pose, name: string): Vector3?
	local info = self.joints[name]
	return info and (info.part0.CFrame * info.c0).Position
end

function Pose.rootCFrame(self: Pose): CFrame
	return self.root.CFrame
end

function Pose.setBase(self: Pose, name: string, rot: CFrame, offset: Vector3?)
	if self.joints[name] then
		self.base[name] = { rot = rot, offset = offset }
	end
end

function Pose.setOverride(self: Pose, name: string, rot: CFrame, offset: Vector3?)
	if self.joints[name] then
		self.overrides[name] = { rot = rot, offset = offset }
	end
end

function Pose.clearOverride(self: Pose, name: string)
	self.overrides[name] = nil
end

function Pose.clearOverrides(self: Pose)
	table.clear(self.overrides)
end

function Pose.transformOf(self: Pose, name: string): CFrame
	local info = self.joints[name]
	local layer = self.overrides[name] or self.base[name]
	if not (info and layer) then
		return CFrame.identity
	end
	return Pose.transformFor(info.bind0, layer.rot, layer.offset)
end

-- write every joint; call from RunService.PreSimulation so the Animator can't overwrite it this frame
function Pose.apply(self: Pose)
	for name, info in self.joints do
		info.joint.Transform = self:transformOf(name)
	end
end

local function armsDown(pose: Pose, lean: number)
	for _, side in { "Left", "Right" } do
		local dir = pose:bindDir(side .. "Shoulder")
		if dir then
			pose:setBase(side .. "Shoulder", CFrame.Angles(lean, 0, 0) * Pose.rotationBetween(dir, DOWN))
		end
	end
end

local function legsStraight(pose: Pose, side: string): CFrame
	local dir = pose:bindDir(side .. "Hip")
	return if dir then Pose.rotationBetween(dir, DOWN) else CFrame.identity
end

Pose.BASES = {
	-- hands resting on the thighs, thighs level, shins straight down, head a touch forward
	Seated = function(pose: Pose)
		armsDown(pose, math.rad(20))
		for _, side in { "Left", "Right" } do
			pose:setBase(side .. "Elbow", CFrame.Angles(math.rad(55), 0, 0))
			pose:setBase(side .. "Hip", CFrame.Angles(math.rad(90), 0, 0) * legsStraight(pose, side))
			pose:setBase(side .. "Knee", CFrame.Angles(math.rad(-90), 0, 0))
		end
		pose:setBase("Neck", CFrame.Angles(math.rad(-6), 0, 0))
	end,
	Standing = function(pose: Pose)
		armsDown(pose, 0)
		for _, side in { "Left", "Right" } do
			pose:setBase(side .. "Hip", legsStraight(pose, side))
		end
	end,
}

function Pose.applyBase(self: Pose, kind: string)
	table.clear(self.base)
	local builder = Pose.BASES[kind] or Pose.BASES.Seated
	builder(self)
end

return Pose
```

Push, run Studio specs. Expected: `Pose.spec: ok (<n> checks)` and `ALL STUDIO SPECS PASS`.

- [ ] **Step 5: Write `src/client/PassengerVisuals.luau`**

```luau
--!nonstrict
-- Client side of every commuter: base pose (attribute Pose = "Seated" | "Standing"), the fake's anomaly visuals
-- (attribute Anomaly = id) and the reveal tint (attribute Reveal = true). Joint Transforms don't replicate, so all of
-- this runs here, written every frame in PreSimulation.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Pose = require(Shared:WaitForChild("Pose"))
local catalog = require(Shared:WaitForChild("AnomalyRegistry"))

local PassengerVisuals = {}
local entries = {}

local function stopAnomaly(e)
	if e.cleanup then
		local ok, err = pcall(e.cleanup)
		if not ok then
			warn("[PassengerVisuals] cleanup failed: " .. tostring(err))
		end
		e.cleanup = nil
	end
	table.clear(e.frameFns)
	e.pose:clearOverrides()
end

local function startAnomaly(e)
	local id = e.rig:GetAttribute("Anomaly")
	if type(id) ~= "string" or id == "" then
		return
	end
	local def = catalog:get(id)
	if not (def and def.client) then
		return
	end
	local ctx = {
		rig = e.rig,
		pose = e.pose,
		config = Config,
		cameraPosition = function()
			return workspace.CurrentCamera.CFrame.Position
		end,
		onFrame = function(fn)
			table.insert(e.frameFns, fn)
			return function()
				local i = table.find(e.frameFns, fn)
				if i then
					table.remove(e.frameFns, i)
				end
			end
		end,
	}
	local ok, res = pcall(def.client, ctx)
	if not ok then
		warn("[PassengerVisuals] " .. id .. " client failed: " .. tostring(res))
	elseif typeof(res) == "function" then
		e.cleanup = res
	end
end

local function applyReveal(e)
	if not e.rig:GetAttribute("Reveal") then
		return
	end
	-- placeholder reveal (the cracked-porcelain face is an M2 open item): the head flushes dark red
	local head = e.rig:FindFirstChild("Head")
	if head and head:IsA("BasePart") then
		local sa = head:FindFirstChildOfClass("SurfaceAppearance")
		local ok = sa and pcall(function()
			sa.Color = Color3.fromRGB(150, 25, 25)
		end)
		if not ok then
			head.Color = Color3.fromRGB(150, 25, 25)
		end
	end
end

local function remove(rig)
	local e = entries[rig]
	if not e then
		return
	end
	entries[rig] = nil
	stopAnomaly(e)
	for _, c in e.conns do
		c:Disconnect()
	end
end

local function add(rig, tries)
	if not rig:IsA("Model") or entries[rig] then
		return
	end
	local ok, pose = pcall(Pose.new, rig)
	if not ok then
		if (tries or 0) < 30 then
			task.delay(0.1, add, rig, (tries or 0) + 1) -- descendants still replicating
		else
			warn("[PassengerVisuals] can't pose " .. rig:GetFullName() .. ": " .. tostring(pose))
		end
		return
	end
	local e = { rig = rig, pose = pose, cleanup = nil, frameFns = {}, conns = {} }
	entries[rig] = e
	pose:applyBase(rig:GetAttribute("Pose") or "Seated")
	startAnomaly(e)
	applyReveal(e)
	table.insert(e.conns, rig:GetAttributeChangedSignal("Pose"):Connect(function()
		pose:applyBase(rig:GetAttribute("Pose") or "Seated")
	end))
	table.insert(e.conns, rig:GetAttributeChangedSignal("Anomaly"):Connect(function()
		stopAnomaly(e)
		startAnomaly(e)
	end))
	table.insert(e.conns, rig:GetAttributeChangedSignal("Reveal"):Connect(function()
		applyReveal(e)
	end))
end

function PassengerVisuals.start()
	local passengers = workspace:WaitForChild("Run"):WaitForChild("Car"):WaitForChild("Passengers")
	for _, c in passengers:GetChildren() do
		add(c)
	end
	passengers.ChildAdded:Connect(add)
	passengers.ChildRemoved:Connect(remove)
	RunService.PreSimulation:Connect(function(dt)
		for _, e in entries do
			for _, fn in table.clone(e.frameFns) do
				local ok, err = pcall(fn, dt)
				if not ok then
					warn("[PassengerVisuals] frame update failed: " .. tostring(err))
				end
			end
			e.pose:apply()
		end
	end)
end

return PassengerVisuals
```

- [ ] **Step 6: Write the client entry point**

`src/client/Main.client.luau` (Task 11 replaces it with the version that also wires effects):
```luau
-- Client entry point: starts the commuter visuals. (Task 11 adds the effects remote.)
local Client = script.Parent
local PassengerVisuals = require(Client:WaitForChild("PassengerVisuals"))

PassengerVisuals.start()
```
Run `bash tools/test.sh` (compile check), push, run Studio specs (`compile: all ok`).

- [ ] **Step 7: Check the seated and standing poses in Play**

Edit `execute_luau`:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local old = workspace:FindFirstChild("Run")
if old then
	old:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
local car = Instance.new("Model")
car.Name = "Car"
car.Parent = run
local passengers = Instance.new("Folder")
passengers.Name = "Passengers"
passengers.Parent = car
local lamp = Instance.new("Part")
lamp.Anchored = true
lamp.Transparency = 1
lamp.CanCollide = false
lamp.Position = Vector3.new(42, 9, 34)
local light = Instance.new("PointLight")
light.Brightness = 3
light.Range = 24
light.Parent = lamp
lamp.Parent = car
local C = game:GetService("ServerStorage").Assets.Commuters
local seated = C.Commuter_A:Clone()
seated.Name = "P1"
seated:PivotTo(CFrame.new(40, 1.95, 40) * CFrame.new(-seated:GetAttribute("HipOffset")))
seated:SetAttribute("Pose", "Seated")
seated:SetAttribute("Anomaly", "")
seated.Parent = passengers
local standing = C.Commuter_B:Clone()
standing.Name = "P2"
standing:PivotTo(CFrame.new(44, standing:GetAttribute("RestHrpHeight"), 40))
standing:SetAttribute("Pose", "Standing")
standing:SetAttribute("Anomaly", "")
standing.Parent = passengers
run.Parent = workspace
return "pose stage ready"
```
`start_stop_play` (`true`). Client `execute_luau`:
```luau
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(Vector3.new(42, 4, 31), Vector3.new(42, 2.5, 40))
return "camera parked (front)"
```
`screen_capture` (`pose-front`), `latest_capture.sh pose-front`; then Client `cam.CFrame = CFrame.lookAt(Vector3.new(31, 3, 40), Vector3.new(40, 2, 40)) return "side"`, `screen_capture` (`pose-side`), `latest_capture.sh pose-side`. Read both. P1 (seated): thighs level and pointing forward (-Z, toward the camera in the front shot), shins straight down to the ground, forearms resting forward over the thighs, head upright with a slight nod. P2 (standing): arms straight down at the sides.

If something is off, change only `Pose.BASES.Seated` in `src/shared/Pose.luau`, push, and repeat this step:

| What the shot shows | Change |
|---|---|
| thighs point backwards or up | hips `math.rad(90)` → `math.rad(-90)` and knees `math.rad(-90)` → `math.rad(90)` |
| shins point forward | knees `math.rad(-90)` → `math.rad(90)` |
| forearms point back or into the body | elbows `math.rad(55)` → `math.rad(-55)` |
| head tips back | neck `math.rad(-6)` → `math.rad(6)` |
| upper arms lean too far forward/back | shoulder lean `math.rad(20)` → `math.rad(10)` / `math.rad(30)` |

`start_stop_play` (`false`). Edit `execute_luau`: `workspace.Run:Destroy() return "removed"` (the server builds its own `Run` from Task 13 on).

- [ ] **Step 8: Commit**

```bash
git add src/shared/Pose.luau src/client/PassengerVisuals.luau src/client/Main.client.luau tests/studio/Pose.spec.luau tools/studio/convert_joints.luau
git commit -m "feat: client-side commuter poses (Transform verified in Play: <result of Step 1>)" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 8: CarBuilder

**Files:**
- Create: `src/server/CarBuilder.luau`, `tests/studio/CarBuilder.spec.luau`
- Modify (only if Step 4 needs it): `src/shared/CarSpec.luau` (`SEAT_HIP_HEIGHT`, `SEAT_HIP_FROM_WALL`)

**Interfaces:**
- Consumes: `ServerStorage.Assets.{Car, Commuters, Models}` (Tasks 5-6), `CarSpec` (Task 2), `Layout` (Task 2).
- Produces: `CarBuilder.new({parent: Instance, origin: CFrame, assets: Folder?}) -> builder` with `builder.car: Model`, `builder.origin: CFrame`, and methods `toWorld(localCF) -> CFrame`, `toLocal(worldPos) -> Vector3`, `floorY() -> number`, `slotCFrame(slotId) -> CFrame`, `entryCFrame() -> CFrame`, `place(model, slotId)` (seat; sets attribute `Slot`), `stand(model, faceToward: Vector3?)` (Pose "Standing", standing hitbox), `glide(model, target: Vector3, step: number, catch: number) -> boolean` (true when within `catch`), `setHitbox(model, "Seated"|"Standing")`, `spawnCommuter(variant, name, slotId) -> Model`, `clear()`, `dress(layout, anomalyId, rng) -> {passengers: {Model}, fake: Model}` (commuters named `P1..Pn` in `car.Passengers`, the fake's `Anomaly` attribute set, half the cars get a bag on a free seat, lights on, door locked), `setDoorLocked(locked)`, `openDoor()`, `setLed(text, "normal"|"warning")`, `setLights(on)`, `destroy()`. Every commuter carries welded `HitboxSeated` and `HitboxStanding` parts (only the active one has `CanQuery = true`).

- [ ] **Step 1: Write the failing CarBuilder spec**

`tests/studio/CarBuilder.spec.luau`:
```luau
-- CarBuilder in Edit mode: dress a fixed layout far from everything, check seating, hitboxes, door, LED and lights.
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(T)
	local t = T.new("CarBuilder")
	local CarBuilder = require(ServerScriptService.Server.CarBuilder)
	local Rng = require(ReplicatedStorage.Shared.Rng)
	local old = workspace:FindFirstChild("_SpecCar")
	if old then
		old:Destroy()
	end
	local temp = Instance.new("Folder")
	temp.Name = "_SpecCar"
	temp.Parent = workspace
	local origin = CFrame.new(5000, 500, 5000)
	local b = CarBuilder.new({ parent = temp, origin = origin })
	t:near((b.car:GetPivot().Position - origin.Position).Magnitude, 0, 1e-3, "car at its origin")

	local layout = { count = 3, slots = { "L2", "L5", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 2 }
	local d = b:dress(layout, "OverTurn", Rng.new(3))
	t:eq(#b.car.Passengers:GetChildren(), 3, "three commuters")
	t:eq(d.fake.Name, "P2", "fake is P2")
	t:eq(d.fake:GetAttribute("Anomaly"), "OverTurn", "fake carries the anomaly id")
	t:eq(d.passengers[1]:GetAttribute("Anomaly"), "", "real commuters carry none")
	for i, p in d.passengers do
		local hip = p.PrimaryPart.CFrame * p:GetAttribute("HipOffset")
		local want = (b:slotCFrame(layout.slots[i]) * CFrame.new(0, 0, -p:GetAttribute("SeatForward"))).Position
		t:near((hip - want).Magnitude, 0, 1e-3, p.Name .. " hips on its seat")
		t:eq(p.HitboxSeated.CanQuery, true, p.Name .. " seated hitbox live")
		t:eq(p.HitboxStanding.CanQuery, false, p.Name .. " standing hitbox off")
		t:eq(p:GetAttribute("Pose"), "Seated", p.Name .. " pose")
	end

	b:place(d.fake, "L6")
	t:eq(d.fake:GetAttribute("Slot"), "L6", "moved to L6")
	local hip = d.fake.PrimaryPart.CFrame * d.fake:GetAttribute("HipOffset")
	t:near((hip - b:slotCFrame("L6").Position).Magnitude, d.fake:GetAttribute("SeatForward"), 1e-3, "hips on L6")
	t:near((d.fake.HitboxSeated.Position - (b:slotCFrame("L6") * CFrame.new(0, 0.725, -0.75)).Position).Magnitude, 0, 0.7, "hitbox followed")

	b:stand(d.fake, origin.Position)
	t:eq(d.fake:GetAttribute("Pose"), "Standing", "standing")
	t:eq(d.fake.HitboxStanding.CanQuery, true, "standing hitbox live")
	t:eq(d.fake.HitboxSeated.CanQuery, false, "seated hitbox off")
	t:near(d.fake:GetPivot().Position.Y, b:floorY() + d.fake:GetAttribute("RestHrpHeight"), 1e-3, "feet on the floor")

	local target = d.fake:GetPivot().Position + Vector3.new(10, 0, 0)
	t:eq(b:glide(d.fake, target, 2, 3), false, "still 8 studs away")
	t:near((d.fake:GetPivot().Position - target).Magnitude, 8, 1e-3, "moved 2 studs")
	t:eq(b:glide(d.fake, target, 100, 3), true, "reached the catch radius")

	t:eq(b.car.ExitDoor.ProximityPrompt.Enabled, false, "door locked after dress")
	b:setDoorLocked(false)
	t:eq(b.car.ExitDoor.ProximityPrompt.Enabled, true, "door unlocked")
	b:openDoor()
	t:eq(b.car.ExitDoor.CanCollide, false, "open door lets you through")
	b:setDoorLocked(true)
	t:eq(b.car.ExitDoor.CanCollide, true, "relocked door blocks")
	b:setLed("TEST", "warning")
	t:eq(b.car.LEDDisplay.SurfaceGui.Text.Text, "TEST", "LED text")
	b:setLights(false)
	for _, strip in b.car.Lights:GetChildren() do
		t:eq(strip:FindFirstChildOfClass("SurfaceLight").Enabled, false, "light off")
	end
	b:clear()
	t:eq(#b.car.Passengers:GetChildren(), 0, "cleared")
	temp:Destroy()
	return t:done()
end
```

Push, run Studio specs. Expected: `CarBuilder.spec: FAIL ... CarBuilder is not a valid member of Folder "ServerScriptService.Server"` (or `Server is not a valid member` if the folder doesn't exist yet).

- [ ] **Step 2: Write `src/server/CarBuilder.luau`**

```luau
--!nonstrict
-- The one physical car, reused for every stop: clone the template once, then re-dress it in place between cars
-- (commuters, hitboxes, a stray bag), lock and unlock the exit door, drive the LED text and the lights.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CarSpec = require(Shared.CarSpec)

local CarBuilder = {}
CarBuilder.__index = CarBuilder

local LED_COLORS = { normal = Color3.fromRGB(255, 150, 20), warning = Color3.fromRGB(255, 40, 30) }
local STRIP_ON = Color3.fromRGB(236, 241, 255)
local STRIP_OFF = Color3.fromRGB(40, 42, 46)

local function vec(t): Vector3
	return Vector3.new(t.x, t.y, t.z)
end

-- puts the bottom-centre of the model's bounding box at cf
local function placeBottom(model: Model, cf: CFrame)
	local boxCF, size = model:GetBoundingBox()
	local anchor = model:GetPivot():ToObjectSpace(boxCF * CFrame.new(0, -size.Y / 2, 0))
	model:PivotTo(cf * anchor:Inverse())
end

local function hitbox(name: string, size: Vector3, cf: CFrame, root: BasePart): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Transparency = 1
	p.Anchored = false
	p.Massless = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = root
	weld.Part1 = p
	weld.Parent = p
	return p
end

-- opts: { parent: Instance, origin: CFrame, assets: Folder? (defaults to ServerStorage.Assets) }
function CarBuilder.new(opts)
	local assets = opts.assets or ServerStorage:WaitForChild("Assets")
	local car = assets:WaitForChild("Car"):Clone()
	car:PivotTo(opts.origin)
	car.Parent = opts.parent
	local self = setmetatable({
		car = car,
		origin = opts.origin,
		commuters = assets:WaitForChild("Commuters"),
		models = assets:WaitForChild("Models"),
		doorClosed = car.ExitDoor.CFrame,
	}, CarBuilder)
	return self
end

function CarBuilder:toWorld(localCF: CFrame): CFrame
	return self.origin * localCF
end

function CarBuilder:toLocal(worldPos: Vector3): Vector3
	return self.origin:PointToObjectSpace(worldPos)
end

function CarBuilder:floorY(): number
	return self.origin.Position.Y
end

function CarBuilder:slotCFrame(slotId: string): CFrame
	local slot = self.car.SeatSlots:FindFirstChild(slotId)
	assert(slot, "unknown seat slot " .. tostring(slotId))
	return slot.CFrame
end

function CarBuilder:entryCFrame(): CFrame
	return self.car.EntryPoint.CFrame
end

-- seat a commuter: its hip midpoint lands on the slot, facing the aisle
function CarBuilder:place(model: Model, slotId: string)
	local slot = self:slotCFrame(slotId)
	local hip = model:GetAttribute("HipOffset") or Vector3.zero
	local forward = model:GetAttribute("SeatForward") or 0
	model:PivotTo(slot * CFrame.new(0, 0, -forward) * CFrame.new(-hip))
	model:SetAttribute("Slot", slotId)
end

-- stand a commuter up in the aisle in front of its seat, facing faceToward (or the aisle)
function CarBuilder:stand(model: Model, faceToward: Vector3?)
	local slotId = model:GetAttribute("Slot")
	local slot = self:slotCFrame(slotId)
	local spot = (slot * CFrame.new(0, 0, -CarSpec.STAND_FORWARD)).Position
	local y = self:floorY() + (model:GetAttribute("RestHrpHeight") or 3)
	spot = Vector3.new(spot.X, y, spot.Z)
	local look = faceToward and Vector3.new(faceToward.X, y, faceToward.Z) or spot + slot.LookVector
	if (look - spot).Magnitude < 0.01 then
		look = spot + slot.LookVector
	end
	model:PivotTo(CFrame.lookAt(spot, look))
	model:SetAttribute("Pose", "Standing")
	self:setHitbox(model, "Standing")
end

-- slide a standing commuter up to `step` studs toward target; true once it is within `catch` studs
function CarBuilder:glide(model: Model, target: Vector3, step: number, catch: number): boolean
	local from = model:GetPivot().Position
	local flat = Vector3.new(target.X, from.Y, target.Z)
	local delta = flat - from
	local dist = delta.Magnitude
	if dist <= catch then
		return true
	end
	local move = math.min(step, dist - catch)
	local pos = from + delta.Unit * move
	model:PivotTo(CFrame.lookAt(pos, flat))
	return dist - move <= catch + 1e-6
end

function CarBuilder:setHitbox(model: Model, kind: string)
	local seated, standing = model:FindFirstChild("HitboxSeated"), model:FindFirstChild("HitboxStanding")
	if seated then
		seated.CanQuery = kind == "Seated"
	end
	if standing then
		standing.CanQuery = kind == "Standing"
	end
end

function CarBuilder:spawnCommuter(variant: string, name: string, slotId: string): Model
	local template = self.commuters:FindFirstChild("Commuter_" .. variant) or self.commuters:FindFirstChildWhichIsA("Model")
	local model = template:Clone()
	model.Name = name
	self:place(model, slotId)
	local root = model.PrimaryPart
	local hs = CarSpec.HITBOX_SEATED
	local seatedCF = self:slotCFrame(slotId) * CFrame.new(vec(hs.offset))
	hitbox("HitboxSeated", vec(hs.size), seatedCF, root).Parent = model
	local st = CarSpec.HITBOX_STANDING
	local standingCF = root.CFrame * CFrame.new(0, -(model:GetAttribute("RestHrpHeight") or 3) + st.size.y / 2, 0)
	hitbox("HitboxStanding", vec(st.size), standingCF, root).Parent = model
	model:SetAttribute("Pose", "Seated")
	model:SetAttribute("Anomaly", "")
	model:SetAttribute("Reveal", false)
	model:SetAttribute("Variant", variant)
	self:setHitbox(model, "Seated")
	return model
end

function CarBuilder:clear()
	self.car.Passengers:ClearAllChildren()
	self.car.Dressing:ClearAllChildren()
end

-- returns { passengers = {Model}, fake = Model }
function CarBuilder:dress(layout, anomalyId: string, rng)
	self:clear()
	self:setLights(true)
	self:setDoorLocked(true)
	local passengers = {}
	for i, slotId in layout.slots do
		local model = self:spawnCommuter(layout.outfits[i], "P" .. i, slotId)
		model.Parent = self.car.Passengers
		passengers[i] = model
	end
	local fake = passengers[layout.fakeIndex]
	fake:SetAttribute("Anomaly", anomalyId)
	-- variation: half the cars get a bag left on a free seat
	if rng:nextFloat() < 0.5 then
		local free = {}
		for _, id in CarSpec.seatIds() do
			if not table.find(layout.slots, id) then
				table.insert(free, id)
			end
		end
		local seat = CarSpec.seat(rng:pick(free))
		local bag = self.models.metro_backpack:Clone()
		for _, d in bag:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
			end
		end
		local spot = CFrame.new(seat.x, CarSpec.SEAT_CUSHION_HEIGHT, seat.z - seat.facing * 0.3)
		placeBottom(bag, self:toWorld(spot * CFrame.Angles(0, if seat.facing > 0 then math.pi else 0, 0)))
		bag.Parent = self.car.Dressing
	end
	return { passengers = passengers, fake = fake }
end

function CarBuilder:setDoorLocked(locked: boolean)
	local door = self.car.ExitDoor
	door.CFrame = self.doorClosed
	door.CanCollide = true
	door.Transparency = 0
	door.ProximityPrompt.Enabled = not locked
end

function CarBuilder:openDoor()
	local door = self.car.ExitDoor
	door.ProximityPrompt.Enabled = false
	door.CanCollide = false
	door.CFrame = self.doorClosed * CFrame.new(0, 0, CarSpec.END_DOOR.width)
end

function CarBuilder:setLed(text: string, style: string?)
	local label = self.car.LEDDisplay.SurfaceGui.Text
	label.Text = text
	label.TextColor3 = LED_COLORS[style or "normal"] or LED_COLORS.normal
end

function CarBuilder:setLights(on: boolean)
	for _, strip in self.car.Lights:GetChildren() do
		strip.Material = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic
		strip.Color = if on then STRIP_ON else STRIP_OFF
		for _, l in strip:GetChildren() do
			if l:IsA("Light") then
				l.Enabled = on
			end
		end
	end
end

function CarBuilder:destroy()
	self.car:Destroy()
end

return CarBuilder
```

- [ ] **Step 3: Push and run the Studio specs to verify they pass**

Expected: `CarBuilder.spec: ok (<n> checks)` and `ALL STUDIO SPECS PASS`.

- [ ] **Step 4: Check the seated commuters in the real car (Play)**

`start_stop_play` (`true`). Server `execute_luau`:
```luau
local CarBuilder = require(game:GetService("ServerScriptService").Server.CarBuilder)
local Rng = require(game:GetService("ReplicatedStorage").Shared.Rng)
local old = workspace:FindFirstChild("Run")
if old then
	old:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
run.Parent = workspace
local b = CarBuilder.new({ parent = run, origin = CFrame.new(0, 60, -300) })
local d = b:dress({ count = 4, slots = { "L2", "L4", "R7", "R8" }, outfits = { "A", "B", "C", "A" }, fakeIndex = 1 }, "", Rng.new(1))
return "dressed " .. #d.passengers .. " commuters"
```
Client `execute_luau`:
```luau
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(Vector3.new(-27, 65.4, -300), Vector3.new(10, 62, -300))
return "entry view"
```
`screen_capture` (`dressed-entry`), `latest_capture.sh dressed-entry`. Client: `workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(-23, 64.5, -298.5), Vector3.new(-23, 61.8, -303.8)) return "L2 close-up"`, `screen_capture` (`dressed-seat`), `latest_capture.sh dressed-seat`. Read both: hips on the cushion (not floating, not sunk), back close to the backrest, feet on the floor, knees in front of the bench; C sits a little forward; LED and lights on.
If the hips float or sink, change `CarSpec.SEAT_HIP_HEIGHT` by 0.1 steps; if they sit too far forward or into the backrest, change `CarSpec.SEAT_HIP_FROM_WALL` by 0.1 steps. After a change: `start_stop_play` (`false`), `bash tools/test.sh`, push, run `tools/studio/build_car.luau` (the slots move), run Studio specs, repeat this step.
`start_stop_play` (`false`).

- [ ] **Step 5: Commit**

```bash
git add src/server/CarBuilder.luau tests/studio/CarBuilder.spec.luau src/shared/CarSpec.luau
git commit -m "feat: CarBuilder re-dresses the one car (commuters, hitboxes, door, LED, lights)" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 9: Anomalies Over-Turn, Long Reach and Tracker

**Files:**
- Create: `src/shared/Anomalies/OverTurn.luau`, `src/shared/Anomalies/LongReach.luau`, `src/shared/Anomalies/Tracker.luau`
- Test: `tests/unit/anomalies.spec.luau`

**Interfaces:**
- Consumes: the anomaly definition shape (Task 3), the client ctx and `Pose` methods (Task 7), `Config.LONG_REACH_*`, `Config.TRACKER_*`.
- Produces: three client-only anomalies registered automatically by `AnomalyRegistry`: `OverTurn` (body, difficulty 1: neck yaw 180°), `LongReach` (body, 2: arms straight down and forward, elbow and wrist pulled apart by `LONG_REACH_STRETCH`), `Tracker` (behaviour, 1: neck yaw/pitch follow the camera, clamped and smoothed).

- [ ] **Step 1: Write the failing anomalies test**

`tests/unit/anomalies.spec.luau` (Task 10 adds three more modules to `defs`):
```luau
local T = require("./t")
local AnomalyCatalog = require("../../src/shared/AnomalyCatalog")

-- every module under src/shared/Anomalies; Lune can load them because Roblox globals are only used inside the
-- server/client functions
local defs = {
	require("../../src/shared/Anomalies/OverTurn"),
	require("../../src/shared/Anomalies/LongReach"),
	require("../../src/shared/Anomalies/Tracker"),
}

local EXPECTED = {
	OverTurn = { group = "body", side = "client" },
	LongReach = { group = "body", side = "client" },
	Tracker = { group = "behaviour", side = "client" },
	SeatShuffle = { group = "behaviour", side = "server" },
	WrongSeason = { group = "props", side = "client" },
	StandUp = { group = "attacker", side = "server" },
}

T.test("all M1 anomalies load into one catalog", function()
	local c = AnomalyCatalog.new(defs)
	local n = 0
	for id, want in EXPECTED do
		local d = c:get(id)
		if d then
			n += 1
			T.eq(d.group, want.group, id .. " group")
			T.ok(d[want.side] ~= nil, id .. " has its " .. want.side .. " function")
			T.ok(d.soloOk and not d.duoOnly, id .. " is a solo anomaly")
		end
	end
	T.eq(n, #defs, "every loaded module is an expected M1 anomaly")
	T.eq(#c.list, #defs, "catalog size")
end)

T.test("Seat Shuffle needs a free seat next to the fake", function()
	local c = AnomalyCatalog.new(defs)
	local d = c:get("SeatShuffle")
	if d then
		T.eq(d.requires.needsFreeAdjacentSeat, true, "requirement")
	end
end)

T.test("early cars have at least 3 easy anomalies, so the repeat rule always leaves one", function()
	local easy = 0
	for _, d in defs do
		if d.difficulty == 1 then
			easy += 1
		end
	end
	T.ok(#defs < 6 or easy >= 3, "easy anomalies: " .. easy)
end)

T.finish()
```

Run: `bash tools/test.sh anomalies`
Expected: FAIL with `could not resolve child component "Anomalies"`.

- [ ] **Step 2: Write the three modules**

`src/shared/Anomalies/OverTurn.luau`:
```luau
--!strict
-- Body #3: the fake's head rests turned all the way round, facing the window behind it.
return {
	id = "OverTurn",
	name = "Over-Turn",
	group = "body",
	difficulty = 1,
	soloOk = true,
	duoOnly = false,
	requires = {},
	client = function(ctx: any)
		ctx.pose:setOverride("Neck", CFrame.Angles(0, math.pi, 0))
		return function()
			ctx.pose:clearOverride("Neck")
		end
	end,
}
```

`src/shared/Anomalies/LongReach.luau`:
```luau
--!strict
-- Body #4: a seated commuter's arms hang down to the floor. Bones can't scale at runtime, so the elbow and wrist
-- joints are pulled apart along the arm instead.
return {
	id = "LongReach",
	name = "Long Reach",
	group = "body",
	difficulty = 2,
	soloOk = true,
	duoOnly = false,
	requires = {},
	client = function(ctx: any)
		local pose = ctx.pose
		local stretch = ctx.config.LONG_REACH_STRETCH
		local lean = CFrame.Angles(ctx.config.LONG_REACH_FORWARD, 0, 0)
		local touched = {}
		for _, side in { "Left", "Right" } do
			local upper = pose:bindDir(side .. "Shoulder")
			if upper then
				local lower = pose:bindDir(side .. "Elbow") or upper
				pose:setOverride(side .. "Shoulder", lean * pose.rotationBetween(upper, Vector3.new(0, -1, 0)))
				pose:setOverride(side .. "Elbow", CFrame.identity, upper * stretch)
				pose:setOverride(side .. "Wrist", CFrame.identity, lower * stretch)
				table.insert(touched, side)
			end
		end
		return function()
			for _, side in touched do
				pose:clearOverride(side .. "Shoulder")
				pose:clearOverride(side .. "Elbow")
				pose:clearOverride(side .. "Wrist")
			end
		end
	end,
}
```

`src/shared/Anomalies/Tracker.luau`:
```luau
--!strict
-- Behaviour #12: one faceless head follows you as you walk past.
return {
	id = "Tracker",
	name = "Tracker",
	group = "behaviour",
	difficulty = 1,
	soloOk = true,
	duoOnly = false,
	requires = {},
	client = function(ctx: any)
		local cfg = ctx.config
		local yaw, pitch = 0, 0
		local stop = ctx.onFrame(function(dt: number)
			local target = ctx.cameraPosition()
			local pivot = ctx.pose:pivotWorld("Neck")
			if not (target and pivot) then
				return
			end
			local dir = ctx.pose:rootCFrame():VectorToObjectSpace(target - pivot)
			if dir.Magnitude < 0.1 then
				return
			end
			dir = dir.Unit
			local wantYaw = math.clamp(math.atan2(-dir.X, -dir.Z), -cfg.TRACKER_MAX_YAW, cfg.TRACKER_MAX_YAW)
			local wantPitch = math.clamp(math.asin(dir.Y), -cfg.TRACKER_MAX_PITCH, cfg.TRACKER_MAX_PITCH)
			local a = 1 - math.exp(-cfg.TRACKER_SPEED * dt)
			yaw += (wantYaw - yaw) * a
			pitch += (wantPitch - pitch) * a
			ctx.pose:setOverride("Neck", CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0))
		end)
		return function()
			stop()
			ctx.pose:clearOverride("Neck")
		end
	end,
}
```

- [ ] **Step 3: Run the tests to verify they pass**

Run: `bash tools/test.sh anomalies`
Expected: `3 passed, 0 failed`. Then `bash tools/test.sh` → `ALL LOCAL TESTS PASS`.

- [ ] **Step 4: Push and run the Studio specs**

Expected: `Registry.spec: ok (5 checks)` (three modules found under their own names, catalog size, the director picks for car 10) and `ALL STUDIO SPECS PASS`.

- [ ] **Step 5: See each tell in Play**

`start_stop_play` (`true`). Server `execute_luau`:
```luau
local CarBuilder = require(game:GetService("ServerScriptService").Server.CarBuilder)
local Rng = require(game:GetService("ReplicatedStorage").Shared.Rng)
local old = workspace:FindFirstChild("Run")
if old then
	old:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
run.Parent = workspace
local b = CarBuilder.new({ parent = run, origin = CFrame.new(0, 60, -300) })
b:dress({ count = 3, slots = { "L2", "R4", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }, "OverTurn", Rng.new(1))
return "fake P1 on L2 with OverTurn"
```
Client `execute_luau`:
```luau
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
cam.CFrame = CFrame.lookAt(Vector3.new(-18.5, 65.2, -298.5), Vector3.new(-23, 62.5, -303.85))
return "near view of L2"
```
`screen_capture` (`overturn-near`), `latest_capture.sh overturn-near`. Expected: P1's face-less head points at the window behind it while the body faces the aisle.
Server: `workspace.Run.Car.Passengers.P1:SetAttribute("Anomaly", "LongReach") return "LongReach"`; `screen_capture` (`longreach-near`), `latest_capture.sh longreach-near`. Expected: both arms hang straight in front of the cushion with gaps at elbow and wrist, hands at the floor.
Server: `workspace.Run.Car.Passengers.P1:SetAttribute("Anomaly", "Tracker") return "Tracker"`. Client: `workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(-28.5, 65.2, -298.5), Vector3.new(-23, 62.5, -303.85)) task.wait(1.5) return "left"`, `screen_capture` (`tracker-left`), `latest_capture.sh tracker-left`; then the same with `Vector3.new(-16, 65.2, -298.5)` in place of `Vector3.new(-28.5, 65.2, -298.5)` → `tracker-right`. Expected: the head faces the camera in both shots (turned left in one, right in the other); the other commuters don't move.
Tuning (stop Play, edit `src/shared/Config.luau`, push, repeat): hands above the floor → raise `LONG_REACH_STRETCH` (0.85 → 1.0); arms through the cushion → raise `LONG_REACH_FORWARD` (0.45 → 0.6); Tracker head turns too little → raise `TRACKER_MAX_YAW` (max 2.2).
`start_stop_play` (`false`); Edit: `workspace.Run:Destroy() return "removed"`.

- [ ] **Step 6: Commit**

```bash
git add src/shared/Anomalies tests/unit/anomalies.spec.luau src/shared/Config.luau
git commit -m "feat: anomalies Over-Turn, Long Reach and Tracker (client-side)" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 10: AnomalyHost and anomalies Seat Shuffle, Wrong Season and Stand Up

**Files:**
- Create: `src/server/AnomalyHost.luau`, `tests/studio/AnomalyHost.spec.luau`
- Create: `src/shared/Anomalies/SeatShuffle.luau`, `src/shared/Anomalies/WrongSeason.luau`, `src/shared/Anomalies/StandUp.luau`
- Modify: `tests/unit/anomalies.spec.luau` (the `defs` list)

**Interfaces:**
- Consumes: `CarBuilder` (Task 8), `CarSpec.freeAdjacent`, `Config.SHUFFLE_*`, `Config.STANDUP_*`.
- Produces:
  - `AnomalyHost.context(args) -> ctx` with `args = {builder, layout, fake: Model, passengers: {Model}, rng, alive: () -> boolean, fail: (string) -> (), playerRoot: () -> BasePart?, timeLeft: () -> number}`. Server ctx fields: `config, carSpec, rng, fake, passengers, layout, alive(), fail(reason), timeLeft()`, plus `fakeSlot() -> string`, `freeAdjacent() -> {string}`, `playerPosition() -> Vector3?`, `closestSlot(ids, pos?) -> string?`, `moveFakeToSlot(slotId)` (also updates `layout.slots`), `setLights(on)`, `standFake()`, `glideFake(target, step) -> boolean`.
  - `AnomalyHost.start(def, ctx) -> (() -> ())?` (pcall-protected; a crashing anomaly only warns).
  - `SeatShuffle` (behaviour, 2, `requires.needsFreeAdjacentSeat`, server), `WrongSeason` (props, 2, client), `StandUp` (attacker, 1, server; calls `ctx.fail("caught")`).

- [ ] **Step 1: Make the anomalies test expect all six**

In `tests/unit/anomalies.spec.luau`, replace
```luau
	require("../../src/shared/Anomalies/Tracker"),
}
```
with
```luau
	require("../../src/shared/Anomalies/Tracker"),
	require("../../src/shared/Anomalies/SeatShuffle"),
	require("../../src/shared/Anomalies/WrongSeason"),
	require("../../src/shared/Anomalies/StandUp"),
}
```
Run: `bash tools/test.sh anomalies`
Expected: FAIL with `could not resolve child component "SeatShuffle"`.

- [ ] **Step 2: Write the three modules**

`src/shared/Anomalies/SeatShuffle.luau`:
```luau
--!strict
-- Behaviour #11: the lights blink off for a moment; when they come back, one commuter sits one seat closer.
return {
	id = "SeatShuffle",
	name = "Seat Shuffle",
	group = "behaviour",
	difficulty = 2,
	soloOk = true,
	duoOnly = false,
	requires = { needsFreeAdjacentSeat = true },
	server = function(ctx: any)
		local cfg = ctx.config
		local delay = ctx.rng:int(cfg.SHUFFLE_MIN_DELAY, cfg.SHUFFLE_MAX_DELAY)
		task.delay(delay, function()
			if not ctx.alive() then
				return
			end
			local free = ctx.freeAdjacent()
			local target = ctx.closestSlot(free, ctx.playerPosition())
			if not target then
				return
			end
			ctx.setLights(false)
			task.wait(cfg.SHUFFLE_BLACKOUT / 2)
			if ctx.alive() then
				ctx.moveFakeToSlot(target)
			end
			task.wait(cfg.SHUFFLE_BLACKOUT / 2)
			ctx.setLights(true)
		end)
		return nil
	end,
}
```

`src/shared/Anomalies/WrongSeason.luau`:
```luau
--!strict
-- Props #14: one commuter has snow melting on their shoulders. Client-only parts welded to the UpperTorso.
-- Roblox globals are only touched inside client(), so Lune can load this file.
return {
	id = "WrongSeason",
	name = "Wrong Season",
	group = "props",
	difficulty = 2,
	soloOk = true,
	duoOnly = false,
	requires = {},
	client = function(ctx: any): (() -> ())?
		local torso = ctx.rig:FindFirstChild("UpperTorso")
		if not (torso and torso:IsA("BasePart")) then
			return nil
		end
		local folder = Instance.new("Folder")
		folder.Name = "WrongSeason"
		local function lump(offset: Vector3, size: Vector3): Part
			local p = Instance.new("Part")
			p.Name = "Snow"
			p.Material = Enum.Material.Snow
			p.Color = Color3.fromRGB(245, 248, 255)
			p.Size = size
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.Massless = true
			p.CastShadow = false
			p.CFrame = torso.CFrame * CFrame.new(offset)
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = torso
			weld.Part1 = p
			weld.Parent = p
			p.Parent = folder
			return p
		end
		local top = torso.Size.Y / 2
		local edge = math.max(torso.Size.X / 2 - 0.25, 0.3)
		for _, side in { -1, 1 } do
			local cap = lump(Vector3.new(side * edge * 0.75, top + 0.05, 0), Vector3.new(0.9, 0.22, 0.75))
			lump(Vector3.new(side * edge * 0.5, top + 0.17, 0.15), Vector3.new(0.35, 0.25, 0.3))
			lump(Vector3.new(side * edge, top - 0.05, -0.2), Vector3.new(0.3, 0.2, 0.3))
			local at = Instance.new("Attachment")
			at.Position = Vector3.new(0, -0.12, 0)
			at.Parent = cap
			local drip = Instance.new("ParticleEmitter")
			drip.Name = "Melt"
			drip.Rate = 8
			drip.Lifetime = NumberRange.new(0.5, 0.8)
			drip.Speed = NumberRange.new(0)
			drip.Acceleration = Vector3.new(0, -30, 0)
			drip.Size = NumberSequence.new(0.07)
			drip.Color = ColorSequence.new(Color3.fromRGB(205, 225, 255))
			drip.Transparency = NumberSequence.new(0.15)
			drip.SpreadAngle = Vector2.new(20, 20)
			drip.Parent = at
		end
		folder.Parent = ctx.rig
		return function()
			folder:Destroy()
		end
	end,
}
```

`src/shared/Anomalies/StandUp.luau`:
```luau
--!strict
-- Attacker #28: a commuter rises and glides toward you as the timer runs. Shoot it before it reaches you.
-- No walk animation in M1: the server slides the standing rig along the floor.
return {
	id = "StandUp",
	name = "Stand Up",
	group = "attacker",
	difficulty = 1,
	soloOk = true,
	duoOnly = false,
	requires = {},
	server = function(ctx: any)
		local cfg = ctx.config
		task.delay(cfg.STANDUP_DELAY, function()
			if not ctx.alive() then
				return
			end
			ctx.standFake()
			while ctx.alive() do
				local dt = task.wait(cfg.STANDUP_STEP)
				local target = ctx.playerPosition()
				if target and ctx.alive() and ctx.glideFake(target, cfg.STANDUP_SPEED * dt) then
					ctx.fail("caught")
					return
				end
			end
		end)
		return nil
	end,
}
```

Run: `bash tools/test.sh anomalies`
Expected: `3 passed, 0 failed` (all six load; three of them are easy).

- [ ] **Step 3: Write the failing AnomalyHost spec**

`tests/studio/AnomalyHost.spec.luau`:
```luau
-- The server ctx an anomaly gets: free neighbours, closest seat, moving the fake, standing and gliding it.
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(T)
	local t = T.new("AnomalyHost")
	local Server = ServerScriptService.Server
	local CarBuilder = require(Server.CarBuilder)
	local AnomalyHost = require(Server.AnomalyHost)
	local Rng = require(ReplicatedStorage.Shared.Rng)
	local old = workspace:FindFirstChild("_SpecCar")
	if old then
		old:Destroy()
	end
	local temp = Instance.new("Folder")
	temp.Name = "_SpecCar"
	temp.Parent = workspace
	local b = CarBuilder.new({ parent = temp, origin = CFrame.new(5000, 500, 5000) })
	local layout = { count = 3, slots = { "L1", "L3", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 2 }
	local d = b:dress(layout, "SeatShuffle", Rng.new(1))
	local fakeRoot = Instance.new("Part")
	fakeRoot.Anchored = true
	fakeRoot.Position = b:slotCFrame("L4").Position + Vector3.new(0, 1, 4) -- a "player" standing near L4
	fakeRoot.Parent = temp
	local failed = nil
	local ctx = AnomalyHost.context({
		builder = b,
		layout = layout,
		fake = d.fake,
		passengers = d.passengers,
		rng = Rng.new(2),
		alive = function()
			return true
		end,
		fail = function(reason)
			failed = reason
		end,
		playerRoot = function()
			return fakeRoot
		end,
		timeLeft = function()
			return 30
		end,
	})
	t:eq(ctx.fakeSlot(), "L3", "fake starts on L3")
	local free = ctx.freeAdjacent()
	table.sort(free)
	t:eq(table.concat(free, ","), "L2,L4", "both neighbours of L3 are free (L1 is not a neighbour)")
	t:eq(ctx.closestSlot(free, fakeRoot.Position), "L4", "closest seat to the player")
	t:eq(ctx.closestSlot({}, fakeRoot.Position), nil, "no seats, no target")
	ctx.moveFakeToSlot("L4")
	t:eq(ctx.fakeSlot(), "L4", "layout follows the move")
	t:eq(d.fake:GetAttribute("Slot"), "L4", "model follows the move")
	ctx.standFake()
	t:eq(d.fake:GetAttribute("Pose"), "Standing", "stood up")
	local reached = false
	for _ = 1, 200 do
		if ctx.glideFake(fakeRoot.Position, 0.5) then
			reached = true
			break
		end
	end
	t:ok(reached, "glides to the player")
	ctx.fail("caught")
	t:eq(failed, "caught", "fail is forwarded")
	t:eq(AnomalyHost.start({ id = "Broken", server = function()
		error("boom")
	end }, ctx), nil, "a crashing anomaly can't take the run down")
	temp:Destroy()
	return t:done()
end
```

Push, run Studio specs. Expected: `AnomalyHost.spec: FAIL ... AnomalyHost is not a valid member of Folder "ServerScriptService.Server"`.

- [ ] **Step 4: Write `src/server/AnomalyHost.luau`**

```luau
--!nonstrict
-- Builds the ctx an anomaly's server() receives and starts it. RunSession uses this for every car; the Studio checks
-- use it too, so an anomaly is tested against the same ctx it gets in a run.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local CarSpec = require(Shared.CarSpec)

local AnomalyHost = {}

-- args: { builder, layout, fake: Model, passengers: {Model}, rng, alive: () -> boolean, fail: (string) -> (),
--         playerRoot: () -> BasePart?, timeLeft: () -> number }
function AnomalyHost.context(args)
	local layout, builder, fake = args.layout, args.builder, args.fake
	local ctx = {
		config = Config,
		carSpec = CarSpec,
		rng = args.rng,
		fake = fake,
		passengers = args.passengers,
		layout = layout,
		alive = args.alive,
		fail = args.fail,
		timeLeft = args.timeLeft,
	}
	function ctx.fakeSlot(): string
		return layout.slots[layout.fakeIndex]
	end
	function ctx.freeAdjacent(): { string }
		return CarSpec.freeAdjacent(ctx.fakeSlot(), layout.slots)
	end
	function ctx.playerPosition(): Vector3?
		local root = args.playerRoot()
		return root and root.Position
	end
	-- the slot in ids nearest to pos (or the first one when pos is unknown); nil for an empty list
	function ctx.closestSlot(ids: { string }, pos: Vector3?): string?
		local best, bestDist = nil, math.huge
		for _, id in ids do
			local d = if pos then (builder:slotCFrame(id).Position - pos).Magnitude else 0
			if d < bestDist then
				best, bestDist = id, d
			end
		end
		return best
	end
	function ctx.moveFakeToSlot(slotId: string)
		builder:place(fake, slotId)
		layout.slots[layout.fakeIndex] = slotId
	end
	function ctx.setLights(on: boolean)
		builder:setLights(on)
	end
	function ctx.standFake()
		builder:stand(fake, ctx.playerPosition())
	end
	function ctx.glideFake(target: Vector3, step: number): boolean
		return builder:glide(fake, target, step, Config.STANDUP_CATCH)
	end
	return ctx
end

-- runs def.server(ctx) safely; returns its cleanup function, if any
function AnomalyHost.start(def, ctx): (() -> ())?
	if not def.server then
		return nil
	end
	local ok, res = pcall(def.server, ctx)
	if not ok then
		warn("[AnomalyHost] " .. def.id .. " server failed: " .. tostring(res))
		return nil
	end
	return if typeof(res) == "function" then res else nil
end

return AnomalyHost
```

Push, run Studio specs. Expected: `AnomalyHost.spec: ok (<n> checks)`, `Registry.spec: ok (8 checks)`, `ALL STUDIO SPECS PASS`.

- [ ] **Step 5: See Wrong Season, and run Seat Shuffle and Stand Up for real (Play)**

`start_stop_play` (`true`). Server `execute_luau` (Wrong Season):
```luau
local CarBuilder = require(game:GetService("ServerScriptService").Server.CarBuilder)
local Rng = require(game:GetService("ReplicatedStorage").Shared.Rng)
local old = workspace:FindFirstChild("Run")
if old then
	old:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
run.Parent = workspace
local b = CarBuilder.new({ parent = run, origin = CFrame.new(0, 60, -300) })
b:dress({ count = 3, slots = { "L2", "R4", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }, "WrongSeason", Rng.new(1))
return "fake P1 on L2 with WrongSeason"
```
Client: `local cam = workspace.CurrentCamera cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = CFrame.lookAt(Vector3.new(-18.5, 65.2, -298.5), Vector3.new(-23, 62.5, -303.85)) return "near"`; `screen_capture` (`wrongseason-near`), `latest_capture.sh wrongseason-near`. Expected: white snow lumps on both shoulders with drips falling.

Seat Shuffle, Server `execute_luau`:
```luau
local Server = game:GetService("ServerScriptService").Server
local Shared = game:GetService("ReplicatedStorage").Shared
local CarBuilder = require(Server.CarBuilder)
local AnomalyHost = require(Server.AnomalyHost)
local Rng = require(Shared.Rng)
local catalog = require(Shared.AnomalyRegistry)
local old = workspace:FindFirstChild("Run")
if old then
	old:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
run.Parent = workspace
local b = CarBuilder.new({ parent = run, origin = CFrame.new(0, 60, -300) })
local layout = { count = 3, slots = { "L2", "R4", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }
local d = b:dress(layout, "SeatShuffle", Rng.new(1))
local player = game:GetService("Players"):GetPlayers()[1]
player.Character:PivotTo(b:entryCFrame())
local ctx = AnomalyHost.context({
	builder = b,
	layout = layout,
	fake = d.fake,
	passengers = d.passengers,
	rng = Rng.new(4),
	alive = function()
		return true
	end,
	fail = function(reason)
		run:SetAttribute("CheckFail", reason)
	end,
	playerRoot = function()
		return player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	end,
	timeLeft = function()
		return 30
	end,
})
AnomalyHost.start(catalog:get("SeatShuffle"), ctx)
return "SeatShuffle armed; fake on " .. d.fake:GetAttribute("Slot")
```
Then two Server calls of `task.wait(9) return "waited"`, then Server:
```luau
local car = workspace.Run.Car
return "fake on " .. car.Passengers.P1:GetAttribute("Slot") .. ", lights " .. tostring(car.Lights:GetChildren()[1]:FindFirstChildOfClass("SurfaceLight").Enabled)
```
Expected: `fake on L1, lights true` (the player waits at the entry, so the neighbour toward the entry wins).

Stand Up, Server `execute_luau` (the fake sits on R4, a few seconds' glide from the entry):
```luau
local Server = game:GetService("ServerScriptService").Server
local Shared = game:GetService("ReplicatedStorage").Shared
local CarBuilder = require(Server.CarBuilder)
local AnomalyHost = require(Server.AnomalyHost)
local Rng = require(Shared.Rng)
local catalog = require(Shared.AnomalyRegistry)
local old = workspace:FindFirstChild("Run")
if old then
	old:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
run.Parent = workspace
local b = CarBuilder.new({ parent = run, origin = CFrame.new(0, 60, -300) })
local layout = { count = 3, slots = { "R4", "L2", "L7" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }
local d = b:dress(layout, "StandUp", Rng.new(1))
local player = game:GetService("Players"):GetPlayers()[1]
player.Character:PivotTo(b:entryCFrame())
local ctx = AnomalyHost.context({
	builder = b,
	layout = layout,
	fake = d.fake,
	passengers = d.passengers,
	rng = Rng.new(4),
	alive = function()
		return run:GetAttribute("CheckFail") == nil
	end,
	fail = function(reason)
		run:SetAttribute("CheckFail", reason)
	end,
	playerRoot = function()
		return player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	end,
	timeLeft = function()
		return 30
	end,
})
AnomalyHost.start(catalog:get("StandUp"), ctx)
return "StandUp armed; it stands after " .. ctx.config.STANDUP_DELAY .. " s"
```
About 7 s later, Client: `local cam = workspace.CurrentCamera cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = CFrame.lookAt(Vector3.new(-29, 65.4, -300), Vector3.new(-18, 62.5, -301.5)) return "entry view"`, `screen_capture` (`standup-glide`), `latest_capture.sh standup-glide` (the fake stands in the aisle, gliding toward the camera). About 15 s after arming, Server:
```luau
local run = workspace.Run
local p1 = run.Car.Passengers.P1
local root = game:GetService("Players"):GetPlayers()[1].Character.HumanoidRootPart
return string.format("CheckFail=%s Pose=%s distance=%.1f", tostring(run:GetAttribute("CheckFail")), tostring(p1:GetAttribute("Pose")), (p1:GetPivot().Position - root.Position).Magnitude)
```
Expected: `CheckFail=caught Pose=Standing distance=<3.5 or less>`.
`start_stop_play` (`false`); Edit: `workspace.Run:Destroy() return "removed"`.

- [ ] **Step 6: Commit**

```bash
git add src/server/AnomalyHost.luau tests/studio/AnomalyHost.spec.luau src/shared/Anomalies tests/unit/anomalies.spec.luau
git commit -m "feat: anomaly host ctx and anomalies Seat Shuffle, Wrong Season, Stand Up" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 11: Client effects and placeholder sounds

**Files:**
- Create: `tools/assets/upload_audio.py`, `src/client/Fx.luau`
- Modify: `src/client/Main.client.luau` (replace), `src/shared/Config.luau` (`SOUNDS`), `tests/unit/config.spec.luau`, `assets/manifest.json`

**Interfaces:**
- Consumes: `Config.SOUNDS`, `Config.SOUND_VOLUME`, `Config.REVEAL_TIME`.
- Produces: `Fx.init()`, `Fx.play(key)`, `Fx.fade(alpha, seconds)`, `Fx.flash(intensity)`, `Fx.shake(seconds, magnitude)`, `Fx.warning()`, `Fx.message(text, seconds)`, `Fx.shatter(model?, cframe, size)`, `Fx.reveal(model?)`, `Fx.handle(kind, ...)`. Remote protocol on `ReplicatedStorage.Remotes.Fx` (server → client): `("fade", alpha, seconds)`, `("warning")`, `("shatter", model, cframe, size)`, `("reveal", model)`, `("message", text, seconds)`, `("sound", key)`. Sound keys: `gunshot`, `warning`, `reveal`, `shatter`, `chime`.

- [ ] **Step 1: Write the failing sound-id test**

In `tests/unit/config.spec.luau`, insert above the final `T.finish()`:
```luau
T.test("every placeholder sound has an uploaded id", function()
	for key, id in Config.SOUNDS do
		T.ok(string.match(id, "^rbxassetid://%d+$") ~= nil, "SOUNDS." .. key .. " = " .. id)
	end
end)

```
Run: `bash tools/test.sh config`
Expected: FAIL with `SOUNDS.<key> = ` (empty ids).

- [ ] **Step 2: Generate the five sounds with ForgeGUI**

Five `mcp__cb546e94-0505-4d73-be5a-74db247c1789__generation_sound_effect` calls with `delivery: {"mode": "direct"}`, `count: 1`:

| request_id | audio_category | duration_seconds | prompt |
|---|---|---|---|
| `pl-m1-sfx-gunshot-1` | combat | 1.5 | A single close-range pistol shot fired inside a small steel metro carriage at night: a sharp dry crack, a short metallic ring and a quick tight echo off the windows. No music, no voices. |
| `pl-m1-sfx-warning-1` | notification | 2.5 | A tense two-tone electronic warning chime from a metro train's ceiling speaker, low and slightly detuned, played twice, with a faint distorted electrical hum underneath. Unsettling, not cheerful. No voices. |
| `pl-m1-sfx-reveal-1` | combat | 2.5 | A sudden horror jump-scare sting: a ceramic crack, then a sharp violin screech over a deep impact boom, fading into a low drone. Very loud attack, short tail. No voices. |
| `pl-m1-sfx-shatter-1` | combat | 2 | A glazed porcelain mannequin shattering: a bright ceramic crack, then many shards scattering and tinkling across a rubber train floor. No voices. |
| `pl-m1-sfx-chime-1` | notification | 2.5 | A soft clean two-note metro door chime followed by the pneumatic hiss of a sliding door opening, recorded inside a modern train car. No voices. |

Poll each job until complete and note each MP3 URL.

- [ ] **Step 3: Write the uploader and upload the sounds**

`tools/assets/upload_audio.py`:
```python
"""Download ForgeGUI sound effects and upload each as a Roblox Audio asset with TJ's Open Cloud key (make-map uploader).

usage: python -I tools/assets/upload_audio.py <name>=<mp3 url> [<name>=<mp3 url> ...]
Prints one JSON line per sound: {name, assetId}. New Audio needs about 3 minutes of moderation before it plays.
"""
import json
import sys
import urllib.request
from pathlib import Path

PACK = Path(r"C:/Vaults/_test/fwjelaa/skills/make-map")
sys.path.insert(0, str(PACK / "kit" / "tools"))
import keyfile  # noqa: E402
import upload  # noqa: E402
import run as mm_run  # noqa: E402

WORK = Path(__file__).resolve().parents[2] / "assets" / "work"


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: upload_audio.py <name>=<mp3 url> [...]")
    WORK.mkdir(parents=True, exist_ok=True)
    key = keyfile.find_key()
    if not key:
        raise SystemExit("no Open Cloud key")
    uid = mm_run.introspect(key)["authorizedUserId"]
    for arg in sys.argv[1:]:
        name, url = arg.split("=", 1)
        path = WORK / f"{name}.mp3"
        urllib.request.urlretrieve(url, path)
        aid = upload.upload_file(path, "Audio", f"{name} (ForgeGUI, Porcelain Line)", key, uid)
        print(json.dumps({"name": name, "assetId": aid}))


if __name__ == "__main__":
    main()
```

```bash
python -I tools/assets/upload_audio.py gunshot="<url>" warning="<url>" reveal="<url>" shatter="<url>" chime="<url>"
```
Expected: five lines like `{"name": "gunshot", "assetId": "rbxassetid://<id>"}`. (No unit test: this script is a thin wrapper over the proven make-map uploader, like `upload_images.py`.) If the upload is refused (403), stop and ask TJ to add Audio write permission to the Open Cloud key.

- [ ] **Step 4: Put the ids in Config and make the test pass**

In `src/shared/Config.luau`, replace
```luau
	SOUNDS = { gunshot = "", warning = "", reveal = "", shatter = "", chime = "" },
```
with the five ids from Step 3:
```luau
	SOUNDS = {
		gunshot = "rbxassetid://<gunshot id>",
		warning = "rbxassetid://<warning id>",
		reveal = "rbxassetid://<reveal id>",
		shatter = "rbxassetid://<shatter id>",
		chime = "rbxassetid://<chime id>",
	},
```
Run: `bash tools/test.sh config`
Expected: `5 passed, 0 failed`.
Add to `assets/manifest.json` a top-level `"audio"` object: `{"gunshot": {"assetId": "rbxassetid://<id>", "forgeJob": "<job id>"}, ...}` for all five, then run `python -I -c "import json; json.load(open('assets/manifest.json')); print('manifest ok')"`.

- [ ] **Step 5: Write `src/client/Fx.luau` and replace the client entry point**

`src/client/Fx.luau`:
```luau
--!nonstrict
-- Client effects: fade, flash, camera shake, the warning pulse, the porcelain shatter, the reveal lock-on, messages
-- and the placeholder sounds (Audio API: AudioPlayer -> Wire -> AudioDeviceOutput). Server effects arrive on
-- Remotes.Fx and go through Fx.handle; GunClient calls Fx.play directly. Everything builds itself on first use.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))

local Fx = {}
local gui, black, white, red, msg
local sounds = {}

local function frame(name: string, color: Color3, z: number): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.Size = UDim2.fromScale(1, 1)
	f.BackgroundColor3 = color
	f.BackgroundTransparency = 1
	f.BorderSizePixel = 0
	f.ZIndex = z
	f.Parent = gui
	return f
end

local function ensure()
	if gui then
		return
	end
	gui = Instance.new("ScreenGui")
	gui.Name = "Fx"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 100
	red = frame("Warning", Color3.fromRGB(170, 0, 0), 1)
	white = frame("Flash", Color3.new(1, 1, 1), 2)
	black = frame("Fade", Color3.new(0, 0, 0), 3)
	msg = Instance.new("TextLabel")
	msg.Name = "Message"
	msg.AnchorPoint = Vector2.new(0.5, 0.5)
	msg.Position = UDim2.fromScale(0.5, 0.4)
	msg.Size = UDim2.new(0.8, 0, 0, 60)
	msg.BackgroundTransparency = 1
	msg.TextColor3 = Color3.new(1, 1, 1)
	msg.TextStrokeTransparency = 0.3
	msg.TextSize = 34
	msg.FontFace = Font.fromEnum(Enum.Font.GothamBold)
	msg.Visible = false
	msg.ZIndex = 4
	msg.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	local output = Instance.new("AudioDeviceOutput")
	output.Name = "FxOutput"
	output.Parent = SoundService
	for key, id in Config.SOUNDS do
		if id ~= "" then
			local p = Instance.new("AudioPlayer")
			p.Name = "Fx_" .. key
			p.Asset = id
			p.Volume = Config.SOUND_VOLUME[key] or 1
			p.Parent = SoundService
			local wire = Instance.new("Wire")
			wire.SourceInstance = p
			wire.TargetInstance = output
			wire.Parent = p
			sounds[key] = p
		end
	end
end

function Fx.init()
	ensure()
end

function Fx.play(key: string)
	ensure()
	local p = sounds[key]
	if p then
		p.TimePosition = 0
		p:Play()
	end
end

function Fx.fade(alpha: number, seconds: number)
	ensure()
	TweenService:Create(black, TweenInfo.new(seconds), { BackgroundTransparency = 1 - alpha }):Play()
end

function Fx.flash(intensity: number)
	ensure()
	white.BackgroundTransparency = 1 - intensity
	TweenService:Create(white, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
end

function Fx.shake(seconds: number, magnitude: number)
	local name = "PorcelainShake"
	local t0 = os.clock()
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 3, function()
		local t = os.clock() - t0
		if t >= seconds then
			RunService:UnbindFromRenderStep(name)
			return
		end
		local m = magnitude * (1 - t / seconds)
		local cam = workspace.CurrentCamera
		cam.CFrame = cam.CFrame * CFrame.Angles(math.noise(t * 25, 1) * m, math.noise(t * 25, 2) * m, 0)
	end)
end

function Fx.warning()
	ensure()
	Fx.play("warning")
	task.spawn(function()
		for _ = 1, 3 do
			red.BackgroundTransparency = 0.8
			TweenService:Create(red, TweenInfo.new(0.45), { BackgroundTransparency = 1 }):Play()
			task.wait(0.5)
		end
	end)
end

function Fx.message(text: string, seconds: number)
	ensure()
	msg.Text = text
	msg.Visible = true
	task.delay(seconds, function()
		if msg.Text == text then
			msg.Visible = false
		end
	end)
end

function Fx.shatter(model: Model?, cframe: CFrame, size: Vector3)
	if model then
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				d.LocalTransparencyModifier = 1
			end
		end
	end
	Fx.play("shatter")
	for _ = 1, 18 do
		local s = Instance.new("WedgePart")
		s.Name = "Shard"
		s.Size = Vector3.new(math.random(2, 6) / 10, math.random(2, 6) / 10, math.random(1, 3) / 10)
		s.Color = Color3.fromRGB(240, 240, 236)
		s.Material = Enum.Material.SmoothPlastic
		s.Reflectance = 0.15
		local offset = Vector3.new((math.random() - 0.5) * size.X, (math.random() - 0.5) * size.Y, (math.random() - 0.5) * size.Z)
		s.CFrame = cframe * CFrame.new(offset) * CFrame.Angles(math.random() * 6.28, math.random() * 6.28, 0)
		s.CanQuery = false
		s.CanTouch = false
		local out = if offset.Magnitude > 0.01 then offset.Unit else Vector3.yAxis
		s.AssemblyLinearVelocity = cframe:VectorToWorldSpace(out) * math.random(6, 14) + Vector3.new(0, math.random(4, 10), 0)
		s.Parent = workspace
		Debris:AddItem(s, 2.5)
	end
end

function Fx.reveal(model: Model?)
	Fx.play("reveal")
	Fx.flash(0.8)
	Fx.shake(0.6, 0.35)
	local name = "PorcelainReveal"
	local t0 = os.clock()
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
		local head = model and model.Parent and model:FindFirstChild("Head")
		if os.clock() - t0 > Config.REVEAL_TIME or not head then
			RunService:UnbindFromRenderStep(name)
			return
		end
		local cam = workspace.CurrentCamera
		cam.CFrame = CFrame.lookAt(cam.CFrame.Position, head.Position)
	end)
end

-- Remotes.Fx: ("fade", alpha, seconds) | ("warning") | ("shatter", model, cframe, size) | ("reveal", model)
--             | ("message", text, seconds) | ("sound", key)
function Fx.handle(kind: string, ...)
	if kind == "fade" then
		Fx.fade(...)
	elseif kind == "warning" then
		Fx.warning()
	elseif kind == "shatter" then
		Fx.shatter(...)
	elseif kind == "reveal" then
		Fx.reveal(...)
	elseif kind == "message" then
		Fx.message(...)
	elseif kind == "sound" then
		Fx.play(...)
	end
end

return Fx
```

`src/client/Main.client.luau` (replaces the Task 7 version):
```luau
-- Client entry point: effects from the server (Remotes.Fx) and the commuter visuals.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Client = script.Parent
local Fx = require(Client:WaitForChild("Fx"))
local PassengerVisuals = require(Client:WaitForChild("PassengerVisuals"))

Fx.init()
task.spawn(function()
	ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Fx").OnClientEvent:Connect(Fx.handle)
end)
PassengerVisuals.start()
```

Run `bash tools/test.sh`, push, run Studio specs (`compile: all ok`, `ALL STUDIO SPECS PASS`).

- [ ] **Step 6: Check the effects and that the sounds are ready (Play)**

New Audio needs about 3 minutes of moderation after upload. `start_stop_play` (`true`). Client `execute_luau`:
```luau
local Fx = require(game:GetService("Players").LocalPlayer.PlayerScripts.Client.Fx)
Fx.message("FX CHECK", 4)
Fx.warning()
task.wait(1)
local out = {}
for _, p in game:GetService("SoundService"):GetChildren() do
	if p:IsA("AudioPlayer") then
		table.insert(out, p.Name .. " ready=" .. tostring(p.IsReady))
	end
end
table.sort(out)
return table.concat(out, ", ")
```
`screen_capture` (`fx-check`), `latest_capture.sh fx-check`. Expected: every `Fx_<key> ready=true` (if any is false, wait a minute and run it again); the capture shows "FX CHECK" and a red pulse. Then Client: `local Fx = require(game:GetService("Players").LocalPlayer.PlayerScripts.Client.Fx) Fx.play("gunshot") task.wait(0.1) return tostring(game:GetService("SoundService"):FindFirstChild("Fx_gunshot").IsPlaying)` → `true`.
`start_stop_play` (`false`).

- [ ] **Step 7: Commit**

```bash
git add tools/assets/upload_audio.py src/client/Fx.luau src/client/Main.client.luau src/shared/Config.luau tests/unit/config.spec.luau assets/manifest.json
git commit -m "feat: client effects (fade, flash, shake, warning, shatter, reveal) and placeholder sounds" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 12: The gun (server-validated)

**Files:**
- Create: `src/shared/ShotRules.luau`, `tests/unit/shotrules.spec.luau`
- Create: `src/server/GunServer.luau`, `tests/studio/Gun.spec.luau`
- Create: `src/client/GunClient.client.luau`
- Modify (only if Step 7 needs it): `src/shared/Config.luau` (`VIEWMODEL_ROTATION`)

**Interfaces:**
- Consumes: `CarBuilder` (Task 8), `Fx.play` (Task 11), `Config.SHOT_*`, `Config.FIRE_COOLDOWN`, `Config.VIEWMODEL_*`, `Config.FOV_*`, `ReplicatedStorage.Assets.pistol` (Task 5).
- Produces:
  - `ShotRules.validate(origin, direction, head, lastFireAt: number?, now: number, config) -> (boolean, string)` (reasons `"bad vector"`, `"direction not unit"`, `"origin too far from head"`, `"cooldown"`, `"ok"`).
  - `GunServer.resolve(car, fake?, origin, direction, range) -> (hitFake: boolean, Instance?, Vector3?)`; `GunServer.attach({remote, getSession: (Player) -> session?, getCar: () -> Model}) -> RBXScriptConnection`. The session must provide `:currentFake() -> Model?` and `:onShot(hitFake: boolean) -> string`.
  - Remote `ReplicatedStorage.Remotes.Fire` (client → server): `FireServer(origin: Vector3, direction: Vector3)`.
  - Player attribute `Bullets` (server-set, 0 or 1) drives the HUD. Player attribute `ForceTouchUi = true` shows the phone buttons on PC (Studio screenshots). Studio-only `PlayerScripts.Client.GunDebugFire` (BindableEvent) fires through the real client path.

- [ ] **Step 1: Write the failing ShotRules test (Review Focus 2: fire spam)**

`tests/unit/shotrules.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local ShotRules = require("../../src/shared/ShotRules")

local function v(x: number, y: number, z: number)
	return { X = x, Y = y, Z = z }
end

local HEAD = v(0, 5, 0)
local FWD = v(1, 0, 0)

T.test("a normal shot from the head passes", function()
	local ok, why = ShotRules.validate(v(0.3, 5.1, 0), FWD, HEAD, nil, 10, Config)
	T.ok(ok, why)
end)

T.test("NaN, huge and missing vectors are rejected", function()
	local nan = 0 / 0
	T.ok(not ShotRules.validate(v(nan, 5, 0), FWD, HEAD, nil, 10, Config), "NaN origin")
	T.ok(not ShotRules.validate(v(0, 5, 0), v(1, nan, 0), HEAD, nil, 10, Config), "NaN direction")
	T.ok(not ShotRules.validate(v(1e9, 5, 0), FWD, HEAD, nil, 10, Config), "huge origin")
	T.ok(not ShotRules.validate(nil, FWD, HEAD, nil, 10, Config), "nil origin")
	T.ok(not ShotRules.validate(v(0, 5, 0), { X = "1", Y = 0, Z = 0 }, HEAD, nil, 10, Config), "string component")
end)

T.test("direction must be a unit vector", function()
	T.ok(not ShotRules.validate(v(0, 5, 0), v(0, 0, 0), HEAD, nil, 10, Config), "zero")
	T.ok(not ShotRules.validate(v(0, 5, 0), v(50, 0, 0), HEAD, nil, 10, Config), "long")
end)

T.test("origin must be within 4 studs of the server's head", function()
	T.ok(ShotRules.validate(v(3.9, 5, 0), FWD, HEAD, nil, 10, Config), "3.9 studs")
	local ok, why = ShotRules.validate(v(4.1, 5, 0), FWD, HEAD, nil, 10, Config)
	T.ok(not ok, "4.1 studs")
	T.eq(why, "origin too far from head", "reason")
end)

T.test("Review Focus: fire spam inside the cooldown is rejected", function()
	local ok, why = ShotRules.validate(v(0, 5, 0), FWD, HEAD, 9.9, 10, Config)
	T.ok(not ok, "0.1 s after the last shot")
	T.eq(why, "cooldown", "reason")
	T.ok(ShotRules.validate(v(0, 5, 0), FWD, HEAD, 9.7, 10, Config), "0.3 s later is fine")
end)

T.finish()
```

Run: `bash tools/test.sh shotrules`
Expected: FAIL with `could not resolve child component "ShotRules"`.

- [ ] **Step 2: Write `src/shared/ShotRules.luau`**

```luau
--!strict
-- Checks a fire request before the server raycasts it. Vectors only need numeric X/Y/Z fields, so the server passes
-- Vector3 and Lune passes plain tables.
local ShotRules = {}

local LIMIT = 1e6

local function finite(n: any): boolean
	return type(n) == "number" and n == n and n > -LIMIT and n < LIMIT
end

local function vec(v: any): boolean
	return v ~= nil and finite(v.X) and finite(v.Y) and finite(v.Z)
end

function ShotRules.validate(origin: any, direction: any, head: any, lastFireAt: number?, now: number, config: any): (boolean, string)
	if not (vec(origin) and vec(direction) and vec(head)) then
		return false, "bad vector"
	end
	local m = math.sqrt(direction.X ^ 2 + direction.Y ^ 2 + direction.Z ^ 2)
	if m < 0.9 or m > 1.1 then
		return false, "direction not unit"
	end
	local dx, dy, dz = origin.X - head.X, origin.Y - head.Y, origin.Z - head.Z
	if math.sqrt(dx * dx + dy * dy + dz * dz) > config.SHOT_MAX_ORIGIN_OFFSET then
		return false, "origin too far from head"
	end
	if lastFireAt ~= nil and now - lastFireAt < config.FIRE_COOLDOWN then
		return false, "cooldown"
	end
	return true, "ok"
end

return ShotRules
```

Run: `bash tools/test.sh shotrules`
Expected: `5 passed, 0 failed`.

- [ ] **Step 3: Write the failing Gun spec**

`tests/studio/Gun.spec.luau`:
```luau
-- GunServer.resolve against a dressed car (Edit-mode raycasts): only a ray whose first hit is the fake counts.
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

return function(T)
	local t = T.new("Gun")
	local Server = ServerScriptService.Server
	local CarBuilder = require(Server.CarBuilder)
	local GunServer = require(Server.GunServer)
	local Rng = require(ReplicatedStorage.Shared.Rng)
	local old = workspace:FindFirstChild("_SpecCar")
	if old then
		old:Destroy()
	end
	local temp = Instance.new("Folder")
	temp.Name = "_SpecCar"
	temp.Parent = workspace
	local origin = CFrame.new(5000, 500, 5000)
	local b = CarBuilder.new({ parent = temp, origin = origin })
	local layout = { count = 3, slots = { "L2", "L5", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 2 }
	local d = b:dress(layout, "OverTurn", Rng.new(3))

	-- stand in the aisle opposite a commuter at head height and fire at its hitbox
	local function shotAt(target: Model): (Vector3, Vector3)
		local aim = target.HitboxSeated.Position
		local eye = Vector3.new(aim.X, b:floorY() + 5.6, origin.Position.Z + 1.5)
		return eye, (aim - eye).Unit
	end
	local eye, dir = shotAt(d.fake)
	local hit, inst = GunServer.resolve(b.car, d.fake, eye, dir, 200)
	t:eq(hit, true, "a shot at the fake hits it")
	t:ok(inst and inst:IsDescendantOf(d.fake), "first hit is the fake's hitbox")

	eye, dir = shotAt(d.passengers[1])
	t:eq((GunServer.resolve(b.car, d.fake, eye, dir, 200)), false, "a shot at a real commuter is a miss")

	t:eq((GunServer.resolve(b.car, d.fake, eye, Vector3.new(0, 1, 0), 200)), false, "a shot at the ceiling is a miss")
	t:eq((GunServer.resolve(b.car, d.fake, eye + Vector3.new(0, 500, 0), Vector3.new(0, 1, 0), 200)), false, "a shot into nothing is a miss")
	local fakeEye, fakeDir = shotAt(d.fake)
	t:eq((GunServer.resolve(b.car, nil, fakeEye, fakeDir, 200)), false, "no fake registered: never a hit")
	temp:Destroy()
	return t:done()
end
```

Push, run Studio specs. Expected: `Gun.spec: FAIL ... GunServer is not a valid member of Folder "ServerScriptService.Server"`.

- [ ] **Step 4: Write `src/server/GunServer.luau`**

```luau
--!nonstrict
-- Server authority on shots: the client only says "I fired from here, in this direction". The server checks the
-- request (ShotRules), raycasts it against the car and the commuters' hitboxes itself, and hands the result to the
-- run. The first thing the ray hits decides: part of the fake = a hit, anything else (or nothing) = a miss.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local ShotRules = require(Shared.ShotRules)

local GunServer = {}

-- returns hitFake, the instance hit (or nil), the hit position (or nil)
function GunServer.resolve(car: Model, fake: Model?, origin: Vector3, direction: Vector3, range: number): (boolean, Instance?, Vector3?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { car }
	local hit = workspace:Raycast(origin, direction.Unit * range, params)
	if not hit then
		return false, nil, nil
	end
	return fake ~= nil and hit.Instance:IsDescendantOf(fake), hit.Instance, hit.Position
end

-- opts: { remote: RemoteEvent, getSession: (Player) -> session?, getCar: () -> Model }
-- session must offer :currentFake() -> Model? and :onShot(hitFake: boolean) -> string
function GunServer.attach(opts): RBXScriptConnection
	local lastFire: { [Player]: number } = {}
	Players.PlayerRemoving:Connect(function(player)
		lastFire[player] = nil
	end)
	return opts.remote.OnServerEvent:Connect(function(player: Player, origin: any, direction: any)
		if typeof(origin) ~= "Vector3" or typeof(direction) ~= "Vector3" then
			return
		end
		local session = opts.getSession(player)
		local char = player.Character
		local head = char and char:FindFirstChild("Head")
		if not (session and head and head:IsA("BasePart")) then
			return
		end
		local now = time()
		if not ShotRules.validate(origin, direction, head.Position, lastFire[player], now, Config) then
			return
		end
		lastFire[player] = now
		local hitFake = GunServer.resolve(opts.getCar(), session:currentFake(), origin, direction, Config.SHOT_RANGE)
		session:onShot(hitFake)
	end)
end

return GunServer
```

Push, run Studio specs. Expected: `Gun.spec: ok (6 checks)` and `ALL STUDIO SPECS PASS`.

- [ ] **Step 5: Write `src/client/GunClient.client.luau`**

```luau
--!nonstrict
-- First-person pistol: one bullet per car (the server sets the player's "Bullets" attribute), hip fire and aim down
-- sights, FIRE/AIM buttons on touch screens, a crosshair and a clear "NO BULLET" state. The client only sends
-- "fired from here, this way"; the server decides what was hit.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local TweenService = game:GetService("TweenService")
local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"))
local Fx = require((script.Parent :: Instance):WaitForChild("Fx"))

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local fireRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Fire")
local COOLDOWN = 0.3
local lastFire = 0
local aiming = false
local recoil = 0

local function v3(t): Vector3
	return Vector3.new(t.x, t.y, t.z)
end

-- HUD -----------------------------------------------------------------------------------------------------------
local hud = Instance.new("ScreenGui")
hud.Name = "GunHud"
hud.ResetOnSpawn = false
hud.IgnoreGuiInset = true
hud.DisplayOrder = 10
local dot = Instance.new("Frame")
dot.Name = "Crosshair"
dot.AnchorPoint = Vector2.new(0.5, 0.5)
dot.Position = UDim2.fromScale(0.5, 0.5)
dot.Size = UDim2.fromOffset(6, 6)
dot.BackgroundColor3 = Color3.new(1, 1, 1)
dot.Parent = hud
local dotCorner = Instance.new("UICorner")
dotCorner.CornerRadius = UDim.new(1, 0)
dotCorner.Parent = dot
local stroke = Instance.new("UIStroke")
stroke.Thickness = 1
stroke.Color = Color3.new(0, 0, 0)
stroke.Transparency = 0.3
stroke.Parent = dot
local ammo = Instance.new("TextLabel")
ammo.Name = "Ammo"
ammo.AnchorPoint = Vector2.new(0.5, 1)
ammo.Position = UDim2.new(0.5, 0, 1, -20)
ammo.Size = UDim2.fromOffset(240, 40)
ammo.BackgroundTransparency = 1
ammo.TextSize = 26
ammo.FontFace = Font.fromEnum(Enum.Font.GothamBold)
ammo.TextStrokeTransparency = 0.4
ammo.Parent = hud

local function refreshAmmo()
	local loaded = (player:GetAttribute("Bullets") or 0) > 0
	ammo.Text = if loaded then "1 BULLET" else "NO BULLET"
	ammo.TextColor3 = if loaded then Color3.new(1, 1, 1) else Color3.fromRGB(255, 80, 70)
end
player:GetAttributeChangedSignal("Bullets"):Connect(refreshAmmo)
refreshAmmo()

-- viewmodel -----------------------------------------------------------------------------------------------------
local viewmodel, centre, align, flash
local current = v3(Config.VIEWMODEL_HIP)
local template = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("pistol", 10)
if template then
	viewmodel = template:Clone()
	viewmodel.Name = "Viewmodel"
	local biggest
	for _, d in viewmodel:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = false
			if not biggest or d.Size.Magnitude > biggest.Size.Magnitude then
				biggest = d
			end
		end
	end
	local boxCF, size = viewmodel:GetBoundingBox()
	centre = viewmodel:GetPivot():ToObjectSpace(boxCF)
	-- the longest axis is the barrel: turn it onto the camera's -Z, then apply Config.VIEWMODEL_ROTATION
	if size.X >= size.Y and size.X >= size.Z then
		align = CFrame.Angles(0, math.rad(90), 0)
	elseif size.Y >= size.Z then
		align = CFrame.Angles(math.rad(90), 0, 0)
	else
		align = CFrame.identity
	end
	local r = Config.VIEWMODEL_ROTATION
	align = CFrame.Angles(math.rad(r.x), math.rad(r.y), math.rad(r.z)) * align
	flash = Instance.new("PointLight")
	flash.Brightness = 6
	flash.Range = 10
	flash.Color = Color3.fromRGB(255, 200, 120)
	flash.Enabled = false
	flash.Parent = biggest
	viewmodel.Parent = camera
	RunService:BindToRenderStep("PorcelainViewmodel", Enum.RenderPriority.Camera.Value + 1, function(dt)
		recoil = math.max(0, recoil - dt * 6)
		local want = v3(if aiming then Config.VIEWMODEL_ADS else Config.VIEWMODEL_HIP)
		current = current:Lerp(want, 1 - math.exp(-14 * dt))
		local kick = CFrame.new(0, 0, recoil * 0.25) * CFrame.Angles(recoil * 0.35, 0, 0)
		viewmodel:PivotTo(camera.CFrame * CFrame.new(current) * kick * align * centre:Inverse())
	end)
else
	warn("[GunClient] ReplicatedStorage.Assets.pistol is missing: no viewmodel")
end

-- actions -------------------------------------------------------------------------------------------------------
local function setAim(on: boolean)
	aiming = on
	TweenService:Create(camera, TweenInfo.new(0.15), { FieldOfView = if on then Config.FOV_ADS else Config.FOV_HIP }):Play()
end

local function fire()
	local now = os.clock()
	if now - lastFire < COOLDOWN then
		return
	end
	lastFire = now
	if (player:GetAttribute("Bullets") or 0) < 1 then
		ammo.TextSize = 32
		TweenService:Create(ammo, TweenInfo.new(0.3), { TextSize = 26 }):Play()
		return
	end
	local vp = camera.ViewportSize
	local ray = camera:ViewportPointToRay(vp.X / 2, vp.Y / 2)
	fireRemote:FireServer(ray.Origin, ray.Direction)
	Fx.play("gunshot")
	recoil = 1
	if flash then
		flash.Enabled = true
		task.delay(0.05, function()
			flash.Enabled = false
		end)
	end
end

ContextActionService:BindAction("PorcelainFire", function(_, state)
	if state == Enum.UserInputState.Begin then
		fire()
	end
	return Enum.ContextActionResult.Pass
end, false, Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2)
ContextActionService:BindAction("PorcelainAim", function(_, state)
	if state == Enum.UserInputState.Begin then
		setAim(true)
	elseif state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
		setAim(false)
	end
	return Enum.ContextActionResult.Pass
end, false, Enum.UserInputType.MouseButton2, Enum.KeyCode.ButtonL2)

-- touch buttons (also shown in Studio when the player has the ForceTouchUi attribute, for phone screenshots)
local function touchButton(name: string, text: string, size: number, pos: UDim2): TextButton
	local b = Instance.new("TextButton")
	b.Name = name
	b.Text = text
	b.Size = UDim2.fromOffset(size, size)
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = pos
	b.BackgroundColor3 = Color3.fromRGB(20, 20, 22)
	b.BackgroundTransparency = 0.35
	b.TextColor3 = Color3.new(1, 1, 1)
	b.TextSize = 20
	b.FontFace = Font.fromEnum(Enum.Font.GothamBold)
	b.Visible = false
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(1, 0)
	corner.Parent = b
	b.Parent = hud
	return b
end
local fireButton = touchButton("Fire", "FIRE", 96, UDim2.new(1, -110, 1, -210))
local aimButton = touchButton("Aim", "AIM", 72, UDim2.new(1, -215, 1, -140))
fireButton.Activated:Connect(fire)
aimButton.Activated:Connect(function()
	setAim(not aiming)
end)
local function refreshTouch()
	local show = UserInputService.TouchEnabled or player:GetAttribute("ForceTouchUi") == true
	fireButton.Visible = show
	aimButton.Visible = show
end
player:GetAttributeChangedSignal("ForceTouchUi"):Connect(refreshTouch)
refreshTouch()

hud.Parent = player:WaitForChild("PlayerGui")

-- Studio-only hook so the end-to-end check can fire through the real client path
if RunService:IsStudio() then
	local hook = Instance.new("BindableEvent")
	hook.Name = "GunDebugFire"
	hook.Event:Connect(function()
		lastFire = 0
		fire()
	end)
	hook.Parent = script.Parent
end
```

Run `bash tools/test.sh`, push, run Studio specs (`compile: all ok`).

- [ ] **Step 6: Fire through the real client path against a stub run (Play)**

`start_stop_play` (`true`). Server `execute_luau`:
```luau
local RS = game:GetService("ReplicatedStorage")
local Server = game:GetService("ServerScriptService").Server
local CarBuilder = require(Server.CarBuilder)
local GunServer = require(Server.GunServer)
local Rng = require(RS.Shared.Rng)
local oldRemotes = RS:FindFirstChild("Remotes")
if oldRemotes then
	oldRemotes:Destroy()
end
local remotes = Instance.new("Folder")
remotes.Name = "Remotes"
local fire = Instance.new("RemoteEvent")
fire.Name = "Fire"
fire.Parent = remotes
local fx = Instance.new("RemoteEvent")
fx.Name = "Fx"
fx.Parent = remotes
remotes.Parent = RS
local oldRun = workspace:FindFirstChild("Run")
if oldRun then
	oldRun:Destroy()
end
local run = Instance.new("Folder")
run.Name = "Run"
run.Parent = workspace
local b = CarBuilder.new({ parent = run, origin = CFrame.new(0, 60, -300) })
local d = b:dress({ count = 3, slots = { "L2", "R4", "R8" }, outfits = { "A", "B", "C" }, fakeIndex = 1 }, "OverTurn", Rng.new(1))
game:GetService("Players"):GetPlayers()[1]:SetAttribute("Bullets", 1)
local shots = {}
local stub = {}
function stub:currentFake()
	return d.fake
end
function stub:onShot(hit)
	table.insert(shots, tostring(hit))
	run:SetAttribute("Shots", table.concat(shots, ","))
	return "ok"
end
GunServer.attach({ remote = fire, getSession = function()
	return stub
end, getCar = function()
	return b.car
end })
return "gun stub ready"
```
Client `execute_luau` (aims at P1, the fake, then spams a second shot 50 ms later):
```luau
local player = game:GetService("Players").LocalPlayer
local car = workspace:WaitForChild("Run"):WaitForChild("Car")
local function aimAt(name: string)
	local box = car.Passengers:WaitForChild(name).HitboxSeated
	local o = car:GetPivot()
	local lp = o:PointToObjectSpace(box.Position)
	local stand = (o * CFrame.new(lp.X, 3.2, if lp.Z > 0 then -2 else 2)).Position
	player.Character:PivotTo(CFrame.lookAt(stand, Vector3.new(box.Position.X, stand.Y, box.Position.Z)))
	task.wait(0.6)
	local cam = workspace.CurrentCamera
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = CFrame.lookAt(player.Character.Head.Position, box.Position)
	task.wait(0.1)
end
local hook = player.PlayerScripts.Client.GunDebugFire
aimAt("P1")
hook:Fire()
task.wait(0.05)
hook:Fire()
task.wait(0.8)
aimAt("P2")
hook:Fire()
task.wait(0.8)
return "shots: " .. tostring(workspace.Run:GetAttribute("Shots"))
```
Expected: `shots: true,false` (the fake hit, the 50 ms spam dropped by the server cooldown, then the real commuter a miss).

- [ ] **Step 7: Look at the pistol and the HUD**

Client: `local cam = workspace.CurrentCamera cam.CameraType = Enum.CameraType.Custom game:GetService("Players").LocalPlayer:SetAttribute("ForceTouchUi", true) task.wait(0.5) return "first person"`; `screen_capture` (`gun-hud`), `latest_capture.sh gun-hud`. Expected: the pistol low on the right with the barrel pointing into the screen, a small white dot in the centre, `1 BULLET` at the bottom centre, round FIRE and AIM buttons at the bottom right.
If the barrel points at the camera set `VIEWMODEL_ROTATION = { x = 0, y = 180, z = 0 }`; if it lies sideways use `y = 90` or `y = -90`; if it is upside down use `z = 180` (in `src/shared/Config.luau`). Stop Play, push, repeat.
`start_stop_play` (`false`); Edit: `workspace.Run:Destroy() game:GetService("ReplicatedStorage").Remotes:Destroy() return "removed"`.

- [ ] **Step 8: Commit**

```bash
git add src/shared/ShotRules.luau tests/unit/shotrules.spec.luau src/server/GunServer.luau tests/studio/Gun.spec.luau src/client/GunClient.client.luau src/shared/Config.luau
git commit -m "feat: server-validated one-bullet pistol with viewmodel, HUD and phone buttons" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 13: The run: RunSession, Reveal and RunManager

**Files:**
- Create: `src/server/Reveal.luau`, `src/server/RunSession.luau`, `src/server/RunManager.server.luau`

**Interfaces:**
- Consumes: everything above: `Config`, `CarSpec`, `CarLayout`, `RunState`, `AnomalyDirector`, `AnomalyRegistry`, `CarBuilder`, `AnomalyHost`, `GunServer`, the `Fx` remote protocol (Task 11).
- Produces:
  - `Reveal.play({player, fake: Model?, builder, fx, alive: () -> boolean})` (yields about `REVEAL_TIME` + 1 s).
  - `RunSession.new(player, {builder, catalog, rng, fx, runFolder}) -> session`; methods `start()`, `startCar()`, `onTick(now)`, `onShot(hitFake) -> string`, `currentFake() -> Model?`, `clearCar()`, `onDoor(player)`, `ending()`, `fail(reason)`, `onCharacter()`, `checkBounds()`, `destroy()`.
  - Runtime instances: `workspace.Run` (Folder) with attributes `Car`, `Phase`, `TimeLeft`, `LastFail`, `Fails` and, in Studio only, `DebugFake` (passenger name), `DebugAnomaly` (id); `workspace.Run.Car` (the car); `ReplicatedStorage.Remotes.{Fire, Fx}`; player attribute `Bullets`. Studio-only: `ServerStorage.RunDebug.{SimulateLeave, SimulateJoin, ForceDoor}` (BindableEvents) and the `workspace.Run` attribute `DebugForceAnomaly` (anomaly id) honoured by the next new car.
  - LED texts: `<n> STOPS TO TERMINUS` (`1 STOP TO TERMINUS` on car 1), `CAUTION` (red) after the warning, `TERMINUS` at the ending.

- [ ] **Step 1: Run the first Play check before the code exists (expected to fail)**

`start_stop_play` (`true`). Server `execute_luau`:
```luau
task.wait(2)
local run = workspace:FindFirstChild("Run")
return string.format("Car=%s Phase=%s", tostring(run and run:GetAttribute("Car")), tostring(run and run:GetAttribute("Phase")))
```
Expected now: `Car=nil Phase=nil` (no run manager). After Step 5 it must be `Car=10 Phase=running`. `start_stop_play` (`false`).

- [ ] **Step 2: Write `src/server/Reveal.luau`**

```luau
--!nonstrict
-- Placeholder reveal (M1): the player freezes, the fake stands, turns and lunges to just in front of their face, the
-- client flashes, shakes and locks the camera on it (Fx "reveal"), then the screen fades out. Yields about
-- REVEAL_TIME + 1 s. The cracked-porcelain face is an open M2 item; PassengerVisuals tints the head meanwhile.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = require(ReplicatedStorage:WaitForChild("Shared").Config)

local Reveal = {}

local LUNGE_STEPS = 8
local LUNGE_STEP_TIME = 0.03

-- ctx: { player: Player, fake: Model?, builder, fx: (Player, string, ...any) -> (), alive: () -> boolean }
function Reveal.play(ctx)
	local player, fake = ctx.player, ctx.fake
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local head = char and char:FindFirstChild("Head")
	if root then
		root.Anchored = true
	end
	if fake and fake.Parent and root and head then
		fake:SetAttribute("Anomaly", "") -- drop the tell; the reveal itself is the face
		fake:SetAttribute("Pose", "Standing")
		fake:SetAttribute("Reveal", true)
		ctx.builder:setHitbox(fake, "Standing")
		ctx.fx(player, "reveal", fake)
		local y = ctx.builder:floorY() + (fake:GetAttribute("RestHrpHeight") or 3)
		local facing = head.CFrame.LookVector * Vector3.new(1, 0, 1)
		if facing.Magnitude < 0.01 then
			facing = Vector3.xAxis
		end
		local feet = Vector3.new(root.Position.X, y, root.Position.Z)
		local spot = feet + facing.Unit * Config.REVEAL_DISTANCE
		local from = fake:GetPivot()
		local start = CFrame.lookAt(Vector3.new(from.Position.X, y, from.Position.Z), feet)
		local finish = CFrame.lookAt(spot, feet)
		for i = 1, LUNGE_STEPS do
			if not ctx.alive() then
				break
			end
			fake:PivotTo(start:Lerp(finish, i / LUNGE_STEPS))
			task.wait(LUNGE_STEP_TIME)
		end
	else
		ctx.fx(player, "reveal", nil)
	end
	task.wait(Config.REVEAL_TIME)
	if ctx.alive() then
		ctx.fx(player, "fade", 1, 0.5)
		task.wait(0.6)
	end
	if root and root.Parent then
		root.Anchored = false
	end
end

return Reveal
```

- [ ] **Step 3: Write `src/server/RunSession.luau`**

```luau
--!nonstrict
-- One solo run (M1): car 10 down to car 1, the timer, the shot outcome, the reveal and the reset, the placeholder
-- ending. Every sequence that yields holds a token; anything that changes the run (a new car, a fail, the player
-- leaving) takes a new token, so stale sequences and anomaly loops stop on their own.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local CarSpec = require(Shared.CarSpec)
local CarLayout = require(Shared.CarLayout)
local RunState = require(Shared.RunState)
local AnomalyDirector = require(Shared.AnomalyDirector)
local Server = script.Parent
local AnomalyHost = require(Server.AnomalyHost)
local Reveal = require(Server.Reveal)

local RunSession = {}
RunSession.__index = RunSession

local LAYOUT_TRIES = 10

local function ledText(car: number): string
	return if car == 1 then "1 STOP TO TERMINUS" else (car .. " STOPS TO TERMINUS")
end

-- deps: { builder, catalog, rng, fx: (Player, string, ...any) -> (), runFolder: Folder }
function RunSession.new(player: Player, deps)
	return setmetatable({
		player = player,
		builder = deps.builder,
		catalog = deps.catalog,
		rng = deps.rng,
		fx = deps.fx,
		runFolder = deps.runFolder,
		state = RunState.new(Config),
		token = 0,
		found = {},
		history = {},
		current = nil,
		busy = false,
		destroyed = false,
	}, RunSession)
end

function RunSession:newToken(): number
	self.token += 1
	return self.token
end

function RunSession:root(): BasePart?
	local char = self.player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

function RunSession:currentFake(): Model?
	return self.current and self.current.fake
end

function RunSession:publish()
	local f = self.runFolder
	f:SetAttribute("Car", self.state.car)
	f:SetAttribute("Phase", self.state.phase)
	f:SetAttribute("TimeLeft", math.ceil(self.state:timeLeft(time())))
	self.player:SetAttribute("Bullets", self.state.bullets)
end

function RunSession:placeCharacter()
	local root = self:root()
	if root then
		root.Anchored = false
		root.Parent:PivotTo(self.builder:entryCFrame())
		root.AssemblyLinearVelocity = Vector3.zero
	end
end

function RunSession:stopAnomaly()
	local cur = self.current
	if cur and cur.cleanup then
		local ok, err = pcall(cur.cleanup)
		if not ok then
			warn("[RunSession] anomaly cleanup failed: " .. tostring(err))
		end
		cur.cleanup = nil
	end
end

function RunSession:start()
	local token = self:newToken()
	task.spawn(function()
		if not self.player.Character then
			self.player.CharacterAdded:Wait()
		end
		if token ~= self.token then
			return
		end
		self.state:reset()
		self:startCar()
	end)
end

function RunSession:startCar()
	self:stopAnomaly()
	local token = self:newToken()
	local carNumber = self.state.car
	-- Studio only: Run attribute DebugForceAnomaly = id makes every new car use that anomaly (phone-size shots)
	local forcedId = if RunService:IsStudio() then self.runFolder:GetAttribute("DebugForceAnomaly") else nil
	local forced = if type(forcedId) == "string" then self.catalog:get(forcedId) else nil
	local layout, def
	for _ = 1, LAYOUT_TRIES do
		layout = CarLayout.generate(self.rng, Config, CarSpec)
		local args = {
			layout = layout,
			carNumber = carNumber,
			history = self.history,
			found = self.found,
			duo = false,
			rng = self.rng,
			config = Config,
			carSpec = CarSpec,
		}
		if forced then
			def = if AnomalyDirector.fits(forced, args) then forced else nil
		else
			def = AnomalyDirector.pick(self.catalog, args)
		end
		if def then
			break
		end
	end
	assert(def, "no anomaly fits any layout: check Shared.Anomalies")
	table.insert(self.history, def.id)
	local dressed = self.builder:dress(layout, def.id, self.rng)
	local cur = { layout = layout, def = def, fake = dressed.fake, passengers = dressed.passengers, cleanup = nil }
	self.current = cur
	self.builder:setLed(ledText(carNumber), "normal")
	if RunService:IsStudio() and Config.DEBUG_EXPOSE_FAKE then
		self.runFolder:SetAttribute("DebugFake", dressed.fake.Name)
		self.runFolder:SetAttribute("DebugAnomaly", def.id)
	end
	self:placeCharacter()
	self.state:startCar(time())
	self:publish()
	local ctx = AnomalyHost.context({
		builder = self.builder,
		layout = layout,
		fake = dressed.fake,
		passengers = dressed.passengers,
		rng = self.rng,
		alive = function()
			return token == self.token and self.state.phase == "running"
		end,
		fail = function(reason)
			if token == self.token then
				self:fail(reason)
			end
		end,
		playerRoot = function()
			return self:root()
		end,
		timeLeft = function()
			return self.state:timeLeft(time())
		end,
	})
	cur.cleanup = AnomalyHost.start(def, ctx)
	self.fx(self.player, "fade", 0, Config.TRANSITION_FADE)
end

function RunSession:onTick(now: number)
	if not self.busy then
		for _, event in self.state:tick(now) do
			if event == "warn" then
				self.fx(self.player, "warning")
				self.builder:setLed("CAUTION", "warning")
			elseif event == "expired" then
				self:fail("timeout")
			end
		end
	end
	self:publish()
end

-- called by GunServer after it raycast the shot; returns the RunState outcome
function RunSession:onShot(hitFake: boolean): string
	if self.busy then
		return "rejected"
	end
	local outcome = self.state:shoot(time(), hitFake)
	if outcome == "rejected" then
		return outcome
	end
	self:publish()
	if outcome == "correct" then
		self:clearCar()
	else
		self:fail(self.state.failReason or outcome)
	end
	return outcome
end

function RunSession:clearCar()
	local cur = self.current
	self:stopAnomaly()
	self.found[cur.def.id] = true
	local fake = cur.fake
	local box = fake:FindFirstChild("HitboxStanding")
	if not (box and box.CanQuery) then
		box = fake:FindFirstChild("HitboxSeated")
	end
	self.fx(self.player, "shatter", fake, box.CFrame, box.Size)
	task.delay(0.15, function()
		if fake.Parent then
			fake:Destroy()
		end
	end)
	cur.fake = nil
	self.builder:setLed(ledText(self.state.car), "normal")
	self.builder:setDoorLocked(false)
	self.fx(self.player, "sound", "chime")
end

function RunSession:onDoor(player: Player)
	if player ~= self.player or self.busy or self.state.phase ~= "cleared" then
		return
	end
	self.busy = true
	local token = self:newToken()
	self.builder:openDoor()
	self.fx(self.player, "fade", 1, Config.TRANSITION_FADE)
	task.delay(Config.TRANSITION_FADE, function()
		if token ~= self.token then
			return
		end
		self.busy = false
		if self.state:advance() == "ending" then
			self:ending()
		else
			self:startCar()
		end
	end)
end

function RunSession:ending()
	self.busy = true
	local token = self:newToken()
	self.builder:clear()
	self.builder:setDoorLocked(true)
	self.builder:setLed("TERMINUS", "normal")
	self:placeCharacter()
	self:publish()
	self.fx(self.player, "fade", 0, Config.TRANSITION_FADE)
	self.fx(self.player, "message", "LINE CLEARED", Config.ENDING_TIME)
	task.delay(Config.ENDING_TIME, function()
		if token ~= self.token then
			return
		end
		self.busy = false
		self.state:reset()
		self:startCar()
	end)
end

function RunSession:fail(reason: string)
	if self.busy then
		return
	end
	if self.state.phase == "running" then
		self.state:fail(reason)
	end
	if self.state.phase ~= "failed" then
		return
	end
	self.busy = true
	local token = self:newToken()
	self:stopAnomaly()
	self.runFolder:SetAttribute("LastFail", reason)
	self.runFolder:SetAttribute("Fails", (self.runFolder:GetAttribute("Fails") or 0) + 1)
	self:publish()
	local fake = self.current and self.current.fake
	task.spawn(function()
		Reveal.play({
			player = self.player,
			fake = fake,
			builder = self.builder,
			fx = self.fx,
			alive = function()
				return token == self.token
			end,
		})
		if token ~= self.token then
			return
		end
		self.busy = false
		self.state:reset()
		self:startCar()
	end)
end

-- Review Focus: a respawned character goes back to the current car's entry; the run, timer and bullet carry on
function RunSession:onCharacter()
	task.defer(function()
		local char = self.player.Character
		if char then
			char:WaitForChild("HumanoidRootPart", 5)
		end
		if not self.destroyed then
			self:placeCharacter()
			self:publish()
		end
	end)
end

-- Review Focus: falling out or slipping through a door puts you back at the entry
function RunSession:checkBounds()
	local root = self:root()
	if root and not root.Anchored and not CarSpec.isInside(self.builder:toLocal(root.Position), CarSpec.BOUNDS_MARGIN) then
		self:placeCharacter()
	end
end

-- Review Focus: the player left mid-run; stop everything and leave the car empty and locked
function RunSession:destroy()
	self.destroyed = true
	self:newToken()
	self:stopAnomaly()
	self.busy = false
	self.current = nil
	self.builder:clear()
	self.builder:setDoorLocked(true)
	self.builder:setLights(true)
	self.builder:setLed("PORCELAIN LINE", "normal")
	self.state:reset()
	self.runFolder:SetAttribute("Phase", "idle")
	self.runFolder:SetAttribute("Car", self.state.car)
	self.runFolder:SetAttribute("DebugFake", nil)
	self.runFolder:SetAttribute("DebugAnomaly", nil)
end

return RunSession
```

- [ ] **Step 4: Write `src/server/RunManager.server.luau`**

```luau
--!nonstrict
-- Server entry point (M1, solo): builds the run car, creates the remotes, gives the first player a RunSession, wires
-- the gun, the exit door, the 10 Hz timer tick and the 4 Hz bounds check. Extra players are turned away: duo is M3.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Rng = require(Shared.Rng)
local catalog = require(Shared.AnomalyRegistry)
local Server = script.Parent
local CarBuilder = require(Server.CarBuilder)
local GunServer = require(Server.GunServer)
local RunSession = require(Server.RunSession)

local TICK = 0.1
local BOUNDS_TICK = 0.25

local oldRemotes = ReplicatedStorage:FindFirstChild("Remotes")
if oldRemotes then
	oldRemotes:Destroy()
end
local remotes = Instance.new("Folder")
remotes.Name = "Remotes"
local fireRemote = Instance.new("RemoteEvent")
fireRemote.Name = "Fire"
fireRemote.Parent = remotes
local fxRemote = Instance.new("RemoteEvent")
fxRemote.Name = "Fx"
fxRemote.Parent = remotes
remotes.Parent = ReplicatedStorage

local oldRun = workspace:FindFirstChild("Run")
if oldRun then
	oldRun:Destroy()
end
local runFolder = Instance.new("Folder")
runFolder.Name = "Run"
runFolder.Parent = workspace
local o = Config.CAR_ORIGIN
local builder = CarBuilder.new({ parent = runFolder, origin = CFrame.new(o.x, o.y, o.z) })
local rng = Rng.new(Config.DEBUG_SEED or Random.new():NextInteger(1, 2 ^ 31 - 2))

local session = nil

local function fx(player: Player, kind: string, ...)
	if player.Parent then
		fxRemote:FireClient(player, kind, ...)
	end
end

local function startSession(player: Player)
	if session then
		return
	end
	session = RunSession.new(player, { builder = builder, catalog = catalog, rng = rng, fx = fx, runFolder = runFolder })
	session:start()
end

local function endSession(player: Player)
	if session and session.player == player then
		session:destroy()
		session = nil
	end
end

local function onPlayer(player: Player)
	if session and session.player ~= player then
		player:Kick("Porcelain Line is solo-only in this build.")
		return
	end
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	player.CharacterAdded:Connect(function(char)
		local humanoid = char:WaitForChild("Humanoid", 5)
		if humanoid then
			humanoid.WalkSpeed = Config.WALK_SPEED
		end
		if session and session.player == player then
			session:onCharacter()
		end
	end)
	startSession(player)
end

Players.PlayerAdded:Connect(onPlayer)
for _, p in Players:GetPlayers() do
	task.spawn(onPlayer, p)
end
Players.PlayerRemoving:Connect(endSession)

GunServer.attach({
	remote = fireRemote,
	getSession = function(player)
		return if session and session.player == player then session else nil
	end,
	getCar = function()
		return builder.car
	end,
})

builder.car.ExitDoor.ProximityPrompt.Triggered:Connect(function(player)
	if session then
		session:onDoor(player)
	end
end)

local tickAcc, boundsAcc = 0, 0
RunService.Heartbeat:Connect(function(dt)
	if not session then
		return
	end
	tickAcc += dt
	boundsAcc += dt
	if tickAcc >= TICK then
		tickAcc = 0
		session:onTick(time())
	end
	if boundsAcc >= BOUNDS_TICK then
		boundsAcc = 0
		session:checkBounds()
	end
end)

-- Studio-only hooks for the Play checks (Review Focus: a player leaving mid-run)
if RunService:IsStudio() then
	local old = ServerStorage:FindFirstChild("RunDebug")
	if old then
		old:Destroy()
	end
	local debug = Instance.new("Folder")
	debug.Name = "RunDebug"
	local leave = Instance.new("BindableEvent")
	leave.Name = "SimulateLeave"
	leave.Event:Connect(function()
		if session then
			endSession(session.player)
		end
	end)
	leave.Parent = debug
	local join = Instance.new("BindableEvent")
	join.Name = "SimulateJoin"
	join.Event:Connect(function()
		local p = Players:GetPlayers()[1]
		if p then
			startSession(p)
		end
	end)
	join.Parent = debug
	local door = Instance.new("BindableEvent")
	door.Name = "ForceDoor" -- fallback if ProximityPrompt:InputHoldBegin can't trigger the door from a check
	door.Event:Connect(function()
		if session then
			session:onDoor(session.player)
		end
	end)
	door.Parent = debug
	debug.Parent = ServerStorage
end
```

Run `bash tools/test.sh`; push; run Studio specs. Expected: `compile: all ok`, `ALL STUDIO SPECS PASS`.

- [ ] **Step 5: First car**

`start_stop_play` (`true`). Server `execute_luau`:
```luau
task.wait(3)
local run = workspace.Run
local player = game:GetService("Players"):GetPlayers()[1]
return string.format("Car=%s Phase=%s TimeLeft=%s Bullets=%s DebugFake=%s DebugAnomaly=%s LED=%s passengers=%d",
	tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("TimeLeft")),
	tostring(player:GetAttribute("Bullets")), tostring(run:GetAttribute("DebugFake")), tostring(run:GetAttribute("DebugAnomaly")),
	run.Car.LEDDisplay.SurfaceGui.Text.Text, #run.Car.Passengers:GetChildren())
```
Expected: `Car=10 Phase=running TimeLeft=<about 42> Bullets=1 DebugFake=P<k> DebugAnomaly=<OverTurn|Tracker|StandUp> LED=10 STOPS TO TERMINUS passengers=<2-4>`.

- [ ] **Step 6: A correct shot, with spam (Review Focus 2)**

So an attacker can't interfere with the timing checks below, make every following car use Over-Turn: Server `workspace.Run:SetAttribute("DebugForceAnomaly", "OverTurn") return "forced"`. Then Client `execute_luau`:
```luau
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local WANT_FAKE = true
local player = Players.LocalPlayer
local run = workspace.Run
local car = run.Car
local target
for _, p in car.Passengers:GetChildren() do
	if (p.Name == run:GetAttribute("DebugFake")) == WANT_FAKE then
		target = p
		break
	end
end
assert(target, "no target")
local box = if target.HitboxStanding.CanQuery then target.HitboxStanding else target.HitboxSeated
local o = car:GetPivot()
local lp = o:PointToObjectSpace(box.Position)
local stand = (o * CFrame.new(lp.X, 3.2, if lp.Z > 0 then -2 else 2)).Position
player.Character:PivotTo(CFrame.lookAt(stand, Vector3.new(box.Position.X, stand.Y, box.Position.Z)))
task.wait(0.6)
local head = player.Character.Head.Position
for _ = 1, 3 do -- one real shot, then two spammed ones the server must ignore
	RS.Remotes.Fire:FireServer(head, (box.Position - head).Unit)
end
task.wait(1)
return string.format("shot %s (%s): Phase=%s Bullets=%s Fails=%s", target.Name, if WANT_FAKE then "fake" else "real",
	tostring(run:GetAttribute("Phase")), tostring(player:GetAttribute("Bullets")), tostring(run:GetAttribute("Fails")))
```
Expected: `shot P<k> (fake): Phase=cleared Bullets=0 Fails=nil` (the fake shattered on screen, the chime played; the two extra shots changed nothing).

- [ ] **Step 7: The door takes you to the next car**

Client `execute_luau`:
```luau
local player = game:GetService("Players").LocalPlayer
local run = workspace.Run
local car = run.Car
local before = run:GetAttribute("Car")
player.Character:PivotTo(car:GetPivot() * CFrame.new(27.5, 3.2, 0))
task.wait(0.5)
local prompt = car.ExitDoor.ProximityPrompt
prompt:InputHoldBegin()
task.wait(0.1)
prompt:InputHoldEnd()
task.wait(2)
return string.format("door: car %s -> %s, Phase=%s", tostring(before), tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")))
```
Expected: `door: car 10 -> 9, Phase=running`. If the car didn't change, `InputHoldBegin` can't trigger the prompt from here: run Server `game:GetService("ServerStorage").RunDebug.ForceDoor:Fire() task.wait(2) return tostring(workspace.Run:GetAttribute("Car"))` → `9`, and note in the commit message that the prompt path needs a manual check by TJ (press E at the door).

- [ ] **Step 8: Dying mid-car (Review Focus 1)**

Server `execute_luau`:
```luau
local run = workspace.Run
run:SetAttribute("CarBefore", run:GetAttribute("Car"))
run:SetAttribute("FailsBefore", run:GetAttribute("Fails") or 0)
game:GetService("Players"):GetPlayers()[1].Character.Humanoid.Health = 0
return "killed; respawn takes about 5 s"
```
Then Server:
```luau
task.wait(8)
local run = workspace.Run
local player = game:GetService("Players"):GetPlayers()[1]
local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
return string.format("respawned %.1f studs from the entry; car %s (was %s); Phase=%s; fails %s (was %s); Bullets=%s",
	if root then (root.Position - run.Car.EntryPoint.Position).Magnitude else -1, tostring(run:GetAttribute("Car")),
	tostring(run:GetAttribute("CarBefore")), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("Fails") or 0),
	tostring(run:GetAttribute("FailsBefore")), tostring(player:GetAttribute("Bullets")))
```
Expected: `respawned <under 3> studs from the entry; car 9 (was 9); Phase=running; fails 0 (was 0); Bullets=1`.

- [ ] **Step 9: Leaving the car (Review Focus 3)**

Server `execute_luau`:
```luau
local run = workspace.Run
local player = game:GetService("Players"):GetPlayers()[1]
local car = run.Car
local out = {}
for _, spot in { CFrame.new(34, 3.2, 0), CFrame.new(0, 3.2, 7), CFrame.new(0, -6, 0) } do
	player.Character:PivotTo(car:GetPivot() * spot)
	task.wait(0.7)
	table.insert(out, string.format("%.1f", (player.Character.HumanoidRootPart.Position - car.EntryPoint.Position).Magnitude))
end
return "distance from the entry after each escape: " .. table.concat(out, ", ") .. " (each must be under 3)"
```
Expected: three numbers, each under 3 (past the exit door, through the side wall, under the floor).

- [ ] **Step 10: A wrong shot reveals and resets to car 10**

Run the Step 6 Client code with its line `local WANT_FAKE = true` changed to `local WANT_FAKE = false`.
Expected: `shot P<k> (real): Phase=failed Bullets=0 Fails=1` (flash, shake, the fake lunges to your face with a dark red head, the reveal sting). If it says `Phase=failed` with `LastFail=timeout` instead, car 9 ran out of time between steps; wait for the reset and run this step again. Then Server `task.wait(5) local run = workspace.Run return string.format("Car=%s Phase=%s LastFail=%s", tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("LastFail")))` → `Car=10 Phase=running LastFail=wrong`.

- [ ] **Step 11: The timer warns, then the fake attacks**

Do nothing for one car. Every ~9 s run Server:
```luau
task.wait(9)
local run = workspace.Run
return string.format("Car=%s Phase=%s TimeLeft=%s LED=%s LastFail=%s Fails=%s", tostring(run:GetAttribute("Car")),
	tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("TimeLeft")), run.Car.LEDDisplay.SurfaceGui.Text.Text,
	tostring(run:GetAttribute("LastFail")), tostring(run:GetAttribute("Fails")))
```
Expected over the polls: `LED=CAUTION` once `TimeLeft` is 10 or less (the warning sound and red pulse play on the client), then `LastFail=timeout Fails=2`, then `Car=10 Phase=running` with the LED back to `10 STOPS TO TERMINUS`.

- [ ] **Step 12: The player leaves mid-run (Review Focus 5)**

Server `execute_luau`:
```luau
local SS = game:GetService("ServerStorage")
local run = workspace.Run
SS.RunDebug.SimulateLeave:Fire()
task.wait(0.5)
local left = string.format("after leave: passengers=%d Phase=%s door prompt=%s lights=%s", #run.Car.Passengers:GetChildren(),
	tostring(run:GetAttribute("Phase")), tostring(run.Car.ExitDoor.ProximityPrompt.Enabled),
	tostring(run.Car.Lights:GetChildren()[1]:FindFirstChildOfClass("SurfaceLight").Enabled))
task.wait(3)
local still = #run.Car.Passengers:GetChildren()
SS.RunDebug.SimulateJoin:Fire()
task.wait(1)
return left .. string.format("; 3 s later passengers=%d; after join: Car=%s Phase=%s", still, tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")))
```
Expected: `after leave: passengers=0 Phase=idle door prompt=false lights=true; 3 s later passengers=0; after join: Car=10 Phase=running` (no anomaly loop brought anything back).
Server `workspace.Run:SetAttribute("DebugForceAnomaly", nil) return "unforced"`; `start_stop_play` (`false`).

- [ ] **Step 13: Commit**

```bash
git add src/server/Reveal.luau src/server/RunSession.luau src/server/RunManager.server.luau
git commit -m "feat: solo run loop: 10 cars, LED countdown, timer and warning, reveal and reset, door, debug hooks" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 14: End-to-end run, performance budget and phone-size check

**Files:**
- Create: `docs/qa/2026-11-16-m1-phone-sheet.jpg`
- Modify (only if a step below needs it): `src/shared/Config.luau`, `src/shared/Anomalies/WrongSeason.luau`, `tools/studio/build_car.luau`

**Interfaces:**
- Consumes: the whole M1 build (Tasks 1-13), `tools/assets/phone_sheet.py`, `tools/assets/latest_capture.sh`.
- Produces: proof that M1 plays end to end in Studio, the budget numbers, the phone sheet, a saved place.

- [ ] **Step 1: Everything green before Play**

Run `bash tools/test.sh` → `ALL LOCAL TESTS PASS`. `python -I tools/push.py --status` → `0 changed, 0 removed` (push and ack if not). Run Studio specs → `ALL STUDIO SPECS PASS`.

- [ ] **Step 2: Walk car 10 to car 1 and reach the ending**

`start_stop_play` (`true`). Server `execute_luau` (a fallback that opens the door if the prompt can't be triggered from a script; it counts how often it had to):
```luau
local run = workspace.Run
task.spawn(function()
	local since = nil
	for _ = 1, 1500 do
		if run:GetAttribute("Phase") == "cleared" then
			since = since or os.clock()
			if os.clock() - since > 4 then
				game:GetService("ServerStorage").RunDebug.ForceDoor:Fire()
				run:SetAttribute("ForcedDoors", (run:GetAttribute("ForcedDoors") or 0) + 1)
				since = nil
			end
		else
			since = nil
		end
		task.wait(0.1)
	end
end)
return "door fallback watcher running for about 150 s"
```
Client `execute_luau`:
```luau
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local run = workspace.Run
local car = run.Car
local log = {}
local function waitFor(pred: () -> boolean, timeout: number): boolean
	local t0 = os.clock()
	while os.clock() - t0 < timeout do
		if pred() then
			return true
		end
		task.wait(0.1)
	end
	return false
end
local function shoot(target: Model)
	local box = if target.HitboxStanding.CanQuery then target.HitboxStanding else target.HitboxSeated
	local o = car:GetPivot()
	local lp = o:PointToObjectSpace(box.Position)
	local stand = (o * CFrame.new(lp.X, 3.2, if lp.Z > 0 then -2 else 2)).Position
	player.Character:PivotTo(CFrame.lookAt(stand, Vector3.new(box.Position.X, stand.Y, box.Position.Z)))
	task.wait(0.6)
	local head = player.Character.Head.Position
	RS.Remotes.Fire:FireServer(head, (box.Position - head).Unit)
end
player:SetAttribute("E2E", "running")
task.spawn(function()
	for _ = 1, 10 do
		local ready = waitFor(function()
			return run:GetAttribute("Phase") == "running" and car.Passengers:FindFirstChild(run:GetAttribute("DebugFake") or "") ~= nil
		end, 20)
		if not ready then
			table.insert(log, "stuck waiting for a running car at car " .. tostring(run:GetAttribute("Car")))
			break
		end
		local carNo = run:GetAttribute("Car")
		local anomaly = run:GetAttribute("DebugAnomaly")
		shoot(car.Passengers[run:GetAttribute("DebugFake")])
		if not waitFor(function()
			return run:GetAttribute("Phase") == "cleared"
		end, 3) then
			table.insert(log, string.format("car %d %s: shot not accepted (Phase=%s LastFail=%s)", carNo, anomaly,
				tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("LastFail"))))
			break
		end
		player.Character:PivotTo(car:GetPivot() * CFrame.new(27.5, 3.2, 0))
		task.wait(0.5)
		local prompt = car.ExitDoor.ProximityPrompt
		prompt:InputHoldBegin()
		task.wait(0.1)
		prompt:InputHoldEnd()
		if not waitFor(function()
			return run:GetAttribute("Phase") == "ending" or run:GetAttribute("Car") == carNo - 1
		end, 7) then
			table.insert(log, "car " .. carNo .. ": door did not advance")
			break
		end
		table.insert(log, "car " .. carNo .. " " .. anomaly .. " ok")
	end
	if waitFor(function()
		return run:GetAttribute("Phase") == "ending"
	end, 3) then
		table.insert(log, "ending reached")
	end
	player:SetAttribute("E2E", table.concat(log, "; "))
end)
return "E2E started"
```
Poll with Client `task.wait(9) return tostring(game:GetService("Players").LocalPlayer:GetAttribute("E2E"))` until it is no longer `running` (about 60 s).
Expected: `car 10 <id> ok; car 9 <id> ok; ...; car 1 <id> ok; ending reached`, with no anomaly id repeated within 2 cars and cars 10-8 using only Over-Turn, Tracker or Stand Up. Server `return tostring(workspace.Run:GetAttribute("ForcedDoors"))` → `nil` means every door opened through the real prompt. About 6 s after the ending, Server `return workspace.Run:GetAttribute("Car") .. " " .. workspace.Run:GetAttribute("Phase")` → `10 running`.

- [ ] **Step 3: One deliberate wrong shot from a later car resets to car 10**

Client `execute_luau` (clears car 10, goes through the door, then shoots a real commuter in car 9):
```luau
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local player = Players.LocalPlayer
local run = workspace.Run
local car = run.Car
local function shoot(wantFake: boolean)
	local target
	for _, p in car.Passengers:GetChildren() do
		if (p.Name == run:GetAttribute("DebugFake")) == wantFake then
			target = p
			break
		end
	end
	local box = if target.HitboxStanding.CanQuery then target.HitboxStanding else target.HitboxSeated
	local o = car:GetPivot()
	local lp = o:PointToObjectSpace(box.Position)
	local stand = (o * CFrame.new(lp.X, 3.2, if lp.Z > 0 then -2 else 2)).Position
	player.Character:PivotTo(CFrame.lookAt(stand, Vector3.new(box.Position.X, stand.Y, box.Position.Z)))
	task.wait(0.6)
	local head = player.Character.Head.Position
	RS.Remotes.Fire:FireServer(head, (box.Position - head).Unit)
end
shoot(true)
task.wait(0.8)
player.Character:PivotTo(car:GetPivot() * CFrame.new(27.5, 3.2, 0))
task.wait(0.5)
car.ExitDoor.ProximityPrompt:InputHoldBegin()
task.wait(0.1)
car.ExitDoor.ProximityPrompt:InputHoldEnd()
task.wait(5) -- the Step 2 watcher forces the door if the prompt didn't fire
local reached = run:GetAttribute("Car")
shoot(false)
task.wait(0.5)
return string.format("reached car %s, then wrong shot: Phase=%s LastFail=%s", tostring(reached), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("LastFail")))
```
Expected: `reached car 9, then wrong shot: Phase=failed LastFail=wrong`. Then Server `task.wait(5) return workspace.Run:GetAttribute("Car") .. " " .. workspace.Run:GetAttribute("Phase")` → `10 running`.

- [ ] **Step 4: Performance budget (Client, in Play)**

Client `execute_luau`:
```luau
local Stats = game:GetService("Stats")
local cam = workspace.CurrentCamera
local o = workspace.Run.Car:GetPivot()
cam.CameraType = Enum.CameraType.Scriptable
local views = {
	{ "entry", CFrame.lookAt((o * CFrame.new(-27, 5.4, 0)).Position, (o * CFrame.new(10, 3, 0)).Position) },
	{ "middle", CFrame.lookAt((o * CFrame.new(0, 5.4, 0)).Position, (o * CFrame.new(25, 3, -2)).Position) },
	{ "exit", CFrame.lookAt((o * CFrame.new(27, 5.4, 0)).Position, (o * CFrame.new(-25, 3, 0)).Position) },
}
local out = {}
for _, v in views do
	cam.CFrame = v[2]
	task.wait(1.5)
	local okT, tris = pcall(function()
		return Stats.SceneTriangleCount
	end)
	local okD, calls = pcall(function()
		return Stats.SceneDrawcallCount
	end)
	table.insert(out, string.format("%s: %s triangles, %s draw calls", v[1], if okT then tostring(tris) else "n/a", if okD then tostring(calls) else "n/a"))
end
return table.concat(out, "\n")
```
Expected: every view under 500000 triangles and under 500 draw calls (the car is about 8 benches x 14k + up to 4 commuters x 15k + rails, poles and props, roughly 250k). If a view is over: first lower `Shadows` to `false` on the four outer strip lights in `build_car.luau` (draw calls), then re-import `metro_seats` with `--tris 8000` (triangles); rebuild the car template and measure again. If both values print `n/a`, record that `Stats` doesn't expose them in this context and run Studio's View > Stats (Render) panel check with TJ instead.

- [ ] **Step 5: Every tell at phone size**

For each anomaly id in `OverTurn`, `LongReach`, `Tracker`, `WrongSeason`, `StandUp`, `SeatShuffle`:
1. Server `execute_luau` (replace `<id>`):
```luau
local run = workspace.Run
run:SetAttribute("DebugForceAnomaly", "<id>")
local dbg = game:GetService("ServerStorage").RunDebug
dbg.SimulateLeave:Fire()
task.wait(0.3)
dbg.SimulateJoin:Fire()
task.wait(1.5)
return "forced " .. tostring(run:GetAttribute("DebugAnomaly")) .. " on " .. tostring(run:GetAttribute("DebugFake"))
```
2. For `StandUp` wait 6.5 s first (it stands at 6 s and may reach you a few seconds later); for `SeatShuffle` poll Server `return workspace.Run.Car.Passengers[workspace.Run:GetAttribute("DebugFake")]:GetAttribute("Slot")` until the slot changes (8-16 s).
3. Far view, Client:
```luau
local cam = workspace.CurrentCamera
cam.CameraType = Enum.CameraType.Scriptable
local o = workspace.Run.Car:GetPivot()
cam.CFrame = CFrame.lookAt((o * CFrame.new(-27, 5.4, 0)).Position, (o * CFrame.new(10, 3, 0)).Position)
return "far"
```
`screen_capture` (`<id>-far`), `bash tools/assets/latest_capture.sh <id>-far`.
4. Near view, Client:
```luau
local run = workspace.Run
local fake = run.Car.Passengers[run:GetAttribute("DebugFake")]
local box = if fake.HitboxStanding.CanQuery then fake.HitboxStanding else fake.HitboxSeated
local o = run.Car:GetPivot()
local lp = o:PointToObjectSpace(box.Position)
local cam = workspace.CurrentCamera
cam.CFrame = CFrame.lookAt((o * CFrame.new(lp.X + 4, 5.4, if lp.Z > 0 then -2.5 else 2.5)).Position, box.Position)
return "near " .. fake.Name
```
`screen_capture` (`<id>-near`), `bash tools/assets/latest_capture.sh <id>-near`.

Then the HUD: Client `local cam = workspace.CurrentCamera cam.CameraType = Enum.CameraType.Custom game:GetService("Players").LocalPlayer:SetAttribute("ForceTouchUi", true) task.wait(0.5) return "hud"`, `screen_capture` (`hud`), `latest_capture.sh hud`. Then clear the forced anomaly: Server `workspace.Run:SetAttribute("DebugForceAnomaly", nil) return "cleared"`. `start_stop_play` (`false`).

Build the sheet:
```bash
mkdir -p docs/qa
python -I tools/assets/phone_sheet.py docs/qa/2026-11-16-m1-phone-sheet.jpg 844 \
  "Over-Turn near=assets/work/shots/OverTurn-near.jpg" "Over-Turn far=assets/work/shots/OverTurn-far.jpg" \
  "Long Reach near=assets/work/shots/LongReach-near.jpg" "Long Reach far=assets/work/shots/LongReach-far.jpg" \
  "Tracker near=assets/work/shots/Tracker-near.jpg" "Tracker far=assets/work/shots/Tracker-far.jpg" \
  "Wrong Season near=assets/work/shots/WrongSeason-near.jpg" "Wrong Season far=assets/work/shots/WrongSeason-far.jpg" \
  "Stand Up near=assets/work/shots/StandUp-near.jpg" "Stand Up far=assets/work/shots/StandUp-far.jpg" \
  "Seat Shuffle near=assets/work/shots/SeatShuffle-near.jpg" "Seat Shuffle far=assets/work/shots/SeatShuffle-far.jpg" \
  "HUD and phone buttons=assets/work/shots/hud.jpg"
```
Read the sheet. Every tell must be readable in its near shot at 844 px (the head turned, the long arms, the snow, the standing commuter, the moved commuter, a head turned toward the camera), and the HUD text and buttons must be legible. If one isn't: Wrong Season → multiply the three lump sizes in `WrongSeason.luau` by 1.5; Long Reach → raise `LONG_REACH_STRETCH` to 1.0; Tracker → raise `TRACKER_SPEED` to 10; then push and redo that anomaly's shots and the sheet.

- [ ] **Step 6: Save the place and commit**

`mcp__Roblox_Studio__save_place` with `studio_id: STUDIO_ID` → `Saved`.
```bash
git add docs/qa/2026-11-16-m1-phone-sheet.jpg src tools
git commit -m "test: M1 end-to-end run, budget and phone-size check" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
git log --oneline | head -20
```
Report to TJ: the E2E log, `ForcedDoors`, the three budget lines, the sheet path, and anything tuned along the way.

---

## Spec coverage (M1, spec §13 item 1)

| Spec requirement | Where |
|---|---|
| One car template (modern steel car, strip lights, LED, ads, extinguisher, bin, bags, ForgeGUI seats/poles/rails, CC0 surfaces) | Task 5 (`build_car.luau`), bag variation in Task 8 |
| Run manager: 10 cars, LED countdown, timer, warning before the attack | Tasks 4, 13 (`RunState`, `RunSession`, LED texts, `Fx.warning`) |
| Gun: one bullet, server-validated, hip + ADS, "no bullet" state, phone buttons | Task 12 |
| Placeholder reveal and reset to car 10 | Tasks 11 (client), 13 (`Reveal`, `RunSession:fail`) |
| 3 commuter variants rigged (faceless porcelain, normal height, original outfits) | Task 6 |
| 6 anomalies (body, behaviour, props, attacker) | Tasks 9-10 |
| Selection rules (undiscovered first, no repeat within 2, harder later, requirement fit) | Task 3 |
| Every tell readable at 844 px; phone budget | Task 14 |
| LightingStyle Realistic + PrioritizeLightingQuality | Task 5 (`build_world.luau`) |
| Playable end to end in Studio | Task 14 |

Not in M1 (later milestones per the spec): the saved gallery and hints (M2; M1 keeps a per-session `found` set for "undiscovered first"), reflections and rule cars, rain, the flashlight, the real reveal face, duo and the lobby, money and data, the terminus ending (M1 shows "LINE CLEARED" and restarts), settings and warnings, the rename, and the movement-speed check from §11 Security.
