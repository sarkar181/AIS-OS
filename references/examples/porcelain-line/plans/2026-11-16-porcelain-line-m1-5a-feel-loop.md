# Porcelain Line [Anomaly] M1.5a: The Feel Loop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make each car play like the reference:
- a hidden timer whose only voice is a heartbeat;
- a correct shot that ends in a spasm (eyes and a mouth appear on the porcelain), then a slump;
- a fail that goes blackout → lunge into the camera → knocked to the floor → black → restart;
- a gun with no HUD and a round rear sight;
- a real gunshot and a short sound list;
- a Play check that proves the timer always ends the car.

**Architecture:** The same as M1. The new timing lives in three pure, Lune-tested modules:
- `HeartbeatCurve`: how fast and loud the heart beats for the time left;
- `SpasmCurve`: the seeded jerks of the death spasm;
- `RevealTimeline`: the camera and screen during the fail.

The client plays them (`HeartbeatClient`, `PassengerVisuals`, `Fx`). The server keeps authority over the run (`RunSession`, `Reveal`) and only publishes state: the Run folder attributes `TimeLeft` and `Danger`, and the passenger attributes `Dead`, `SpasmSeed`, `Reveal` and `Pose`. Sounds stay on the Audio API path that `Fx` already uses.

**Tech Stack:** Luau (Roblox 2026: AnimationConstraint, Audio API), Lune 0.10.5, Python 3.14 + Pillow, Roblox Studio MCP, ForgeGUI MCP, Open Cloud uploads, git.

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md`:
- §2 "Feel to match";
- §4 Timer, Correct shot, Fail;
- §6 Reveal face;
- §7 Audio;
- §8 Pistol;
- §13 item 1.5 (M1.5a).

Background: `research/reference-findings-2026-11-16.md` and the two `research/reference-video-*/notes.md`.

## Global Constraints

- **Original content only.** The game is **Porcelain Line [Anomaly]**. Never use Metro Anomaly's:
  - name;
  - clerks (bald men in black suits with red ties);
  - 52 anomalies;
  - mustard carriage look;
  - driver-cabin ending;
  - monster face (black dripping eye holes).

  Our death face is our own: dark sockets with a glint of a real eye inside, and a too-wide mouth with small teeth. No drips, no cracks.
- Solo only (duo is M3). Server authority on shots: the client sends only fire requests.
- `CAR_COUNT` 10, `CAR_TIME` 45 s. **The timer is hidden:** nothing on screen or on the LED counts down. A heartbeat fades in about 15 s before the attack and speeds up. An attacker that's up makes it race.
- **No HUD during play.** No ammo text and no crosshair by default. The phone FIRE/AIM buttons are controls and stay.
- **Correct shot:**
  - one gunshot;
  - about 2 s of spasm with the death face showing;
  - then a slump (seated) or a collapse to the floor (standing).
  Nothing breaks, and the other passengers don't react. The door unlocks with a clunk.
- **Fail:** blackout → the fake lunges into the camera with its face showing → the camera is knocked to the floor → black → restart at car 10.
- **Sounds:** gunshot, heartbeat, door clunk, dry-fire click and one sting. The train rumble and rain come in M1.5b. No warning, no shatter, no chime.
- Every tell and both faces must be readable at 844 px wide.
- **Studio MCP only:** no desktop screenshots, clicks or window focus (TJ uses the PC).
  - Every MCP call passes the Metro Anomaly studio id.
  - Every payload asserts `game.PlaceId == 129381669307387`.
- Never overwrite `Workspace._LookTest` (clone from it only).
- **Luau:** tab indentation, `--!strict` on pure modules, `--!nonstrict` on Roblox glue.
- If ForgeGUI answers `insufficient_credits`, stop paid calls and tell TJ to top up at https://forgegui.com/plans. Never retry an `outcome_unknown` job.
- Nothing is pushed to a remote and the place is never published.

## Review Focus

1. **A shot during the spasm or the fail sequence** (spam, or a second click): the server rejects it and the car's outcome doesn't change. Test: Task 5, Step 9 (three shots at a kill), on top of M1's `runstate.spec` "second shot".
2. **The character dies during the fail sequence:** the run still restarts at car 10, and the camera comes back upright at `FOV_HIP`. Test: Task 6, Step 9.
3. **Shooting a standing attacker (Stand Up):** it spasms standing, then sits down on the floor with its hips on the floor (not floating, not sunk), and it can't be shot again. Tests: `Death.spec` (Task 5, Step 1) and Task 5, Step 11.
4. **The heartbeat stops the moment a car is cleared or failed, and never plays outside a running car.** Tests: `heartbeat.spec` (Task 3) and Task 3, Step 9.
5. **Going through the door while the dead fake is still mid-spasm:** the next car starts clean (no dead or twitching passenger, no client errors). Test: Task 5, Step 10.

(Checked and covered elsewhere: a shot that lands at the deadline, by M1's `runstate.spec` "shot before the deadline".)

## Conventions used by every task

- **Project root:** `C:\claude stuff\horror-game` (bash: `cd "/c/claude stuff/horror-game"`). All paths below are relative to it. Work on branch `feature/m1-5a-feel-loop`, cut from `main` (`git switch -c feature/m1-5a-feel-loop main` before Task 1).
- **Run local tests:** `bash tools/test.sh` runs everything. `bash tools/test.sh <filter>` runs only `tests/unit/*<filter>*.spec.luau`. The last line is `ALL LOCAL TESTS PASS` or `LOCAL TESTS FAILED`.
- **Push:** Studio must be in Edit mode.
  1. Run `python -I tools/push.py`.
  2. For each `.push/payload_N.luau` it prints, Read the file and call `mcp__Roblox_Studio__execute_luau` with `code` = the file's full text, `datamodel_type` = `"Edit"`, `studio_id` = STUDIO_ID. Expect `payload N/M: K change(s) applied`.
  3. When every payload is applied, run `python -I tools/push.py --ack`. If a payload fails, fix it and push again without `--ack`.
- **Run Studio specs:** Read `tools/studio/run_specs.luau` and pass its full text as `code` to `execute_luau` (`"Edit"`, STUDIO_ID). The last line is `ALL STUDIO SPECS PASS` or `STUDIO SPECS FAILED: n`. To run one spec, change `local ONLY: string? = nil` to, for example, `local ONLY: string? = "Death"` in the code you send (not in the file).
- **Run a Studio tool script:** Read `tools/studio/<name>.luau` and pass its full text as `code` to `execute_luau` (`"Edit"`, STUDIO_ID), unless the step says Play/Server.
- **Play checks:**
  - Start with `mcp__Roblox_Studio__start_stop_play` (`is_start: true`), then call `execute_luau` with `datamodel_type` `"Server"` or `"Client"`. Stop with `is_start: false`.
  - Each call can only yield about 10 s. Code keeps running after the call returns, so long checks run in a `task.spawn` and are read back later.
  - `execute_luau` has its own `require` cache: a module required there is a separate copy from the one the game's scripts use.
  - Never push or run Edit tool scripts while playing.
  - Studio-only hooks you can use:
    - `ServerStorage.RunDebug.{SimulateLeave, SimulateJoin, ForceDoor}`;
    - `workspace.Run` attribute `DebugForceAnomaly` (an anomaly id, used by the next new car);
    - `workspace.Run` attribute `DebugCarTime` (seconds, added in Task 1);
    - `workspace.Run` attribute `DebugRevealHold` (seconds, added in Task 6);
    - `PlayerScripts.Client.GunDebugFire` and `GunDebugAim` (Task 7).
- **Restart the run with a forced anomaly** (Server `execute_luau`, edit the two values):
  ```luau
  local run = workspace.Run
  run:SetAttribute("DebugForceAnomaly", "OverTurn")
  run:SetAttribute("DebugCarTime", nil)
  local dbg = game:GetService("ServerStorage").RunDebug
  dbg.SimulateLeave:Fire()
  task.wait(0.5)
  dbg.SimulateJoin:Fire()
  task.wait(2)
  return string.format("Car=%s Phase=%s DebugAnomaly=%s DebugFake=%s", tostring(run:GetAttribute("Car")),
  	tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("DebugAnomaly")), tostring(run:GetAttribute("DebugFake")))
  ```
  Expected: `Car=10 Phase=running DebugAnomaly=<the id> DebugFake=P<k>`.
- **Shoot a passenger through the real remote** (Client `execute_luau`). Set `WANT_FAKE`. The camera stays pinned on the target until the next call removes `"ShotCam"`.
  ```luau
  local Players = game:GetService("Players")
  local RS = game:GetService("ReplicatedStorage")
  local RunService = game:GetService("RunService")
  local WANT_FAKE = true
  local SHOTS = 1
  local player = Players.LocalPlayer
  local run = workspace.Run
  local car = run.Car
  local target
  for _, p in car.Passengers:GetChildren() do
  	if (p.Name == run:GetAttribute("DebugFake")) == WANT_FAKE and not p:GetAttribute("Dead") then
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
  local cam = workspace.CurrentCamera
  RunService:UnbindFromRenderStep("ShotCam")
  RunService:BindToRenderStep("ShotCam", Enum.RenderPriority.Last.Value, function()
  	local head = target:FindFirstChild("Head")
  	if head and player.Character and player.Character:FindFirstChild("Head") then
  		cam.CFrame = CFrame.lookAt(player.Character.Head.Position, head.Position)
  	end
  end)
  local head = player.Character.Head.Position
  for _ = 1, SHOTS do
  	RS.Remotes.Fire:FireServer(head, (box.Position - head).Unit)
  end
  task.wait(0.3)
  return string.format("shot %s (%s): Phase=%s Bullets=%s Fails=%s Dead=%s", target.Name, if WANT_FAKE then "fake" else "real",
  	tostring(run:GetAttribute("Phase")), tostring(player:GetAttribute("Bullets")), tostring(run:GetAttribute("Fails")),
  	tostring(target:GetAttribute("Dead")))
  ```
  Unpin afterwards with Client `game:GetService("RunService"):UnbindFromRenderStep("ShotCam") return "unpinned"`.
- **Screenshots:**
  1. In Edit, park the camera with `execute_luau` (set `workspace.CurrentCamera.CFrame`). In Play, use the ShotCam pin above or a step's own pin.
  2. Call `mcp__Roblox_Studio__screen_capture` with only `capture_id` and `studio_id`.
  3. Copy it with `bash tools/assets/latest_capture.sh <name> <session-id>`. The session id is the folder name in your scratchpad path (`.../claude/<hash>/<session-id>/scratchpad`). Without it the script may pick another session's capture (fixed in Task 4).
  4. Look at `assets/work/shots/<name>.jpg` with Read.
- **ForgeGUI:** call `generation_image` or `generation_sound_effect` with `delivery: {"mode": "direct"}`. Poll `generation_status` with the job id about every 30 s until it's complete, then take the file URL from the result.
- **Commit:** end every commit message with `-m "Co-Authored-By: Claude Opus 5.5 <[email]>"`.

## File Structure

| Path | Responsibility |
|---|---|
| `src/shared/HeartbeatCurve.luau` (new) | heartbeat interval and volume from the time left and the danger flag |
| `src/shared/SpasmCurve.luau` (new) | the seeded death-spasm jerks, per joint |
| `src/shared/RevealTimeline.luau` (new) | the fail sequence: screen cover and camera push, roll, drop, FOV over time |
| `src/client/HeartbeatClient.luau` (new) | plays the heartbeat from `workspace.Run` `Phase`, `TimeLeft`, `Danger` |
| `src/shared/Config.luau` | heartbeat, spasm, reveal and gun UI tunables, the new sounds; `WARN_AT` and `REVEAL_TIME` go |
| `src/shared/RunState.luau` | hidden timer (no warn event); optional per-car time for Studio checks |
| `src/shared/Pose.luau` | `baseRot`; the bases `Slumped`, `Collapsed`, `Lunge` |
| `src/shared/CarSpec.luau` | `FLOOR_SIT_HIP` |
| `src/server/RunSession.luau` | `Danger`, `CarStarted`, `FailedAt`, `DebugCarTime`; spasm death instead of shatter; no CAUTION |
| `src/server/CarBuilder.luau` | `collapse` (a shot standing commuter sits on the floor) |
| `src/server/Reveal.luau` | the new fail sequence on the server side |
| `src/server/AnomalyHost.luau` | comment only (`warn` now means "danger") |
| `src/client/Fx.luau` | `play(key, volume)`; the new reveal; no warning, shatter or flash |
| `src/client/PassengerVisuals.luau` | death face on `Dead`/`Reveal`; spasm, then slump or collapse |
| `src/client/GunClient.client.luau` | no HUD, rear sight, dry fire, gun put away during the fail |
| `src/client/Main.client.luau` | starts `HeartbeatClient` |
| `tools/studio/play_timeout_check.luau` (new) | Play check: every anomaly's car ends on its own, and the run comes back |
| `tools/studio/add_death_face.luau` (new) | puts the hidden `Head.DeathFace` decal on every commuter template |
| `tools/assets/make_death_face.py` + `test_make_death_face.py` (new) | ForgeGUI image → transparent death-face decal (+ upload) |
| `tools/assets/latest_capture.sh` | optional session id, so it can't pick another session's capture |
| `tests/unit/heartbeat.spec.luau`, `spasm.spec.luau`, `reveal_timeline.spec.luau` (new) | the three curves |
| `tests/unit/runstate.spec.luau`, `config.spec.luau` | hidden timer, new tunables and sounds |
| `tests/studio/Death.spec.luau` (new) | death and lunge poses, `baseRot`, `collapse`, hitboxes off |
| `tests/studio/Commuters.spec.luau` | `Head.DeathFace` on every template |
| `assets/manifest.json` | the new audio and image entries |

---

### Task 1: Prove the timer always ends the car

TJ reported that the 45 s countdown "sometimes doesn't work". The code has no visible clock: the server publishes `TimeLeft` and plays one warning at 10 s. This task adds what a check needs and runs every anomaly to a timeout twice. It ends with either PASS, or a real bug fixed with its own failing check.

**Files:**
- Modify: `src/shared/RunState.luau`, `tests/unit/runstate.spec.luau`
- Modify: `src/server/RunSession.luau`
- Create: `tools/studio/play_timeout_check.luau`

**Interfaces:**
- Consumes: M1's `RunState`, `RunSession`, and `ServerStorage.RunDebug.{SimulateLeave, SimulateJoin}`.
- Produces:
  - `RunState.startCar(self, now: number, carTime: number?)`, where `carTime` replaces `CAR_TIME` for that car.
  - `workspace.Run` attributes `CarStarted` (server `time()` at each car start) and `FailedAt` (server `time()` at each fail).
  - Studio-only `workspace.Run` attribute `DebugCarTime` (seconds, honoured by every new car).
  - `ServerStorage.RunDebug` attribute `TimeoutCheck` (the check's log).

- [ ] **Step 1: Write the failing unit test**

Add to `tests/unit/runstate.spec.luau`, just before `T.finish()`:
```luau
T.test("startCar takes a shorter car time for Studio checks", function()
	local s = RunState.new(Config)
	s:startCar(100, 8)
	T.eq(s:timeLeft(100), 8, "time left")
	local e = s:tick(107.9)
	T.ok(e[1] ~= "expired", "still running just before the shorter deadline")
	T.eq(s:tick(108)[1], "expired", "expires at the shorter deadline")
end)
```

- [ ] **Step 2: Run it to verify it fails**

Run: `bash tools/test.sh runstate`
Expected: `FAIL startCar takes a shorter car time for Studio checks: time left: expected 8, got 45`

- [ ] **Step 3: Implement the optional car time**

In `src/shared/RunState.luau` replace the head of `startCar`:
```luau
function RunState.startCar(self: RunState, now: number)
	assert(self.phase == "idle", "startCar from phase " .. self.phase)
	self.phase = "running"
	self.deadline = now + self.config.CAR_TIME
```
with:
```luau
-- carTime replaces CAR_TIME for this car (Studio checks only; the run always passes nil in a live game)
function RunState.startCar(self: RunState, now: number, carTime: number?)
	assert(self.phase == "idle", "startCar from phase " .. self.phase)
	self.phase = "running"
	self.deadline = now + (carTime or self.config.CAR_TIME)
```

- [ ] **Step 4: Run it to verify it passes**

Run: `bash tools/test.sh runstate`
Expected: no `FAIL` lines, then `ALL LOCAL TESTS PASS`.

- [ ] **Step 5: Publish when each car starts and fails, and honour DebugCarTime**

In `src/server/RunSession.luau`, inside `RunSession:startCar()`, replace:
```luau
	self:placeCharacter()
	self.state:startCar(time())
	self:publish()
```
with:
```luau
	self:placeCharacter()
	-- Studio only: Run attribute DebugCarTime = seconds shortens every new car (tools/studio/play_timeout_check.luau)
	local debugTime = if RunService:IsStudio() then self.runFolder:GetAttribute("DebugCarTime") else nil
	self.state:startCar(time(), if type(debugTime) == "number" and debugTime > 0 then debugTime else nil)
	self.runFolder:SetAttribute("CarStarted", time())
	self:publish()
```
In `RunSession:fail()`, directly after `self.runFolder:SetAttribute("LastFail", reason)`, add:
```luau
	self.runFolder:SetAttribute("FailedAt", time())
```

- [ ] **Step 6: Write the Play check**

`tools/studio/play_timeout_check.luau`:
```luau
-- tools/studio/play_timeout_check.luau: proves the hidden timer always ends a car. Run it while playing, as
-- execute_luau code with datamodel_type "Server" (Metro Anomaly id).
--   MODE "start" begins the check in the background and returns at once.
--   MODE "read" returns the log so far.
-- For every anomaly it restarts the run with that anomaly forced and CAR_TIME s cars, then does nothing. Each round
-- checks that the car fails by itself in time and that the run is back at a running car 10 soon after. The last log
-- line is TIMEOUT CHECK PASS or TIMEOUT CHECK FAILED: n.
local MODE = "start"
local CAR_TIME = 8
local ROUNDS = 2
local RESTART_LIMIT = 7 -- seconds from a fail to the next running car (the fail sequence takes about 2.5 s)
assert(game.PlaceId == 129381669307387, "timeout check refused: this is not the Metro Anomaly [HORRROR] place")
local RS = game:GetService("ReplicatedStorage")
local SS = game:GetService("ServerStorage")
local dbg = SS:WaitForChild("RunDebug")
local run = workspace:WaitForChild("Run")

if MODE == "read" then
	return dbg:GetAttribute("TimeoutCheck") or "not started"
end

local lines, failures = {}, 0
local function log(s: string)
	table.insert(lines, s)
	dbg:SetAttribute("TimeoutCheck", table.concat(lines, "\n"))
end
local function waitFor(limit: number, pred: () -> boolean): boolean
	local t0 = os.clock()
	while os.clock() - t0 < limit do
		if pred() then
			return true
		end
		task.wait(0.1)
	end
	return pred()
end

dbg:SetAttribute("TimeoutCheck", nil)
task.spawn(function()
	local ids = {}
	for _, m in RS.Shared.Anomalies:GetChildren() do
		if m:IsA("ModuleScript") then
			table.insert(ids, m.Name)
		end
	end
	table.sort(ids)
	log(string.format("timeout check: %d anomalies, %d s cars, %d rounds each", #ids, CAR_TIME, ROUNDS))
	run:SetAttribute("DebugCarTime", CAR_TIME)
	for _, id in ids do
		run:SetAttribute("DebugForceAnomaly", id)
		dbg.SimulateLeave:Fire()
		task.wait(0.5)
		dbg.SimulateJoin:Fire()
		for round = 1, ROUNDS do
			local okStart = waitFor(RESTART_LIMIT, function()
				return run:GetAttribute("Phase") == "running" and run:GetAttribute("DebugAnomaly") == id
			end)
			local started = run:GetAttribute("CarStarted")
			local fails = run:GetAttribute("Fails") or 0
			if not okStart then
				failures += 1
				log(string.format("FAIL %s round %d: no running car (Phase=%s Car=%s)", id, round,
					tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("Car"))))
				break
			end
			local okFail = waitFor(CAR_TIME + 3, function()
				return (run:GetAttribute("Fails") or 0) > fails
			end)
			local took = (run:GetAttribute("FailedAt") or 0) - (started or 0)
			local reason = run:GetAttribute("LastFail")
			if not okFail then
				failures += 1
				log(string.format("FAIL %s round %d: the car never failed (Phase=%s TimeLeft=%s)", id, round,
					tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("TimeLeft"))))
				break
			elseif took > CAR_TIME + 0.3 or (reason ~= "timeout" and reason ~= "caught") then
				failures += 1
				log(string.format("FAIL %s round %d: failed after %.1f s with %s", id, round, took, tostring(reason)))
			else
				log(string.format("ok %s round %d: %s after %.1f s", id, round, tostring(reason), took))
			end
			local okBack = waitFor(RESTART_LIMIT, function()
				return run:GetAttribute("Phase") == "running" and run:GetAttribute("CarStarted") ~= started
			end)
			if not okBack or run:GetAttribute("Car") ~= 10 then
				failures += 1
				log(string.format("FAIL %s round %d: not back at a running car 10 (Phase=%s Car=%s)", id, round,
					tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("Car"))))
				break
			end
		end
	end
	run:SetAttribute("DebugCarTime", nil)
	run:SetAttribute("DebugForceAnomaly", nil)
	log(if failures == 0 then "TIMEOUT CHECK PASS" else ("TIMEOUT CHECK FAILED: " .. failures))
end)
return "timeout check started; read it with MODE = \"read\""
```

- [ ] **Step 7: Push and run it**

1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. Push, then run the Studio specs. Expected: `ALL STUDIO SPECS PASS`.
3. Start Play. Wait about 5 s.
4. Run `tools/studio/play_timeout_check.luau` as Server code. Expected: `timeout check started; ...`.
5. About every 10 s, send the same file with `local MODE = "start"` changed to `local MODE = "read"`.

The check takes about 3 minutes for 6 anomalies. Expected final log: 12 `ok <id> round <n>: timeout after <7.9-8.3> s` lines (Stand Up may say `caught`), then `TIMEOUT CHECK PASS`. Also call `mcp__Roblox_Studio__get_console_output`. Expected: no lines from `[RunSession]`, `[AnomalyHost]` or `[PassengerVisuals]`, and no script errors.

- [ ] **Step 8: Act on the result**

- **If any line says `FAIL`:** stop and use superpowers:systematic-debugging on that anomaly.
  1. Reproduce it by forcing that id with the restart snippet and `DebugCarTime` 8.
  2. Read `get_console_output`, and find the cause in `RunSession`, `Reveal`, `RunState` or the anomaly.
  3. Write a check that fails because of it. That's a `runstate.spec` test if the cause is in `RunState`; otherwise this script's log already fails.
  4. Fix the cause and run Step 7 again until it passes.
  5. Ledger the cause as `Task 1: Ruling: countdown bug was <cause> — <fix> — <cost if wrong>`.
- **If it says `TIMEOUT CHECK PASS`:** ledger `Task 1: Ruling: the timer ends every car in Play; TJ's "countdown doesn't work" is most likely the single 10 s warning being easy to miss with no clock on screen; Task 3's heartbeat replaces it — cost if wrong: the real bug stays and the final report asks TJ what he saw`.

Stop Play.

- [ ] **Step 9: Commit**

```bash
git add src/shared/RunState.luau tests/unit/runstate.spec.luau src/server/RunSession.luau tools/studio/play_timeout_check.luau
git commit -m "test: Play check that the timer ends every anomaly's car; CarStarted, FailedAt and DebugCarTime" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 2: The new sounds

TJ said the gunshot doesn't sound real and that there are too many sounds. This task brings in the short list: a real gunshot, a heartbeat, a door clunk, a dry-fire click and one new sting with no ceramic crack in it. The old warning, shatter and chime keys stay until their last users go (Tasks 3 and 5).

**Files:**
- Modify: `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/client/Fx.luau`, `assets/manifest.json`

**Interfaces:**
- Consumes: `tools/assets/upload_audio.py`, `tools/assets/grant_asset_use.py` (M1).
- Produces:
  - `Config.SOUNDS` keys `gunshot`, `heartbeat`, `door`, `dryfire`, `reveal` (the sting), all `rbxassetid://<n>`, each with a `Config.SOUND_VOLUME` entry;
  - `Fx.play(key: string, volume: number?)`, where `volume` multiplies `SOUND_VOLUME[key]`.

- [ ] **Step 1: Write the failing config test**

In `tests/unit/config.spec.luau`, replace the list in the test "sound keys exist and hold strings":
```luau
	for _, key in { "gunshot", "warning", "reveal", "shatter", "chime" } do
```
with:
```luau
	for _, key in { "gunshot", "heartbeat", "door", "dryfire", "reveal" } do
```

- [ ] **Step 2: Run it to verify it fails**

Run: `bash tools/test.sh config`
Expected: `FAIL sound keys exist and hold strings: SOUNDS.heartbeat: expected "string", got nil`

- [ ] **Step 3: Find a real gunshot in the Creator Store**

1. Load `mcp__Roblox_Studio__search_asset` with ToolSearch (`select:mcp__Roblox_Studio__search_asset`).
2. Search Audio for `pistol gunshot`, then `handgun shot` if needed.
3. Take the first result that:
   - is made by Roblox or a verified creator;
   - is 0.4-3 s long;
   - names a single pistol or handgun shot (not automatic, not silenced, not cartoon, not a reload).
4. Check that it plays in this place with Edit `execute_luau`, putting the id in:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local p = Instance.new("AudioPlayer")
p.Asset = "rbxassetid://<id>"
p.Parent = game:GetService("SoundService")
local t0 = os.clock()
while not p.IsReady and os.clock() - t0 < 8 do
	task.wait(0.2)
end
local out = string.format("ready=%s length=%.2f", tostring(p.IsReady), p.TimeLength)
p:Destroy()
return out
```
Expected: `ready=true length=<0.4-3>`. If it isn't ready, try the next result.

If none of the first 10 works, generate it instead: `generation_sound_effect`, request_id `pl-m15-sfx-gunshot-1`, audio_category `combat`, duration_seconds 1.5, prompt *"A single real 9 mm pistol shot recorded close up inside a small steel subway carriage: a hard, loud, dry crack with a sharp transient and a short, tight metallic slap-back echo from the walls and windows. Realistic field recording, not cinematic. No music, no voices, no reload, no shell casing."* Then upload and grant it with the others in Step 5.

- [ ] **Step 4: Generate the other four with ForgeGUI**

Make four `mcp__cb546e94-0505-4d73-be5a-74db247c1789__generation_sound_effect` calls with `delivery: {"mode": "direct"}`, `count: 1`:

| request_id | audio_category | duration_seconds | prompt |
|---|---|---|---|
| `pl-m15-sfx-heartbeat-1` | ambience | 1 | One single human heartbeat, a deep, muffled lub-dub thump heard from inside the chest, close and low, then silence. Nothing else, no music, no voices. |
| `pl-m15-sfx-door-1` | ui | 1.2 | A heavy metal latch unlocking on an old subway carriage's connecting door: one solid mechanical clunk and a short rattle. No hiss, no chime, no voices. |
| `pl-m15-sfx-dryfire-1` | combat | 0.5 | An empty pistol's hammer falling on an empty chamber: one small, dry, metallic click, very close. Nothing else. |
| `pl-m15-sfx-sting-1` | combat | 2 | A sudden horror jump-scare sting: a deep impact boom with a sharp dissonant violin screech and a short wet guttural breath. Very loud attack, short tail. No ceramic or glass sounds, no cracking, no voices. |

Poll each job until it's complete and note each MP3 URL.

- [ ] **Step 5: Upload, grant and wait for moderation**

```bash
python -I tools/assets/upload_audio.py heartbeat="<heartbeat url>" door="<door url>" dryfire="<dryfire url>" reveal="<sting url>"
python -I tools/assets/grant_asset_use.py 10777093932 <heartbeat id> <door id> <dryfire id> <reveal id>
```
Expected: four `{"name": ..., "assetId": ...}` lines, then one granted line per id. If the gunshot came from ForgeGUI, add `gunshot="<url>"` to the first command and its id to the second. Roblox moderates new audio for about 3 minutes; do Steps 6-7 meanwhile.

- [ ] **Step 6: Point Config at the new sounds and let Fx scale a volume**

In `src/shared/Config.luau`, replace the `SOUNDS` and `SOUND_VOLUME` entries (and their comment) with:
```luau
	-- audio (spec §7: few sounds). warning, shatter and chime go with their last users (Tasks 3 and 5)
	SOUNDS = {
		gunshot = "rbxassetid://<gunshot id>",
		heartbeat = "rbxassetid://<heartbeat id>",
		door = "rbxassetid://<door id>",
		dryfire = "rbxassetid://<dryfire id>",
		reveal = "rbxassetid://<sting id>",
		warning = "rbxassetid://83692602813041",
		shatter = "rbxassetid://81525896326329",
		chime = "rbxassetid://111896266584613",
	},
	SOUND_VOLUME = { gunshot = 1.4, heartbeat = 1.6, door = 1, dryfire = 0.9, reveal = 2, warning = 1.5, shatter = 1.2, chime = 1 },
```
In `src/client/Fx.luau`, replace `Fx.play`:
```luau
function Fx.play(key: string)
	ensure()
	local p = sounds[key]
	if p then
		p.TimePosition = 0
		p:Play()
	end
end
```
with:
```luau
-- volume (optional) scales SOUND_VOLUME[key]: the heartbeat fades in this way
function Fx.play(key: string, volume: number?)
	ensure()
	local p = sounds[key]
	if p then
		p.Volume = (Config.SOUND_VOLUME[key] or 1) * (volume or 1)
		p.TimePosition = 0
		p:Play()
	end
end
```

- [ ] **Step 7: Run the tests to verify they pass**

Run: `bash tools/test.sh`
Expected: `ALL LOCAL TESTS PASS`. The "every placeholder sound has an uploaded id" test also proves that no `<...>` is left in `SOUNDS`.

- [ ] **Step 8: Check that every sound loads in Play**

Push, run the Studio specs (expect `ALL STUDIO SPECS PASS`), start Play, wait 5 s. Then run Client `execute_luau`:
```luau
local out = {}
for _, p in game:GetService("SoundService"):GetChildren() do
	if p:IsA("AudioPlayer") and string.sub(p.Name, 1, 3) == "Fx_" then
		table.insert(out, string.format("%s ready=%s %.2fs", p.Name, tostring(p.IsReady), p.TimeLength))
	end
end
table.sort(out)
return table.concat(out, "\n")
```
Expected: a line for each of `Fx_door`, `Fx_dryfire`, `Fx_gunshot`, `Fx_heartbeat`, `Fx_reveal` (and the three old ones), all `ready=true`. If a new one says `ready=false`, moderation isn't done: wait 2 minutes and run it again. Stop Play.

- [ ] **Step 9: Record and commit**

In `assets/manifest.json` under `"audio"`:
- add `heartbeat`, `door`, `dryfire` in the same shape as the existing entries (`assetId`, `forgeJob`, `prompt`);
- replace `gunshot` with `{"assetId": <id>, "source": "Creator Store", "creator": "<creator>", "title": "<title>"}`, or with the ForgeGUI shape if it was generated;
- replace `reveal` with the new sting's entry.

```bash
git add src/shared/Config.luau tests/unit/config.spec.luau src/client/Fx.luau assets/manifest.json
git commit -m "feat: real gunshot, heartbeat, door clunk, dry-fire click and a new sting" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 3: The hidden timer and the heartbeat

**Files:**
- Create: `src/shared/HeartbeatCurve.luau`, `tests/unit/heartbeat.spec.luau`, `src/client/HeartbeatClient.luau`
- Modify: `src/shared/Config.luau`, `src/shared/RunState.luau`, `tests/unit/runstate.spec.luau`, `tests/unit/config.spec.luau`
- Modify: `src/server/RunSession.luau`, `src/server/AnomalyHost.luau` (comment), `src/client/Fx.luau`, `src/client/Main.client.luau`

**Interfaces:**
- Consumes: `Fx.play(key, volume?)` and `Config.SOUNDS.heartbeat` (Task 2); `RunState.startCar(now, carTime?)` (Task 1).
- Produces:
  - `HeartbeatCurve.at(timeLeft: number, danger: boolean, cfg) -> { interval: number, volume: number }?`;
  - `Config.HEARTBEAT_AT`, `HEARTBEAT_SLOW`, `HEARTBEAT_FAST`, `HEARTBEAT_QUIET`;
  - `RunState:tick` returns only `"expired"`;
  - `workspace.Run` attribute `TimeLeft` (seconds to 0.1) and `Danger` (boolean, set by an anomaly's `ctx.warn()`, cleared on every car start, clear and fail);
  - `HeartbeatClient.start()`, with a Studio-only attribute `Beats` on the module counting beats.

- [ ] **Step 1: Write the failing tests**

`tests/unit/heartbeat.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local HeartbeatCurve = require("../../src/shared/HeartbeatCurve")

T.test("calm while there is time", function()
	T.eq(HeartbeatCurve.at(30, false, Config), nil, "30 s left")
	T.eq(HeartbeatCurve.at(Config.HEARTBEAT_AT + 0.01, false, Config), nil, "just above HEARTBEAT_AT")
end)

T.test("starts slow and quiet at HEARTBEAT_AT", function()
	local b = HeartbeatCurve.at(Config.HEARTBEAT_AT, false, Config)
	T.ok(b, "beats at HEARTBEAT_AT")
	T.near(b.interval, Config.HEARTBEAT_SLOW, 1e-9, "interval")
	T.near(b.volume, Config.HEARTBEAT_QUIET, 1e-9, "volume")
end)

T.test("speeds up and gets louder as time runs out", function()
	local last = HeartbeatCurve.at(Config.HEARTBEAT_AT, false, Config)
	for t = Config.HEARTBEAT_AT - 1, 0, -1 do
		local b = HeartbeatCurve.at(t, false, Config)
		T.ok(b.interval < last.interval, "interval shrinks at " .. t)
		T.ok(b.volume > last.volume, "volume grows at " .. t)
		last = b
	end
	T.near(last.interval, Config.HEARTBEAT_FAST, 1e-9, "fast at the deadline")
	T.near(last.volume, 1, 1e-9, "full volume at the deadline")
end)

T.test("past the deadline it stays at full speed", function()
	local b = HeartbeatCurve.at(-2, false, Config)
	T.near(b.interval, Config.HEARTBEAT_FAST, 1e-9, "interval")
	T.near(b.volume, 1, 1e-9, "volume")
end)

T.test("danger races at once, whatever the time", function()
	local b = HeartbeatCurve.at(40, true, Config)
	T.near(b.interval, Config.HEARTBEAT_FAST, 1e-9, "interval")
	T.near(b.volume, 1, 1e-9, "volume")
end)

T.finish()
```
In `tests/unit/runstate.spec.luau`, replace the whole test `"warns once at WARN_AT, then expires"` with:
```luau
T.test("the timer is hidden: the only event is expired at the deadline", function()
	local s = running(0)
	for _, now in { 1, 30, 35, 40, 44.9 } do
		T.eq(#s:tick(now), 0, "no event at " .. now)
	end
	local e = s:tick(45)
	T.eq(e[1], "expired", "expired at the deadline")
	T.eq(#e, 1, "nothing else")
	T.eq(s.phase, "failed", "phase")
	T.eq(s.failReason, "timeout", "reason")
	T.eq(#s:tick(46), 0, "no events after failing")
end)
```
In `tests/unit/config.spec.luau`, replace the line:
```luau
	T.ok(Config.WARN_AT > 0 and Config.WARN_AT < Config.CAR_TIME, "warning plays before time runs out")
```
with:
```luau
	T.eq(Config.WARN_AT, nil, "no warning: the timer is hidden, the heartbeat is its only voice")
	T.ok(Config.HEARTBEAT_AT > 0 and Config.HEARTBEAT_AT < Config.CAR_TIME, "the heartbeat starts before time runs out")
	T.ok(Config.HEARTBEAT_FAST < Config.HEARTBEAT_SLOW, "it speeds up")
	T.ok(Config.HEARTBEAT_QUIET > 0 and Config.HEARTBEAT_QUIET < 1, "it fades in")
```

- [ ] **Step 2: Run them to verify they fail**

Run: `bash tools/test.sh`
Expected:
- `heartbeat.spec` fails to require `HeartbeatCurve`;
- `runstate.spec`: `FAIL the timer is hidden...: no event at 35: expected 0, got 1`;
- `config.spec`: `FAIL run length and timer match the spec: no warning...`.

The last line is `LOCAL TESTS FAILED`.

- [ ] **Step 3: Write HeartbeatCurve**

`src/shared/HeartbeatCurve.luau`:
```luau
--!strict
-- The hidden timer's only voice (spec §4): how fast and loud the heart beats for the time left. Pure, so Lune tests
-- it; HeartbeatClient plays it from the Run folder's TimeLeft and Danger attributes.
local HeartbeatCurve = {}

export type Beat = { interval: number, volume: number }

-- nil while the heart is calm. danger (an attacker is up) races at once, whatever the time.
function HeartbeatCurve.at(timeLeft: number, danger: boolean, cfg: any): Beat?
	if danger then
		return { interval = cfg.HEARTBEAT_FAST, volume = 1 }
	end
	if timeLeft > cfg.HEARTBEAT_AT then
		return nil
	end
	local k = math.clamp(1 - timeLeft / cfg.HEARTBEAT_AT, 0, 1) -- 0 when it starts, 1 at the deadline
	return {
		interval = cfg.HEARTBEAT_SLOW + (cfg.HEARTBEAT_FAST - cfg.HEARTBEAT_SLOW) * k,
		volume = cfg.HEARTBEAT_QUIET + (1 - cfg.HEARTBEAT_QUIET) * k,
	}
end

return HeartbeatCurve
```

- [ ] **Step 4: Hide the timer in Config and RunState**

In `src/shared/Config.luau`, delete the line `WARN_AT = 10, -- seconds left when the warning plays, before the fake attacks` and add after the `CAR_TIME` line:
```luau
	HEARTBEAT_AT = 15, -- seconds left when the heartbeat fades in (the timer is hidden: spec §4)
	HEARTBEAT_SLOW = 0.9, -- seconds between beats when it starts
	HEARTBEAT_FAST = 0.38, -- seconds between beats at the deadline, and while an attacker is up
	HEARTBEAT_QUIET = 0.35, -- volume when it starts (1 at the deadline)
```
In the same file:
- delete the `warning = "rbxassetid://83692602813041",` line from `SOUNDS`;
- delete `warning = 1.5, ` from `SOUND_VOLUME`;
- change the audio comment to `-- audio (spec §7: few sounds). shatter and chime go with their last user (Task 5)`.

In `src/shared/RunState.luau`:
- delete `warned = false,` in `RunState.new`, `self.warned = false` in `startCar`, and `self.warned = false` in `reset`;
- in `tick`, delete the whole block that starts `if not self.warned and self.deadline - now <= self.config.WARN_AT then` (through its `end`);
- change the comment above `tick` to `-- returns the events this tick produced: only "expired" (the timer is hidden; the client's heartbeat reads TimeLeft)`.

- [ ] **Step 5: Run the tests to verify they pass**

Run: `bash tools/test.sh`
Expected: `ALL LOCAL TESTS PASS`. Then `grep -rn "warned\|WARN_AT" src tests/unit` prints only the `config.spec` line `T.eq(Config.WARN_AT, nil, ...)`.

- [ ] **Step 6: The server publishes the time left and the danger flag, with no CAUTION**

In `src/server/RunSession.luau`:

1. In `publish`, replace `f:SetAttribute("TimeLeft", math.ceil(self.state:timeLeft(time())))` with:
   ```luau
   	f:SetAttribute("TimeLeft", math.ceil(self.state:timeLeft(time()) * 10) / 10)
   ```
2. In `startCar`, directly after `self.current = cur`, add:
   ```luau
   	self.runFolder:SetAttribute("Danger", false)
   ```
3. In `startCar`, replace the ctx `warn = function() ... end,` entry with:
   ```luau
   		-- an attacker is up: the heartbeat races (spec §4); no sound or LED of its own
   		warn = function()
   			if token == self.token and self.state.phase == "running" then
   				self.runFolder:SetAttribute("Danger", true)
   			end
   		end,
   ```
4. Replace `RunSession:onTick` with:
   ```luau
   function RunSession:onTick(now: number)
   	if not self.busy then
   		for _, event in self.state:tick(now) do
   			if event == "expired" then
   				self:fail("timeout")
   			end
   		end
   	end
   	self:publish()
   end
   ```
5. Add `self.runFolder:SetAttribute("Danger", false)` in three places:
   - in `clearCar`, after `cur.fake = nil`;
   - in `fail`, after `self.runFolder:SetAttribute("FailedAt", time())`;
   - in `destroy`, after `self.runFolder:SetAttribute("Phase", "idle")`.

In `src/server/AnomalyHost.luau`, change the comment above `function ctx.warn()` to `-- an attacker is up: the run sets Danger and the player's heartbeat races`.

- [ ] **Step 7: The client plays the heartbeat; the warning pulse goes**

`src/client/HeartbeatClient.luau`:
```luau
--!nonstrict
-- The hidden timer's only voice (spec §4): a heartbeat that fades in HEARTBEAT_AT s before the fake attacks and speeds
-- up to the deadline, or races at once while an attacker is up (Run attribute Danger). Only in a running car.
-- Studio only: the module's attribute Beats counts the beats played (Play checks).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local HeartbeatCurve = require(Shared:WaitForChild("HeartbeatCurve"))
local Fx = require(script.Parent:WaitForChild("Fx"))

local HeartbeatClient = {}

function HeartbeatClient.start()
	local run = workspace:WaitForChild("Run")
	local nextBeat = 0
	local studio = RunService:IsStudio()
	RunService.Heartbeat:Connect(function()
		local beat = nil
		if run:GetAttribute("Phase") == "running" then
			beat = HeartbeatCurve.at(run:GetAttribute("TimeLeft") or 0, run:GetAttribute("Danger") == true, Config)
		end
		if not beat then
			nextBeat = 0
			return
		end
		local now = os.clock()
		if now >= nextBeat then
			Fx.play("heartbeat", beat.volume)
			nextBeat = now + beat.interval
			if studio then
				script:SetAttribute("Beats", (script:GetAttribute("Beats") or 0) + 1)
			end
		end
	end)
end

return HeartbeatClient
```
In `src/client/Main.client.luau`:
- after `local PassengerVisuals = require(Client:WaitForChild("PassengerVisuals"))` add `local HeartbeatClient = require(Client:WaitForChild("HeartbeatClient"))`;
- after `PassengerVisuals.start()` add `HeartbeatClient.start()`;
- change the first comment to `-- Client entry point: effects from the server (Remotes.Fx), the commuter visuals and the heartbeat.`

In `src/client/Fx.luau`:
- change `local gui, black, white, red, msg` to `local gui, black, white, msg`;
- delete the line `red = frame("Warning", Color3.fromRGB(170, 0, 0), 1)`;
- delete the whole `function Fx.warning() ... end`;
- in `Fx.handle`, delete the two lines `elseif kind == "warning" then` and `Fx.warning()`;
- remove `the warning pulse, ` from the header comment;
- remove ` | ("warning")` from the `Remotes.Fx` comment above `Fx.handle`.

- [ ] **Step 8: Run all checks**

1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. `grep -rn "CAUTION\|Fx.warning\|\"warning\")" src` prints nothing.
3. Push, then run the Studio specs. Expected: `ALL STUDIO SPECS PASS`.

- [ ] **Step 9: Play check: the heartbeat only in the last 15 s, faster with danger, silent after a kill (Review Focus 4)**

1. Start Play. Run the restart snippet with `"OverTurn"` and `run:SetAttribute("DebugCarTime", 25)` (in place of `nil`).
2. Client `execute_luau`:
   ```luau
   local hb = game:GetService("Players").LocalPlayer.PlayerScripts.Client.HeartbeatClient
   hb:SetAttribute("Beats", 0)
   task.wait(4)
   return string.format("TimeLeft=%s Beats=%s", tostring(workspace.Run:GetAttribute("TimeLeft")), tostring(hb:GetAttribute("Beats")))
   ```
   Expected: `TimeLeft=<17-20> Beats=0` (calm while more than 15 s are left).
3. Client:
   ```luau
   local hb = game:GetService("Players").LocalPlayer.PlayerScripts.Client.HeartbeatClient
   task.wait(9)
   return string.format("TimeLeft=%s Beats=%s", tostring(workspace.Run:GetAttribute("TimeLeft")), tostring(hb:GetAttribute("Beats")))
   ```
   Expected: `TimeLeft=<8-11> Beats=<4-10>`.
4. Run the shoot snippet (`WANT_FAKE = true`). Expected: `Phase=cleared`.
5. Client:
   ```luau
   local hb = game:GetService("Players").LocalPlayer.PlayerScripts.Client.HeartbeatClient
   local before = hb:GetAttribute("Beats")
   task.wait(3)
   return string.format("Phase=%s Beats %s -> %s", tostring(workspace.Run:GetAttribute("Phase")), tostring(before), tostring(hb:GetAttribute("Beats")))
   ```
   Expected: `Phase=cleared Beats <n> -> <n>` (silent after the kill).
6. Unpin the camera. Run the restart snippet with `"StandUp"` and `DebugCarTime` 40, then Client:
   ```luau
   local hb = game:GetService("Players").LocalPlayer.PlayerScripts.Client.HeartbeatClient
   hb:SetAttribute("Beats", 0)
   task.wait(9)
   local run = workspace.Run
   return string.format("TimeLeft=%s Danger=%s Beats=%s", tostring(run:GetAttribute("TimeLeft")), tostring(run:GetAttribute("Danger")), tostring(hb:GetAttribute("Beats")))
   ```
   Expected: `TimeLeft=<27-31> Danger=true Beats=<5-12>`. It stood at about 6 s, and the heart races although lots of time is left.
7. Server `workspace.Run:SetAttribute("DebugCarTime", nil) workspace.Run:SetAttribute("DebugForceAnomaly", nil) return "cleared"`. Stop Play.

- [ ] **Step 10: Commit**

```bash
git add src/shared/HeartbeatCurve.luau tests/unit/heartbeat.spec.luau src/client/HeartbeatClient.luau src/shared/Config.luau src/shared/RunState.luau tests/unit/runstate.spec.luau tests/unit/config.spec.luau src/server/RunSession.luau src/server/AnomalyHost.luau src/client/Fx.luau src/client/Main.client.luau
git commit -m "feat: hidden timer: a heartbeat in the last 15 s (racing while an attacker is up) replaces the warning and CAUTION" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 4: The death face

**Files:**
- Create: `tools/assets/make_death_face.py`, `tools/assets/test_make_death_face.py`, `tools/studio/add_death_face.luau`
- Modify: `tests/studio/Commuters.spec.luau`, `src/client/PassengerVisuals.luau`, `tools/assets/latest_capture.sh`, `assets/manifest.json`

**Interfaces:**
- Consumes: the commuter templates `ServerStorage.Assets.Commuters.Commuter_{A,B,C}`, each with `Head.FrontCue` (M1).
- Produces:
  - a `Head.DeathFace` Decal on every template (Face Front, Transparency 1, ZIndex 2, image set);
  - client rule: `DeathFace` shows and `FrontCue` hides while the rig's attribute `Dead` or `Reveal` is true;
  - `make_death_face.build(img) -> RGBA image` of `CANVAS` (512x940), with `FEATURE_BOX`;
  - `latest_capture.sh <name> [session-id]`.

- [ ] **Step 1: Write the failing Python test**

`tools/assets/test_make_death_face.py`:
```python
"""Tests for make_death_face.build: dark features (and what they enclose) become an opaque overlay placed in the face
area of the head canvas; the porcelain stays clear."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_death_face as mdf  # noqa: E402


def synthetic():
    im = Image.new("RGB", (600, 800), (238, 238, 236))
    d = ImageDraw.Draw(im)
    d.ellipse((170, 260, 260, 340), fill=(12, 10, 10))  # left socket
    d.ellipse((340, 260, 430, 340), fill=(12, 10, 10))  # right socket
    d.ellipse((205, 290, 225, 310), fill=(230, 225, 210))  # an eye glint inside the left socket
    d.ellipse((200, 470, 400, 600), fill=(15, 8, 8))  # mouth
    d.rectangle((230, 480, 370, 505), fill=(240, 236, 220))  # teeth inside the mouth
    d.point((40, 700), fill=(20, 20, 20))  # a lone dark speck on the porcelain: noise, not a feature
    return im


def main():
    out = mdf.build(synthetic())
    assert out.size == mdf.CANVAS, out.size
    a = out.getchannel("A")
    W, H = mdf.CANVAS
    fl, ft, fr, fb = (round(mdf.FEATURE_BOX[0] * W), round(mdf.FEATURE_BOX[1] * H),
                      round(mdf.FEATURE_BOX[2] * W), round(mdf.FEATURE_BOX[3] * H))
    l, t, r, b = a.getbbox()
    assert l >= fl - 2 and t >= ft - 2 and r <= fr + 2 and b <= fb + 2, ((l, t, r, b), (fl, ft, fr, fb))
    # features span 170..430 x 260..600 in the source; map source points onto the output bbox
    sx, sy = (r - l) / (430 - 170), (b - t) / (600 - 260)
    tx, ty = round(l + (300 - 170) * sx), round(t + (492 - 260) * sy)
    assert a.getpixel((tx, ty)) > 200, ("teeth are opaque", a.getpixel((tx, ty)))
    assert sum(out.getpixel((tx, ty))[:3]) > 500, ("teeth keep their colour", out.getpixel((tx, ty)))
    nose = (round(l + (300 - 170) * sx), round(t + (420 - 260) * sy))
    assert a.getpixel(nose) == 0, ("the porcelain between eyes and mouth stays clear", a.getpixel(nose))
    assert a.getpixel((5, 5)) == 0, "corners stay clear"
    print("test_make_death_face: ok")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run it to verify it fails**

Run: `python -I tools/assets/test_make_death_face.py`
Expected: `ModuleNotFoundError: No module named 'make_death_face'`

- [ ] **Step 3: Write the converter**

`tools/assets/make_death_face.py`:
```python
"""Turn a ForgeGUI front view of the death face (dark eye sockets with a glint of a real eye, a too-wide mouth with
teeth, on white porcelain) into the DeathFace decal: only the dark features and what they enclose, on a transparent
canvas sized for the front of a commuter head (the same canvas as the FrontCue).

usage: python -I tools/assets/make_death_face.py <source png> <out png> [--crop l,t,r,b] [--upload <name>]
  --crop: fractions of the source to keep first, if the image has dark junk outside the face

Dark pixels (luminance at or under DARK) are the features. Lone specks are dropped (an opening). Light holes the dark
encloses (teeth, the eye glint) are kept with their colour (a fill from the border finds them). The features'
bounding box is fitted into FEATURE_BOX on the canvas, keeping its proportions.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

CANVAS = (512, 940)  # head box front, width:height ~0.545 (same as make_front_cue.py)
FEATURE_BOX = (0.16, 0.30, 0.84, 0.80)  # where the features may sit on the canvas (left, top, right, bottom fractions)
DARK = 90  # luminance at or under this is a feature
SPECK = 5  # opening size in source pixels: dark specks smaller than this are noise
EDGE_BLUR = 1.5


def feature_mask(rgb: Image.Image) -> Image.Image:
    dark = rgb.convert("L").point(lambda v: 255 if v <= DARK else 0)
    dark = dark.filter(ImageFilter.MinFilter(SPECK)).filter(ImageFilter.MaxFilter(SPECK))
    if dark.getpixel((0, 0)) != 0:
        raise SystemExit("the source's top-left corner is dark: crop the image to the face first (--crop)")
    filled = dark.copy()
    ImageDraw.floodfill(filled, (0, 0), 128)  # everything reachable from the border is porcelain or background
    return filled.point(lambda v: 0 if v == 128 else 255)  # features plus the holes they enclose


def build(src: Image.Image) -> Image.Image:
    rgb = src.convert("RGB")
    mask = feature_mask(rgb)
    box = mask.getbbox()
    if box is None:
        raise SystemExit("no dark features found: is this the death face image?")
    feat = rgb.crop(box)
    alpha = mask.crop(box).filter(ImageFilter.GaussianBlur(EDGE_BLUR))
    W, H = CANVAS
    l, t, r, b = FEATURE_BOX
    bw, bh = (r - l) * W, (b - t) * H
    scale = min(bw / feat.width, bh / feat.height)
    size = (max(1, round(feat.width * scale)), max(1, round(feat.height * scale)))
    layer = feat.resize(size, Image.LANCZOS).convert("RGBA")
    layer.putalpha(alpha.resize(size, Image.LANCZOS))
    out = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    out.alpha_composite(layer, (round(l * W + (bw - size[0]) / 2), round(t * H + (bh - size[1]) / 2)))
    return out


def main(argv):
    src, dst = Path(argv[0]), Path(argv[1])
    im = Image.open(src)
    if "--crop" in argv:
        l, t, r, b = (float(v) for v in argv[argv.index("--crop") + 1].split(","))
        im = im.crop((round(l * im.width), round(t * im.height), round(r * im.width), round(b * im.height)))
    img = build(im)
    img.save(dst)
    preview = Image.new("RGBA", CANVAS, (236, 236, 238, 255))
    preview.alpha_composite(img)
    preview.convert("RGB").save(dst.with_suffix(".preview.jpg"), quality=90)
    print(f"wrote {dst} and {dst.with_suffix('.preview.jpg')}")
    if "--upload" in argv:
        name = argv[argv.index("--upload") + 1]
        sys.path.insert(0, r"C:/Vaults/_test/fwjelaa/skills/make-map/kit/tools")
        import keyfile  # noqa: E402
        import run as mm_run  # noqa: E402
        import upload  # noqa: E402

        key = keyfile.find_key()
        if not key:
            raise SystemExit("no Open Cloud key")
        uid = mm_run.introspect(key)["authorizedUserId"]
        aid = upload.upload_file(dst, "Image", f"{name} (ForgeGUI, Porcelain Line)", key, uid)
        print(json.dumps({"name": name, "assetId": aid, "size": list(CANVAS)}))


if __name__ == "__main__":
    main(sys.argv[1:])
```

- [ ] **Step 4: Run it to verify it passes**

Run: `python -I tools/assets/test_make_death_face.py`
Expected: `test_make_death_face: ok`

- [ ] **Step 5: Generate the face, convert and upload it**

Call `mcp__cb546e94-0505-4d73-be5a-74db247c1789__generation_image` with `delivery: {"mode": "direct"}`, request_id `pl-m15-deathface-1`, prompt:

*"Straight-on front view of a smooth, glossy white porcelain mannequin face, perfectly symmetrical and centred, on a plain flat white background with even soft studio light. The porcelain has opened two deep, dark, round eye sockets; far inside each socket a small, wet, bloodshot human eye glints and stares straight ahead. Below them a too-wide, gaping dark mouth holds a row of small, real human teeth. Unsettling horror. No hair, no ears, no blood, no drips, no tears, no cracks, no text."*

Look at the result. If it has drips, cracks, hair, or features that aren't dark sockets plus a dark mouth, generate again with `-2`.

```bash
curl -sL -o assets/work/cue/death_face_src.png "<image url>"
python -I tools/assets/make_death_face.py assets/work/cue/death_face_src.png assets/work/cue/death_face.png --upload death_face
```
Expected: `wrote ...` and `{"name": "death_face", "assetId": <id>, "size": [512, 940]}`. Read `assets/work/cue/death_face.preview.jpg`. Check:
- two sockets with a glint and the mouth with teeth;
- nothing else (no neck shadow or hairline).

If junk shows, re-run with `--crop 0.15,0.1,0.85,0.9` (adjust it) before uploading.

- [ ] **Step 6: Write the failing Commuters check**

In `tests/studio/Commuters.spec.luau`, add after the FrontCue checks (still inside the `for _, v` loop):
```luau
		-- the death face (spec §6): on the face side, hidden until the spasm or the lunge
		local face = rig.Head:FindFirstChild("DeathFace")
		t:ok(face and face:IsA("Decal"), v .. ": Head.DeathFace decal")
		t:eq(face.Face, Enum.NormalId.Front, v .. ": death face on the face side")
		t:eq(face.Transparency, 1, v .. ": death face hidden on a living commuter")
		local okFace, faceUri = pcall(function()
			return (face :: any).TextureContent.Uri
		end)
		t:ok(string.match(if okFace and faceUri ~= "" then faceUri else face.Texture, "^rbxassetid://%d+$") ~= nil, v .. ": death face image set")
```
Push, then run the Studio specs. Expected: `Commuters.spec: FAIL Commuters: A: Head.DeathFace decal`.

- [ ] **Step 7: Put the decal on the templates**

`tools/studio/add_death_face.luau`:
```luau
-- tools/studio/add_death_face.luau: puts the DeathFace decal (tools/assets/make_death_face.py, assets/manifest.json
-- images.death_face) on the Head of every commuter template in ServerStorage.Assets.Commuters, hidden. The client
-- shows it in the death spasm and the fail lunge (spec §6). Safe to re-run. Paste as execute_luau code (Edit, Metro
-- Anomaly id).
assert(game.PlaceId == 129381669307387, "add_death_face refused: this is not the Metro Anomaly [HORRROR] place")
local FACE = "rbxassetid://<death_face id>"
assert(string.match(FACE, "^rbxassetid://%d+$"), "set FACE to the uploaded death_face id first")
local folder = game:GetService("ServerStorage").Assets.Commuters
local out = {}
for _, rig in folder:GetChildren() do
	local head = rig:IsA("Model") and rig:FindFirstChild("Head")
	if head and head:IsA("BasePart") then
		local old = head:FindFirstChild("DeathFace")
		if old then
			old:Destroy()
		end
		local decal = Instance.new("Decal")
		decal.Name = "DeathFace"
		decal.Face = Enum.NormalId.Front -- the head's -Z is the way the commuter faces
		decal.Transparency = 1 -- hidden until the spasm or the lunge
		decal.ZIndex = 2 -- over the FrontCue
		local ok = pcall(function()
			(decal :: any).TextureContent = Content.fromUri(FACE)
		end)
		if not ok then
			decal.Texture = FACE
		end
		decal.Parent = head
		table.insert(out, rig.Name)
	end
end
table.sort(out)
return "DeathFace on " .. table.concat(out, ", ")
```
Put the uploaded id in `FACE`, save the file, and run it as a Studio tool script. Expected: `DeathFace on Commuter_A, Commuter_B, Commuter_C`. Run the Studio specs. Expected: `Commuters.spec: ok (<n> checks)` and `ALL STUDIO SPECS PASS`.

- [ ] **Step 8: The client shows the face on Dead or Reveal (the red tint goes)**

In `src/client/PassengerVisuals.luau`, replace the whole `local function applyReveal(e) ... end` with:
```luau
-- the death face (spec §6) shows in the spasm (Dead) and the fail lunge (Reveal); the FrontCue hides behind it
local function applyFace(e)
	local head = e.rig:FindFirstChild("Head")
	if not head then
		return
	end
	local show = e.rig:GetAttribute("Reveal") == true or e.rig:GetAttribute("Dead") == true
	local face = head:FindFirstChild("DeathFace")
	if face and face:IsA("Decal") then
		face.Transparency = if show then 0 else 1
	end
	local cue = head:FindFirstChild("FrontCue")
	if cue and cue:IsA("Decal") then
		cue.Transparency = if show then 1 else 0
	end
end
```
In `add`:
- replace `applyReveal(e)` with `applyFace(e)`;
- replace the `Reveal` connection's body `applyReveal(e)` with `applyFace(e)`;
- add a connection after it:
  ```luau
  	table.insert(e.conns, rig:GetAttributeChangedSignal("Dead"):Connect(function()
  		applyFace(e)
  	end))
  ```

Change the header comment's `the reveal tint (attribute Reveal = true)` to `the death face (attributes Dead or Reveal)`.

- [ ] **Step 9: latest_capture.sh takes the session id**

In `tools/assets/latest_capture.sh`:
- change the usage line to `# usage: bash tools/assets/latest_capture.sh <name> [session-id]   (pass the session id: other sessions capture too)`;
- change the `src=` line to:
  ```bash
  src="$(ls -t "$HOME"/.claude/projects/*/${2:-*}/tool-results/mcp-Roblox_Studio-blob-* 2>/dev/null | head -1 || true)"
  ```

- [ ] **Step 10: Look at the face, close and at phone distance**

Run Edit `execute_luau`:
```luau
assert(game.PlaceId == 129381669307387, "wrong place")
local old = workspace:FindFirstChild("_FaceCheck")
if old then
	old:Destroy()
end
local f = Instance.new("Folder")
f.Name = "_FaceCheck"
local m = game:GetService("ServerStorage").Assets.Commuters.Commuter_A:Clone()
m:PivotTo(CFrame.new(150, m:GetAttribute("RestHrpHeight"), 120))
m.Head.DeathFace.Transparency = 0
m.Head.FrontCue.Transparency = 1
m.Parent = f
local lamp = Instance.new("Part")
lamp.Anchored = true
lamp.Transparency = 1
lamp.CanCollide = false
lamp.Position = m.Head.Position + Vector3.new(0, 3, -4)
local light = Instance.new("PointLight")
light.Brightness = 2
light.Range = 14
light.Color = Color3.fromRGB(255, 214, 160)
light.Parent = lamp
lamp.Parent = f
f.Parent = workspace
local head = m.Head.Position
workspace.CurrentCamera.CFrame = CFrame.lookAt(head + Vector3.new(0, 0, -3.2), head)
return "face check placed"
```
1. `screen_capture`, then `bash tools/assets/latest_capture.sh death-face-near <session-id>`.
2. Set the camera to `CFrame.lookAt(head + Vector3.new(0, 0, -10), head)` and capture again as `death-face-far`.
3. Read both. Check:
   - the sockets sit where eyes go and the mouth is above the chin, centred;
   - it reads at the far distance;
   - nothing looks like drips or cracks.
4. If it's misplaced, change `FEATURE_BOX` and repeat Step 5's convert and upload, then Step 7.
5. Run `workspace._FaceCheck:Destroy() return "removed"`.

- [ ] **Step 11: Record, save and commit**

Add to `"images"` in `assets/manifest.json`:
```json
"death_face": {"assetId": <id>, "forgeJob": "<job id>", "note": "Head.DeathFace on every commuter template (tools/studio/add_death_face.luau), shown on Dead/Reveal"}
```
The decals live only in the place: `mcp__Roblox_Studio__save_place` with `studio_id: STUDIO_ID` (expect `Saved`).
```bash
git add tools/assets/make_death_face.py tools/assets/test_make_death_face.py tools/studio/add_death_face.luau tests/studio/Commuters.spec.luau src/client/PassengerVisuals.luau tools/assets/latest_capture.sh assets/manifest.json
git commit -m "feat: our death face (sockets with a real eye, a too-wide mouth) on every commuter, shown on Dead or Reveal" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 5: The spasm death (no more shatter)

**Files:**
- Create: `src/shared/SpasmCurve.luau`, `tests/unit/spasm.spec.luau`, `tests/studio/Death.spec.luau`
- Modify: `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/shared/CarSpec.luau`, `src/shared/Pose.luau`
- Modify: `src/server/CarBuilder.luau`, `src/server/RunSession.luau`, `src/client/PassengerVisuals.luau`, `src/client/Fx.luau`

**Interfaces:**
- Consumes: `applyFace` in PassengerVisuals (Task 4); `Danger` (Task 3); `Config.SOUNDS.door` (Task 2).
- Produces:
  - `Config.SPASM_TIME` (2), `SPASM_STEP` (0.07), `SPASM_JOINTS` (`{ {name: string, max: number} }`);
  - `SpasmCurve.at(t, seed, cfg) -> { [jointName]: {x, y, z} }?`;
  - `Pose:baseRot(name): CFrame`;
  - `Pose.BASES.Slumped` and `Pose.BASES.Collapsed`;
  - `CarSpec.FLOOR_SIT_HIP` (0.35);
  - `CarBuilder:collapse(model)`, which sets Pose `Collapsed`, puts the hips at floor + `FLOOR_SIT_HIP` and turns the hitboxes off;
  - `CarBuilder:setHitbox(model, "None")` turns both hitboxes off (it already does, by its `kind` test);
  - on a correct shot, the fake gets `Anomaly = ""`, `SpasmSeed` (1..1e6), `Dead = true` and stays in the car.

- [ ] **Step 1: Write the failing tests**

`tests/unit/spasm.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local SpasmCurve = require("../../src/shared/SpasmCurve")

T.test("only during the fit", function()
	T.eq(SpasmCurve.at(-0.01, 7, Config), nil, "before")
	T.eq(SpasmCurve.at(Config.SPASM_TIME, 7, Config), nil, "at the end")
	T.ok(SpasmCurve.at(0, 7, Config) ~= nil, "at the start")
end)

T.test("moves every spasm joint", function()
	local a = SpasmCurve.at(0.1, 7, Config)
	for _, j in Config.SPASM_JOINTS do
		T.ok(a[j.name] ~= nil, j.name)
	end
end)

T.test("same seed, same fit (every client sees the same thing)", function()
	local a, b = SpasmCurve.at(0.5, 42, Config), SpasmCurve.at(0.5, 42, Config)
	for name, v in a do
		T.eq(v.x, b[name].x, name .. ".x")
		T.eq(v.y, b[name].y, name .. ".y")
		T.eq(v.z, b[name].z, name .. ".z")
	end
end)

T.test("each jerk holds for a step, then snaps to a new one", function()
	local step = Config.SPASM_STEP
	local a = SpasmCurve.at(step * 3 + 0.001, 9, Config)
	local b = SpasmCurve.at(step * 4 - 0.001, 9, Config)
	local c = SpasmCurve.at(step * 4 + 0.001, 9, Config)
	T.eq(a.Neck.x, b.Neck.x, "held within the step")
	T.ok(a.Neck.x ~= c.Neck.x, "a new jerk next step")
end)

T.test("stays within the limits and fades out", function()
	local early, late = 0, 0
	local t = 0
	while t < Config.SPASM_TIME do
		local a = SpasmCurve.at(t, 5, Config)
		for _, j in Config.SPASM_JOINTS do
			local v = a[j.name]
			T.ok(math.abs(v.x) <= j.max + 1e-9 and math.abs(v.y) <= j.max and math.abs(v.z) <= j.max, j.name .. " within max at " .. t)
			local m = math.abs(v.x) / j.max
			if t < Config.SPASM_TIME / 4 then
				early = math.max(early, m)
			elseif t > Config.SPASM_TIME * 3 / 4 then
				late = math.max(late, m)
			end
		end
		t += Config.SPASM_STEP / 2
	end
	T.ok(late < 0.3, "small jerks at the end (" .. late .. ")")
	T.ok(early > late, "bigger at the start")
end)

T.test("different seeds give different fits", function()
	T.ok(SpasmCurve.at(0.3, 1, Config).Neck.x ~= SpasmCurve.at(0.3, 2, Config).Neck.x, "the seed matters")
end)

T.finish()
```
Add to `tests/unit/config.spec.luau`, before `T.finish()`:
```luau
T.test("the death spasm is short and jerky, and nothing breaks", function()
	T.ok(Config.SPASM_TIME >= 1.5 and Config.SPASM_TIME <= 3, "about 2 s")
	T.ok(Config.SPASM_STEP > 0 and Config.SPASM_STEP <= Config.SPASM_TIME / 10, "many jerks")
	T.ok(#Config.SPASM_JOINTS >= 4, "several joints")
	T.eq(Config.SOUNDS.shatter, nil, "no shatter sound")
	T.eq(Config.SOUNDS.chime, nil, "no chime: the door clunks")
end)
```
`tests/studio/Death.spec.luau`:
```luau
-- The death poses exist and build on a base; a shot standing commuter sits on the floor with its hitboxes off.
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

return function(T)
	local t = T.new("Death")
	local Pose = require(ReplicatedStorage.Shared.Pose)
	local CarSpec = require(ReplicatedStorage.Shared.CarSpec)
	local CarBuilder = require(ServerScriptService.Server.CarBuilder)
	local Rng = require(ReplicatedStorage.Shared.Rng)

	local rig = ServerStorage.Assets.Commuters.Commuter_A:Clone()
	local pose = Pose.new(rig)
	pose:applyBase("Seated")
	local seatedNeck = pose:baseRot("Neck")
	pose:applyBase("Slumped")
	t:ok(not pose:baseRot("Neck"):FuzzyEq(seatedNeck, 1e-3), "Slumped drops the head")
	t:ok(not pose:baseRot("Waist"):FuzzyEq(CFrame.identity, 1e-3), "Slumped folds the chest")
	pose:applyBase("Collapsed")
	t:ok(not pose:baseRot("LeftHip"):FuzzyEq(CFrame.identity, 1e-3), "Collapsed sits")
	t:ok(pose:baseRot("NoSuchJoint") == CFrame.identity, "baseRot of a missing joint is identity")
	rig:Destroy()

	local old = workspace:FindFirstChild("_SpecDeath")
	if old then
		old:Destroy()
	end
	local temp = Instance.new("Folder")
	temp.Name = "_SpecDeath"
	temp.Parent = workspace
	local b = CarBuilder.new({ parent = temp, origin = CFrame.new(6000, 500, 6000) })
	local d = b:dress({ count = 2, slots = { "L2", "R8" }, outfits = { "A", "B" }, fakeIndex = 1 }, "StandUp", Rng.new(4))
	b:stand(d.fake, nil)
	b:collapse(d.fake)
	t:eq(d.fake:GetAttribute("Pose"), "Collapsed", "pose")
	t:eq(d.fake.HitboxSeated.CanQuery, false, "seated hitbox off")
	t:eq(d.fake.HitboxStanding.CanQuery, false, "standing hitbox off")
	local hipY = (d.fake.PrimaryPart.CFrame * d.fake:GetAttribute("HipOffset")).Y
	t:near(hipY, b:floorY() + CarSpec.FLOOR_SIT_HIP, 1e-3, "hips on the floor")
	b:setHitbox(d.passengers[2], "None")
	t:eq(d.passengers[2].HitboxSeated.CanQuery, false, "None turns a seated hitbox off")
	temp:Destroy()
	return t:done()
end
```

- [ ] **Step 2: Run them to verify they fail**

1. Run `bash tools/test.sh`. Expected:
   - `spasm.spec` fails to require `SpasmCurve`;
   - `config.spec`: `FAIL the death spasm is short and jerky...`;
   - the last line is `LOCAL TESTS FAILED`.
2. Push, then run Studio specs with `ONLY = "Death"`. Expected: a `FAIL` naming the missing method `baseRot`.

- [ ] **Step 3: Write SpasmCurve and the Config entries**

`src/shared/SpasmCurve.luau`:
```luau
--!strict
-- The correct-shot death (spec §4): SPASM_TIME s of jerks that fade out. Seeded and pure, so the fit is the same on
-- every client and Lune tests it. Each jerk holds for SPASM_STEP s, so it reads as a fit, not a wobble.
local SpasmCurve = {}

export type Angles = { x: number, y: number, z: number }

-- deterministic noise in [-1, 1] for (seed, step, salt)
local function noise(seed: number, step: number, salt: number): number
	local v = math.sin(seed * 12.9898 + step * 78.233 + salt * 37.719) * 43758.5453
	return (v - math.floor(v)) * 2 - 1
end

-- joint name -> angles in radians, or nil before the fit and once it is over
function SpasmCurve.at(t: number, seed: number, cfg: any): { [string]: Angles }?
	if t < 0 or t >= cfg.SPASM_TIME then
		return nil
	end
	local step = math.floor(t / cfg.SPASM_STEP)
	local fade = 1 - (step * cfg.SPASM_STEP) / cfg.SPASM_TIME
	local out: { [string]: Angles } = {}
	for i, j in cfg.SPASM_JOINTS do
		local a = j.max * fade
		out[j.name] = {
			x = noise(seed, step, i) * a,
			y = noise(seed, step, i + 100) * a * 0.5,
			z = noise(seed, step, i + 200) * a * 0.5,
		}
	end
	return out
end

return SpasmCurve
```
In `src/shared/Config.luau`:

1. Add after the `REVEAL_DISTANCE` line:
   ```luau
   	SPASM_TIME = 2, -- seconds the shot fake jerks before it slumps (spec §4)
   	SPASM_STEP = 0.07, -- seconds each jerk holds: jerky, not smooth
   	SPASM_JOINTS = { -- radians at the start of the fit; it fades to nothing by SPASM_TIME. The right arm flings out
   		{ name = "Neck", max = 0.6 },
   		{ name = "Waist", max = 0.3 },
   		{ name = "RightShoulder", max = 1.2 },
   		{ name = "LeftShoulder", max = 0.7 },
   		{ name = "RightElbow", max = 0.9 },
   		{ name = "LeftElbow", max = 0.6 },
   	},
   ```
2. Delete the `shatter` and `chime` lines from `SOUNDS`, and `shatter = 1.2, ` and `, chime = 1` from `SOUND_VOLUME`.
3. Change the audio comment to `-- audio (spec §7: few sounds)`.

In `src/shared/CarSpec.luau`, add after `CarSpec.STAND_FORWARD`:
```luau
CarSpec.FLOOR_SIT_HIP = 0.35 -- hip-joint height above the floor of a commuter that has collapsed onto the floor
```

- [ ] **Step 4: Pose: baseRot, Slumped and Collapsed**

In `src/shared/Pose.luau`, add after `Pose.clearOverrides`:
```luau
-- the joint's current base rotation (identity when it has none): the death spasm jerks on top of it
function Pose.baseRot(self: Pose, name: string): CFrame
	local layer = self.base[name]
	return if layer then layer.rot else CFrame.identity
end
```
In `Pose.BASES`, add after `Standing`:
```luau
	-- the correct-shot death, seated: chest folded forward, head dropped and turned a little, arms hanging
	Slumped = function(pose: Pose)
		armsDown(pose, math.rad(30))
		for _, side in { "Left", "Right" } do
			pose:setBase(side .. "Elbow", CFrame.Angles(math.rad(12), 0, 0))
			pose:setBase(side .. "Hip", CFrame.Angles(math.rad(90), 0, 0) * legsStraight(pose, side))
			pose:setBase(side .. "Knee", CFrame.Angles(math.rad(-90), 0, 0))
		end
		pose:setBase("Waist", CFrame.Angles(math.rad(-30), 0, 0))
		pose:setBase("Neck", CFrame.Angles(math.rad(-55), 0, math.rad(15)))
	end,
	-- the correct-shot death, standing: sat down hard on the floor, legs out, folded forward (CarBuilder:collapse puts
	-- the hips on the floor)
	Collapsed = function(pose: Pose)
		armsDown(pose, math.rad(15))
		for _, side in { "Left", "Right" } do
			pose:setBase(side .. "Elbow", CFrame.Angles(math.rad(10), 0, 0))
			pose:setBase(side .. "Hip", CFrame.Angles(math.rad(85), 0, 0) * legsStraight(pose, side))
			pose:setBase(side .. "Knee", CFrame.Angles(math.rad(-15), 0, 0))
		end
		pose:setBase("Waist", CFrame.Angles(math.rad(-35), 0, 0))
		pose:setBase("Neck", CFrame.Angles(math.rad(-50), 0, math.rad(-12)))
	end,
```
The signs follow `Seated`: a positive X angle swings a down-pointing limb forward, and a negative one tips an up-pointing segment (neck, waist) forward.

- [ ] **Step 5: CarBuilder:collapse**

In `src/server/CarBuilder.luau`, add after `CarBuilder:setHitbox`:
```luau
-- a standing commuter shot dead sits down hard on the floor where it stood (Pose "Collapsed" does the limbs)
function CarBuilder:collapse(model: Model)
	local hip = model:GetAttribute("HipOffset") or Vector3.zero
	local pivot = model:GetPivot()
	local y = self:floorY() + CarSpec.FLOOR_SIT_HIP - hip.Y
	model:PivotTo(CFrame.new(pivot.Position.X, y, pivot.Position.Z) * pivot.Rotation)
	model:SetAttribute("Pose", "Collapsed")
	self:setHitbox(model, "None")
end
```

- [ ] **Step 6: Run the tests to verify they pass**

1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. Push, then run Studio specs with `ONLY = "Death"`. Expected: `Death.spec: ok (<n> checks)`.

- [ ] **Step 7: The server: a correct shot kills in place**

In `src/server/RunSession.luau`, replace the whole `function RunSession:clearCar() ... end` with:
```luau
-- a correct shot (spec §4): the fake's tell stops, it spasms with the death face and slumps where it is. A standing
-- one sits down on the floor after the fit. Nothing breaks; it stays until the next car is dressed.
function RunSession:clearCar()
	local cur = self.current
	self:stopAnomaly()
	self.found[cur.def.id] = true
	local fake = cur.fake
	local token = self.token
	fake:SetAttribute("Anomaly", "")
	fake:SetAttribute("SpasmSeed", self.rng:int(1, 1000000))
	fake:SetAttribute("Dead", true)
	self.builder:setHitbox(fake, "None")
	if fake:GetAttribute("Pose") == "Standing" then
		task.delay(Config.SPASM_TIME, function()
			if token == self.token and fake.Parent then
				self.builder:collapse(fake)
			end
		end)
	end
	cur.fake = nil
	self.runFolder:SetAttribute("Danger", false)
	self.builder:setLed(ledText(self.state.car), "normal")
	self.builder:setDoorLocked(false)
	self.fx(self.player, "sound", "door")
end
```
In `src/client/Fx.luau`:
- delete `local Debris = game:GetService("Debris")`;
- delete the whole `function Fx.shatter(...) ... end`;
- in `Fx.handle`, delete `elseif kind == "shatter" then` and `Fx.shatter(...)`;
- remove `the porcelain shatter, ` from the header comment;
- remove ` | ("shatter", model, cframe, size)` from the comment above `Fx.handle`.

- [ ] **Step 8: The client: spasm, then slump or collapse**

Replace `src/client/PassengerVisuals.luau` with:
```luau
--!nonstrict
-- Client side of every commuter. Joint Transforms don't replicate, so all of this runs here, written every frame in
-- PreSimulation:
--   * the base pose (attribute Pose = "Seated" | "Standing" | "Collapsed" | "Lunge");
--   * the fake's anomaly visuals (attribute Anomaly = id);
--   * the death face (attributes Dead or Reveal);
--   * the death spasm (attribute Dead, seeded by SpasmSeed), then the slump or the collapse.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Pose = require(Shared:WaitForChild("Pose"))
local SpasmCurve = require(Shared:WaitForChild("SpasmCurve"))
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
	if e.deadAt then
		return -- a dead commuter has no tell
	end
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

-- the death face (spec §6) shows in the spasm (Dead) and the fail lunge (Reveal); the FrontCue hides behind it
local function applyFace(e)
	local head = e.rig:FindFirstChild("Head")
	if not head then
		return
	end
	local show = e.rig:GetAttribute("Reveal") == true or e.rig:GetAttribute("Dead") == true
	local face = head:FindFirstChild("DeathFace")
	if face and face:IsA("Decal") then
		face.Transparency = if show then 0 else 1
	end
	local cue = head:FindFirstChild("FrontCue")
	if cue and cue:IsA("Decal") then
		cue.Transparency = if show then 1 else 0
	end
end

-- the correct-shot death (spec §4): stop the tell, then SpasmCurve plays on top of the base pose
local function startDeath(e)
	if e.deadAt or e.rig:GetAttribute("Dead") ~= true then
		return
	end
	stopAnomaly(e)
	e.deadAt = os.clock()
	e.seed = e.rig:GetAttribute("SpasmSeed") or 1
	applyFace(e)
end

-- one frame of the death: a jerk while the fit lasts, then the slump (seated) or the collapse (standing) for good
local function stepDeath(e)
	local angles = SpasmCurve.at(os.clock() - e.deadAt, e.seed, Config)
	if angles then
		for name, a in angles do
			e.pose:setOverride(name, CFrame.Angles(a.x, a.y, a.z) * e.pose:baseRot(name))
		end
	elseif not e.settled then
		e.settled = true
		e.pose:clearOverrides()
		local kind = e.rig:GetAttribute("Pose")
		e.pose:applyBase(if kind == "Standing" or kind == "Collapsed" then "Collapsed" else "Slumped")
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
	applyFace(e)
	startDeath(e)
	table.insert(e.conns, rig:GetAttributeChangedSignal("Pose"):Connect(function()
		if not e.settled then
			pose:applyBase(rig:GetAttribute("Pose") or "Seated")
		end
	end))
	table.insert(e.conns, rig:GetAttributeChangedSignal("Anomaly"):Connect(function()
		stopAnomaly(e)
		startAnomaly(e)
	end))
	table.insert(e.conns, rig:GetAttributeChangedSignal("Reveal"):Connect(function()
		applyFace(e)
	end))
	table.insert(e.conns, rig:GetAttributeChangedSignal("Dead"):Connect(function()
		startDeath(e)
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
			if e.deadAt then
				local ok, err = pcall(stepDeath, e)
				if not ok then
					warn("[PassengerVisuals] death update failed: " .. tostring(err))
				end
			end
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
1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. `grep -rn "shatter\|chime\|Debris" src` prints nothing.
3. Push, then run the Studio specs. Expected: `ALL STUDIO SPECS PASS`.

- [ ] **Step 9: Play check: the kill, with spam (Review Focus 1), and the screenshots**

1. Start Play. Run the restart snippet with `"OverTurn"`.
2. Server `return tostring(workspace.Run:GetAttribute("Fails"))`. Note the value.
3. Run the shoot snippet with `WANT_FAKE = true` and `SHOTS = 3`. Expected: `shot P<k> (fake): Phase=cleared Bullets=0 Fails=<unchanged> Dead=true`.
4. At once: `screen_capture` → `latest_capture.sh spasm <session-id>`.
5. After 3 s: `screen_capture` → `latest_capture.sh slumped <session-id>`.
6. Read both:
   - `spasm` shows the death face, with an arm or the head mid-jerk;
   - `slumped` shows the head dropped and the chest folded on the bench, with nothing broken;
   - the other passengers are unchanged.

Ledger anything off, with the screenshot name.

- [ ] **Step 10: Play check: straight through the door mid-spasm (Review Focus 5)**

1. Unpin. Run the restart snippet with `"OverTurn"`, then the shoot snippet (`WANT_FAKE = true`, `SHOTS = 1`).
2. At once run Server:
   ```luau
   local run = workspace.Run
   game:GetService("ServerStorage").RunDebug.ForceDoor:Fire()
   task.wait(2)
   local dead = 0
   for _, p in run.Car.Passengers:GetChildren() do
   	if p:GetAttribute("Dead") then
   		dead += 1
   	end
   end
   return string.format("Car=%s Phase=%s dead passengers=%d", tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")), dead)
   ```
   Expected: `Car=9 Phase=running dead passengers=0`.
3. Call `get_console_output`. Expected: no `[PassengerVisuals]` lines.

- [ ] **Step 11: Play check: shooting a standing attacker (Review Focus 3)**

1. Unpin. Run the restart snippet with `"StandUp"` and `DebugCarTime` 40.
2. At once run Client. It waits until the fake stands, then shoots it from 4 studs inside the 2 s grace:
   ```luau
   local Players = game:GetService("Players")
   local RS = game:GetService("ReplicatedStorage")
   local RunService = game:GetService("RunService")
   local player = Players.LocalPlayer
   local run = workspace.Run
   local fake = run.Car.Passengers:FindFirstChild(run:GetAttribute("DebugFake"))
   local t0 = os.clock()
   while fake:GetAttribute("Pose") ~= "Standing" and os.clock() - t0 < 9 do
   	task.wait(0.05)
   end
   assert(fake:GetAttribute("Pose") == "Standing", "it never stood up")
   local box = fake.HitboxStanding
   local o = run.Car:GetPivot()
   local lp = o:PointToObjectSpace(box.Position)
   local stand = (o * CFrame.new(lp.X - 4, 3.2, lp.Z)).Position
   player.Character:PivotTo(CFrame.lookAt(stand, Vector3.new(box.Position.X, stand.Y, box.Position.Z)))
   task.wait(0.15)
   local cam = workspace.CurrentCamera
   RunService:UnbindFromRenderStep("ShotCam")
   RunService:BindToRenderStep("ShotCam", Enum.RenderPriority.Last.Value, function()
   	local head = fake:FindFirstChild("Head")
   	if head and player.Character and player.Character:FindFirstChild("Head") then
   		cam.CFrame = CFrame.lookAt(player.Character.Head.Position, head.Position)
   	end
   end)
   local head = player.Character.Head.Position
   RS.Remotes.Fire:FireServer(head, (box.Position - head).Unit)
   task.wait(0.3)
   return string.format("shot the standing fake: Phase=%s Dead=%s", tostring(run:GetAttribute("Phase")), tostring(fake:GetAttribute("Dead")))
   ```
   Expected: `shot the standing fake: Phase=cleared Dead=true`.
3. After 3 s: `screen_capture` → `latest_capture.sh collapsed <session-id>`. Then Server:
   ```luau
   local run = workspace.Run
   local fake = run.Car.Passengers:FindFirstChild(run:GetAttribute("DebugFake"))
   local CarSpec = require(game:GetService("ReplicatedStorage").Shared.CarSpec)
   local hipY = (fake.PrimaryPart.CFrame * fake:GetAttribute("HipOffset")).Y
   return string.format("Pose=%s Dead=%s hip above floor=%.2f (want %.2f) hitboxes=%s/%s", tostring(fake:GetAttribute("Pose")),
   	tostring(fake:GetAttribute("Dead")), hipY - run.Car:GetPivot().Position.Y, CarSpec.FLOOR_SIT_HIP,
   	tostring(fake.HitboxSeated.CanQuery), tostring(fake.HitboxStanding.CanQuery))
   ```
   Expected: `Pose=Collapsed Dead=true hip above floor=0.35 (want 0.35) hitboxes=false/false`.
4. Read `collapsed`: it sits on the floor, slumped forward, not floating and not sunk through the floor.
5. Unpin. Server `workspace.Run:SetAttribute("DebugCarTime", nil) workspace.Run:SetAttribute("DebugForceAnomaly", nil) return "cleared"`. Stop Play.

- [ ] **Step 12: Commit**

```bash
git add src/shared/SpasmCurve.luau tests/unit/spasm.spec.luau tests/studio/Death.spec.luau src/shared/Config.luau tests/unit/config.spec.luau src/shared/CarSpec.luau src/shared/Pose.luau src/server/CarBuilder.luau src/server/RunSession.luau src/client/PassengerVisuals.luau src/client/Fx.luau
git commit -m "feat: a correct shot is a spasm with the death face, then a slump (standing ones collapse); no shatter" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 6: The fail: blackout, lunge, floor, black

**Files:**
- Create: `src/shared/RevealTimeline.luau`, `tests/unit/reveal_timeline.spec.luau`
- Modify: `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/shared/Pose.luau`, `tests/studio/Death.spec.luau`
- Modify: `src/server/Reveal.luau`, `src/client/Fx.luau`, `src/client/GunClient.client.luau`

**Interfaces:**
- Consumes: `applyFace` on `Reveal` (Task 4); `Fx.play` and `Fx.shake`; the `reveal` sting (Task 2); `Danger` (Task 3, cleared in `fail`).
- Produces:
  - `Config.REVEAL = { blackout, lunge, knock, floor, black, push, lungeFov, roll, drop }`, with `Config.REVEAL_DISTANCE` 2.2. `REVEAL_TIME` goes.
  - `RevealTimeline.total(cfg) -> number` and `RevealTimeline.at(t, cfg) -> { phase, black, push, roll, drop, fov }`. The phases are `blackout`, `lunge`, `knock`, `floor`, `black`, `done`.
  - `Pose.BASES.Lunge`.
  - `Reveal.play(ctx)` yields `RevealTimeline.total(Config)` s (longer while the Studio-only Run attribute `DebugRevealHold` is set).
  - `Fx.reveal(model?)`, which renders the timeline (held at `DebugRevealHold` seconds in Studio).
  - The gun viewmodel is put away while the Run `Phase` is `failed`.

- [ ] **Step 1: Write the failing tests**

`tests/unit/reveal_timeline.spec.luau`:
```luau
local T = require("./t")
local Config = require("../../src/shared/Config")
local RT = require("../../src/shared/RevealTimeline")
local r = Config.REVEAL

T.test("total is the sum of the beats, about 2.5 s", function()
	T.near(RT.total(Config), r.blackout + r.lunge + r.knock + r.floor + r.black, 1e-9, "sum")
	T.ok(RT.total(Config) >= 2 and RT.total(Config) <= 3.5, "length " .. RT.total(Config))
end)

T.test("starts in the dark", function()
	local f = RT.at(0, Config)
	T.eq(f.phase, "blackout", "phase")
	T.eq(f.black, 1, "screen black")
end)

T.test("the lunge: lights back, the camera pushes in and the view narrows", function()
	local a = RT.at(r.blackout + 0.01, Config)
	local b = RT.at(r.blackout + r.lunge - 0.01, Config)
	T.eq(a.phase, "lunge", "phase")
	T.eq(a.black, 0, "no cover")
	T.ok(b.fov < a.fov and b.push > a.push, "narrows and pushes in")
	T.near(b.fov, r.lungeFov, 1, "ends near lungeFov")
end)

T.test("the knock tips the camera over and drops it, then it holds on the floor", function()
	local s = r.blackout + r.lunge
	local mid = RT.at(s + r.knock / 2, Config)
	T.eq(mid.phase, "knock", "phase")
	T.ok(mid.roll > 0 and mid.roll < r.roll and mid.drop > 0 and mid.drop < r.drop, "partway")
	local floor = RT.at(s + r.knock + 0.01, Config)
	T.eq(floor.phase, "floor", "phase")
	T.near(floor.roll, r.roll, 1e-9, "fully tipped")
	T.near(floor.drop, r.drop, 1e-9, "on the floor")
end)

T.test("then black, then done (and it stays black for the restart's fade-in)", function()
	local s = r.blackout + r.lunge + r.knock + r.floor
	local f = RT.at(s + r.black / 2, Config)
	T.eq(f.phase, "black", "phase")
	T.near(f.black, 0.5, 1e-6, "half black")
	local done = RT.at(RT.total(Config) + 0.01, Config)
	T.eq(done.phase, "done", "done")
	T.eq(done.black, 1, "black")
end)

T.finish()
```
Add to `tests/unit/config.spec.luau`, before `T.finish()`:
```luau
T.test("the fail sequence is short and stops short of the face", function()
	T.eq(Config.REVEAL_TIME, nil, "REVEAL_TIME is gone: RevealTimeline.total gives the length")
	local r = Config.REVEAL
	T.ok(r.blackout > 0 and r.lunge > 0 and r.knock > 0 and r.floor > 0 and r.black > 0, "every beat has a length")
	T.ok(r.push < Config.REVEAL_DISTANCE - 0.5, "the camera's push stops short of the face")
	T.ok(r.lungeFov < Config.FOV_HIP, "the view narrows on the face")
end)
```
In `tests/studio/Death.spec.luau`, add just before `rig:Destroy()`:
```luau
	pose:applyBase("Lunge")
	local arm = pose:baseRot("RightShoulder") * pose:bindDir("RightShoulder")
	t:ok(arm.Y > 0.2 and arm.Z < -0.5, "Lunge reaches forward and up (" .. tostring(arm) .. ")")
```

- [ ] **Step 2: Run them to verify they fail**

1. Run `bash tools/test.sh`. Expected:
   - `reveal_timeline.spec` fails to require `RevealTimeline`;
   - `config.spec` fails on `REVEAL_TIME is gone`;
   - the last line is `LOCAL TESTS FAILED`.
2. Push, then run Studio specs with `ONLY = "Death"`. Expected: `FAIL Death: Lunge reaches forward and up (...)` (an unknown base falls back to Seated, whose arms hang down).

- [ ] **Step 3: Write RevealTimeline, the Config entries and the Lunge pose**

`src/shared/RevealTimeline.luau`:
```luau
--!strict
-- The fail (spec §4) as a timeline: lights out, the lunge into the camera, the knock to the floor, a hold, black.
-- Pure: the client plays it (Fx.reveal) and the server waits out its total (Reveal.play).
local RevealTimeline = {}

export type Frame = { phase: string, black: number, push: number, roll: number, drop: number, fov: number }

function RevealTimeline.total(cfg: any): number
	local r = cfg.REVEAL
	return r.blackout + r.lunge + r.knock + r.floor + r.black
end

-- t: seconds since the fail. black: 0..1 screen cover; push: studs the camera has rushed toward the face; roll:
-- radians it has tipped over; drop: studs it has fallen; fov: degrees
function RevealTimeline.at(t: number, cfg: any): Frame
	local r = cfg.REVEAL
	if t < r.blackout then
		return { phase = "blackout", black = 1, push = 0, roll = 0, drop = 0, fov = cfg.FOV_HIP }
	end
	t -= r.blackout
	if t < r.lunge then
		local k = t / r.lunge
		return { phase = "lunge", black = 0, push = r.push * k, roll = 0, drop = 0, fov = cfg.FOV_HIP + (r.lungeFov - cfg.FOV_HIP) * k }
	end
	t -= r.lunge
	if t < r.knock then
		local k = t / r.knock
		local e = 1 - (1 - k) * (1 - k) -- a hard hit that settles
		return { phase = "knock", black = 0, push = r.push, roll = r.roll * e, drop = r.drop * e, fov = r.lungeFov }
	end
	t -= r.knock
	if t < r.floor then
		return { phase = "floor", black = 0, push = r.push, roll = r.roll, drop = r.drop, fov = r.lungeFov }
	end
	t -= r.floor
	if t < r.black then
		return { phase = "black", black = t / r.black, push = r.push, roll = r.roll, drop = r.drop, fov = r.lungeFov }
	end
	return { phase = "done", black = 1, push = r.push, roll = r.roll, drop = r.drop, fov = r.lungeFov }
end

return RevealTimeline
```
In `src/shared/Config.luau`, delete the line `REVEAL_TIME = 2.5,` and replace the `REVEAL_DISTANCE` line with:
```luau
	REVEAL_DISTANCE = 2.2, -- studs in front of the player where the fake stands for the lunge
	REVEAL = { -- the fail (spec §4), in seconds, and its camera moves; RevealTimeline plays it
		blackout = 0.35,
		lunge = 0.6,
		knock = 0.35,
		floor = 1.0,
		black = 0.2,
		push = 1.2, -- studs the camera rushes toward the face
		lungeFov = 45,
		roll = math.rad(80), -- the camera tips over as you fall
		drop = 2.6, -- studs from eye height to the floor
	},
```
In `src/shared/Pose.luau`, add to `Pose.BASES` after `Collapsed`:
```luau
	-- the fail lunge: both arms up and reaching for the camera, head pushed forward
	Lunge = function(pose: Pose)
		for _, side in { "Left", "Right" } do
			local dir = pose:bindDir(side .. "Shoulder")
			if dir then
				local x = if side == "Left" then -0.3 else 0.3
				pose:setBase(side .. "Shoulder", Pose.rotationBetween(dir, Vector3.new(x, 0.45, -1).Unit))
			end
			pose:setBase(side .. "Elbow", CFrame.Angles(math.rad(20), 0, 0))
			pose:setBase(side .. "Hip", legsStraight(pose, side))
		end
		pose:setBase("Neck", CFrame.Angles(math.rad(-10), 0, 0))
	end,
```

- [ ] **Step 4: Run them to verify they pass**

1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. Push, then run Studio specs with `ONLY = "Death"`. Expected: `Death.spec: ok (<n> checks)`.

- [ ] **Step 5: The server side of the fail**

Replace `src/server/Reveal.luau` with:
```luau
--!nonstrict
-- The fail (spec §4):
--   1. lights out;
--   2. in the dark, the fake is put right in front of the player with its face showing and its arms up (Pose "Lunge");
--   3. the lights come back as the client rushes the camera at it, knocks the camera to the floor and goes black
--      (Fx "reveal", RevealTimeline).
-- Yields RevealTimeline.total(Config) s. Studio only: while the Run attribute DebugRevealHold is set, it waits before
-- the end so screenshots can be taken.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local RevealTimeline = require(Shared.RevealTimeline)

local Reveal = {}

-- ctx: { player: Player, fake: Model?, builder, fx: (Player, string, ...any) -> (), alive: () -> boolean }
function Reveal.play(ctx)
	local r = Config.REVEAL
	local player = ctx.player
	local char = player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local head = char and char:FindFirstChild("Head")
	if root then
		root.Anchored = true
	end
	local target = if ctx.fake and ctx.fake.Parent and root and head then ctx.fake else nil
	ctx.builder:setLights(false)
	ctx.fx(player, "reveal", target)
	task.wait(r.blackout / 2)
	if target and target.Parent and ctx.alive() then
		target:SetAttribute("Anomaly", "") -- drop the tell; the face is the scare now
		target:SetAttribute("Reveal", true)
		target:SetAttribute("Pose", "Lunge")
		ctx.builder:setHitbox(target, "None")
		local y = ctx.builder:floorY() + (target:GetAttribute("RestHrpHeight") or 3)
		local facing = head.CFrame.LookVector * Vector3.new(1, 0, 1)
		if facing.Magnitude < 0.01 then
			facing = Vector3.xAxis
		end
		local feet = Vector3.new(root.Position.X, y, root.Position.Z)
		target:PivotTo(CFrame.lookAt(feet + facing.Unit * Config.REVEAL_DISTANCE, feet))
	end
	task.wait(r.blackout / 2)
	if ctx.alive() then
		ctx.builder:setLights(true)
	end
	task.wait(RevealTimeline.total(Config) - r.blackout)
	if RunService:IsStudio() then
		local run = workspace:FindFirstChild("Run")
		while run and run:GetAttribute("DebugRevealHold") ~= nil and ctx.alive() do
			task.wait(0.1)
		end
	end
	if root and root.Parent then
		root.Anchored = false
	end
end

return Reveal
```

- [ ] **Step 6: The client side: the timeline on the camera, with the gun put away**

Replace `src/client/Fx.luau` with:
```luau
--!nonstrict
-- Client effects: fade, camera shake, the fail sequence (RevealTimeline on the camera and a black frame), messages
-- and the sounds (Audio API: AudioPlayer -> Wire -> AudioDeviceOutput). Server effects arrive on Remotes.Fx and go
-- through Fx.handle; GunClient and HeartbeatClient call Fx.play directly. Everything builds itself on first use.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local RevealTimeline = require(Shared:WaitForChild("RevealTimeline"))

local Fx = {}
local gui, black, msg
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

-- volume (optional) scales SOUND_VOLUME[key]: the heartbeat fades in this way
function Fx.play(key: string, volume: number?)
	ensure()
	local p = sounds[key]
	if p then
		p.Volume = (Config.SOUND_VOLUME[key] or 1) * (volume or 1)
		p.TimePosition = 0
		p:Play()
	end
end

function Fx.fade(alpha: number, seconds: number)
	ensure()
	TweenService:Create(black, TweenInfo.new(seconds), { BackgroundTransparency = 1 - alpha }):Play()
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

-- the fail (spec §4): play RevealTimeline on the camera and the black frame; the sting lands with the lunge.
-- Studio only: while workspace.Run has DebugRevealHold = t, the frame at t is held (screenshots).
function Fx.reveal(model: Model?)
	ensure()
	local name = "PorcelainReveal"
	local cam = workspace.CurrentCamera
	local from = cam.CFrame
	local t0 = os.clock()
	local stung = false
	local studio = RunService:IsStudio()
	RunService:UnbindFromRenderStep(name)
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 2, function()
		local hold = if studio then workspace.Run:GetAttribute("DebugRevealHold") else nil
		local f = RevealTimeline.at(if type(hold) == "number" then hold else os.clock() - t0, Config)
		black.BackgroundTransparency = 1 - f.black
		if f.phase == "done" then
			RunService:UnbindFromRenderStep(name)
			cam.FieldOfView = Config.FOV_HIP
			return
		end
		if f.phase ~= "blackout" and not stung then
			stung = true
			Fx.play("reveal")
			Fx.shake(0.4, 0.25)
		end
		local head = model and model.Parent and model:FindFirstChild("Head")
		local dir = if head then head.Position - from.Position else from.LookVector
		dir = if dir.Magnitude > 0.01 then dir.Unit else from.LookVector
		local pos = from.Position + dir * f.push - Vector3.new(0, f.drop, 0)
		cam.CFrame = CFrame.lookAt(pos, pos + dir) * CFrame.Angles(0, 0, f.roll)
		cam.FieldOfView = f.fov
	end)
end

-- Remotes.Fx: ("fade", alpha, seconds) | ("reveal", model) | ("message", text, seconds) | ("sound", key)
function Fx.handle(kind: string, ...)
	if kind == "fade" then
		Fx.fade(...)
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
In `src/client/GunClient.client.luau`, add directly after the viewmodel block's closing `end` (the line after `warn("[GunClient] ReplicatedStorage.Assets.pistol is missing: no viewmodel")` and its `end`):
```luau
-- the fail sequence (Fx.reveal) moves the camera after the viewmodel step runs: put the gun away until the next car
local run = workspace:WaitForChild("Run")
local function refreshGun()
	if viewmodel then
		viewmodel.Parent = if run:GetAttribute("Phase") == "failed" then nil else camera
	end
end
run:GetAttributeChangedSignal("Phase"):Connect(refreshGun)
refreshGun()
```
1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. `grep -rn "REVEAL_TIME\|Fx.flash\|white" src/client/Fx.luau src/server` prints nothing.
3. Push, then run the Studio specs. Expected: `ALL STUDIO SPECS PASS`.

- [ ] **Step 7: Play check: the lunge and the floor, held for screenshots**

1. Start Play. Run the restart snippet with `"OverTurn"`.
2. Server `workspace.Run:SetAttribute("DebugRevealHold", 0.8) return "hold at the lunge"`.
3. Run the shoot snippet with `WANT_FAKE = false`. Expected: `shot P<k> (real): Phase=failed ...`. Then unpin at once (the ShotCam pin would fight the reveal camera).
4. After 1 s: `screen_capture` → `latest_capture.sh fail-lunge <session-id>`.
5. Server `workspace.Run:SetAttribute("DebugRevealHold", 1.9) return "hold on the floor"`. After 0.5 s: `screen_capture` → `latest_capture.sh fail-floor <session-id>`.
6. Read both:
   - `fail-lunge`: the death face fills the middle of the view, lit, arms up; no gun.
   - `fail-floor`: the view tipped about 80° and low, along the floor or bench.

- [ ] **Step 8: Play check: it ends, and the next car is normal**

1. Server `workspace.Run:SetAttribute("DebugRevealHold", nil) task.wait(5) local run = workspace.Run return string.format("Car=%s Phase=%s LastFail=%s", tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("LastFail")))`. Expected: `Car=10 Phase=running LastFail=wrong`.
2. Client:
   ```luau
   local cam = workspace.CurrentCamera
   local black = game:GetService("Players").LocalPlayer.PlayerGui.Fx.Fade
   return string.format("fov=%.0f up=%.2f gun=%s black=%.2f", cam.FieldOfView, cam.CFrame.UpVector.Y, tostring(cam:FindFirstChild("Viewmodel") ~= nil), black.BackgroundTransparency)
   ```
   Expected: `fov=70 up=<above 0.9> gun=true black=1.00`.

- [ ] **Step 9: Play check: dying during the fail (Review Focus 2)**

1. Run the restart snippet with `"OverTurn"`. Then Server `workspace.Run:SetAttribute("DebugRevealHold", 1.0) return "held"`.
2. Run the shoot snippet with `WANT_FAKE = false`, and unpin.
3. Server `game:GetService("Players"):GetPlayers()[1].Character.Humanoid.Health = 0 task.wait(7) return "killed, respawned"`.
4. Server:
   ```luau
   local run = workspace.Run
   run:SetAttribute("DebugRevealHold", nil)
   task.wait(5)
   local player = game:GetService("Players"):GetPlayers()[1]
   local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
   return string.format("Car=%s Phase=%s %.1f studs from the entry, anchored=%s", tostring(run:GetAttribute("Car")),
   	tostring(run:GetAttribute("Phase")), if root then (root.Position - run.Car.EntryPoint.Position).Magnitude else -1,
   	tostring(root and root.Anchored))
   ```
   Expected: `Car=10 Phase=running <under 3> studs from the entry, anchored=false`.
5. Run the Step 8 Client code again. Expected: `fov=70 up=<above 0.9> gun=true black=1.00`.
6. Server `workspace.Run:SetAttribute("DebugForceAnomaly", nil) return "unforced"`. Stop Play.

- [ ] **Step 10: Commit**

```bash
git add src/shared/RevealTimeline.luau tests/unit/reveal_timeline.spec.luau src/shared/Config.luau tests/unit/config.spec.luau src/shared/Pose.luau tests/studio/Death.spec.luau src/server/Reveal.luau src/client/Fx.luau src/client/GunClient.client.luau
git commit -m "feat: the fail is a blackout, a lunge into the camera, a fall to the floor, then black" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 7: The gun with no HUD

**Files:**
- Modify: `src/shared/Config.luau`, `tests/unit/config.spec.luau`, `src/client/GunClient.client.luau`

**Interfaces:**
- Consumes: `Fx.play("dryfire")` (Task 2).
- Produces:
  - `Config.SHOW_CROSSHAIR` (false), `REAR_SIGHT_SIZE` (fraction of the screen height), `REAR_SIGHT_RING` (ring thickness as a fraction of the screen height);
  - `GunHud.RearSight` (Frame) with its `UIStroke` named `Ring`, `Transparency` 1 at the hip and 0 aimed;
  - no `GunHud.Ammo`;
  - Studio-only `PlayerScripts.Client.GunDebugAim` (BindableEvent taking a boolean).

- [ ] **Step 1: Write the failing config test**

Add to `tests/unit/config.spec.luau`, before `T.finish()`:
```luau
T.test("no HUD: no crosshair by default, a round rear sight for aiming", function()
	T.eq(Config.SHOW_CROSSHAIR, false, "crosshair off")
	T.ok(Config.REAR_SIGHT_SIZE > 0 and Config.REAR_SIGHT_SIZE < 0.5, "rear sight size")
	T.ok(Config.REAR_SIGHT_RING > 0 and Config.REAR_SIGHT_RING < 0.1, "ring thickness")
end)
```

- [ ] **Step 2: Run it to verify it fails**

Run: `bash tools/test.sh config`
Expected: `FAIL no HUD: no crosshair by default, a round rear sight for aiming: crosshair off: expected false, got nil`

- [ ] **Step 3: Add the Config entries**

In `src/shared/Config.luau`, add after `FOV_ADS = 50,`:
```luau
	SHOW_CROSSHAIR = false, -- no HUD (spec §8); a settings toggle comes in M5
	REAR_SIGHT_SIZE = 0.22, -- the ADS rear sight's diameter, as a fraction of the screen height
	REAR_SIGHT_RING = 0.028, -- its ring thickness, as a fraction of the screen height
```

- [ ] **Step 4: Run it to verify it passes**

Run: `bash tools/test.sh config`
Expected: no `FAIL` lines.

- [ ] **Step 5: No ammo text, no crosshair, a rear sight, a dry click**

In `src/client/GunClient.client.luau`:

1. Replace the header comment (the first four comment lines) with:
   ```luau
   --!nonstrict
   -- First-person pistol: one bullet per car (the server sets the player's "Bullets" attribute), hip fire and aim down
   -- sights through a round rear sight, FIRE/AIM buttons on touch screens. No HUD (spec §8): no ammo text, and no
   -- crosshair unless Config.SHOW_CROSSHAIR; an empty gun clicks dry and twitches. The client only sends "fired from
   -- here, this way"; the server decides what was hit.
   ```
2. In the HUD section, keep everything up to and including `stroke.Parent = dot`, and add `dot.Visible = Config.SHOW_CROSSHAIR -- off by default: no HUD (spec §8)` right after `dot.BackgroundColor3 = Color3.new(1, 1, 1)`.
3. Replace everything from `local ammo = Instance.new("TextLabel")` through `refreshAmmo()` (the ammo label, `refreshAmmo`, its connection and its call) with:
   ```luau

   -- aim down sights: a round rear sight rises to the eye (spec §8); invisible from the hip
   local sight = Instance.new("Frame")
   sight.Name = "RearSight"
   sight.AnchorPoint = Vector2.new(0.5, 0.5)
   sight.Position = UDim2.fromScale(0.5, 0.5)
   sight.Size = UDim2.fromScale(Config.REAR_SIGHT_SIZE, Config.REAR_SIGHT_SIZE)
   sight.BackgroundTransparency = 1
   sight.Parent = hud
   local sightAspect = Instance.new("UIAspectRatioConstraint")
   sightAspect.AspectRatio = 1
   sightAspect.DominantAxis = Enum.DominantAxis.Height
   sightAspect.Parent = sight
   local sightCorner = Instance.new("UICorner")
   sightCorner.CornerRadius = UDim.new(1, 0)
   sightCorner.Parent = sight
   local ring = Instance.new("UIStroke")
   ring.Name = "Ring"
   ring.Color = Color3.fromRGB(34, 33, 31)
   ring.Transparency = 1
   ring.Parent = sight
   local function sizeRing()
   	ring.Thickness = math.max(4, math.floor(camera.ViewportSize.Y * Config.REAR_SIGHT_RING))
   end
   camera:GetPropertyChangedSignal("ViewportSize"):Connect(sizeRing)
   sizeRing()
   ```
4. Replace `setAim` with:
   ```luau
   local function setAim(on: boolean)
   	aiming = on
   	TweenService:Create(camera, TweenInfo.new(0.15), { FieldOfView = if on then Config.FOV_ADS else Config.FOV_HIP }):Play()
   	TweenService:Create(ring, TweenInfo.new(0.15), { Transparency = if on then 0 else 1 }):Play()
   end
   ```
5. In `fire`, replace the no-bullet branch:
   ```luau
   	if (player:GetAttribute("Bullets") or 0) < 1 then
   		ammo.TextSize = 32
   		TweenService:Create(ammo, TweenInfo.new(0.3), { TextSize = 26 }):Play()
   		return
   	end
   ```
   with:
   ```luau
   	if (player:GetAttribute("Bullets") or 0) < 1 then
   		Fx.play("dryfire")
   		recoil = 0.25 -- the gun twitches: the "no bullet" state (spec §8)
   		return
   	end
   ```
6. In the Studio-only block at the end, add after `hook.Parent = script.Parent`:
   ```luau
   	local aimHook = Instance.new("BindableEvent")
   	aimHook.Name = "GunDebugAim"
   	aimHook.Event:Connect(setAim)
   	aimHook.Parent = script.Parent
   ```

Then:
1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. `grep -n "ammo\|Ammo" src/client/GunClient.client.luau` prints nothing.
3. Push, then run the Studio specs. Expected: `ALL STUDIO SPECS PASS`.

- [ ] **Step 6: Play check: no HUD, the sight, the dry click**

1. Start Play. Run the restart snippet with `"OverTurn"`.
2. Client:
   ```luau
   local player = game:GetService("Players").LocalPlayer
   local hud = player.PlayerGui.GunHud
   local out = { "ammo=" .. tostring(hud:FindFirstChild("Ammo") ~= nil), "crosshair=" .. tostring(hud.Crosshair.Visible), "ring=" .. tostring(hud.RearSight.Ring.Transparency) }
   player.PlayerScripts.Client.GunDebugAim:Fire(true)
   task.wait(0.4)
   table.insert(out, string.format("aimed: ring=%s fov=%.0f", tostring(hud.RearSight.Ring.Transparency), workspace.CurrentCamera.FieldOfView))
   return table.concat(out, " ")
   ```
   Expected: `ammo=false crosshair=false ring=1 aimed: ring=0 fov=50`.
3. `screen_capture` → `latest_capture.sh ads <session-id>`. Read it: a dark round ring centred on the view, the pistol under it, no text anywhere.
4. Client `game:GetService("Players").LocalPlayer.PlayerScripts.Client.GunDebugAim:Fire(false) return "hip"`.
5. Run the shoot snippet (`WANT_FAKE = true`). Expected: `Phase=cleared Bullets=0`. Unpin.
6. Client:
   ```luau
   local player = game:GetService("Players").LocalPlayer
   local p = game:GetService("SoundService"):FindFirstChild("Fx_dryfire")
   player.PlayerScripts.Client.GunDebugFire:Fire()
   task.wait(0.05)
   return string.format("Bullets=%s dryfire playing=%s Phase=%s", tostring(player:GetAttribute("Bullets")), tostring(p and p.IsPlaying), tostring(workspace.Run:GetAttribute("Phase")))
   ```
   Expected: `Bullets=0 dryfire playing=true Phase=cleared`.
7. Server `workspace.Run:SetAttribute("DebugForceAnomaly", nil) return "unforced"`. Stop Play.

- [ ] **Step 7: Commit**

```bash
git add src/shared/Config.luau tests/unit/config.spec.luau src/client/GunClient.client.luau
git commit -m "feat: no HUD: no ammo text or crosshair, a round rear sight when aiming, a dry click when empty" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
```

---

### Task 8: End to end, the countdown check again, phone-size sheet

**Files:**
- Create: `docs/qa/2026-11-16-feel-loop-sheet.jpg`

**Interfaces:**
- Consumes: everything above.
- Produces: a saved place, a phone-size sheet, and a clean branch ready to merge.

- [ ] **Step 1: Nothing of the old loop is left**

Run: `grep -rn "WARN_AT\|REVEAL_TIME\|Fx.warning\|Fx.shatter\|Fx.flash\|CAUTION\|\"chime\"\|\"shatter\"\|Ammo" src tests tools/studio`
Expected: only the `tests/unit/config.spec.luau` lines that assert these are gone (`Config.WARN_AT, nil`, `Config.REVEAL_TIME, nil`, `SOUNDS.shatter, nil`, `SOUNDS.chime, nil`).

- [ ] **Step 2: All tests**

1. Run `bash tools/test.sh`. Expected: `ALL LOCAL TESTS PASS`.
2. Push, then run the Studio specs. Expected: `ALL STUDIO SPECS PASS`.

- [ ] **Step 3: The countdown check again (Task 1's check after the timer rework)**

Start Play and run `tools/studio/play_timeout_check.luau` as in Task 1, Step 7. Expected: `TIMEOUT CHECK PASS`, with 12 `ok` lines.

- [ ] **Step 4: Three cars, end to end**

1. Run the restart snippet with `nil` in place of `"OverTurn"` (no forced anomaly). Expected: `Car=10 Phase=running`.
2. Run the shoot snippet (`WANT_FAKE = true`), unpin. Then Server `game:GetService("ServerStorage").RunDebug.ForceDoor:Fire() task.wait(2) return tostring(workspace.Run:GetAttribute("Car")) .. " " .. tostring(workspace.Run:GetAttribute("Phase"))`. Expected: `9 running`.
3. Run the shoot snippet (`WANT_FAKE = false`), unpin. Then Server `task.wait(5) local run = workspace.Run return string.format("Car=%s Phase=%s LastFail=%s", tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("LastFail")))`. Expected: `Car=10 Phase=running LastFail=wrong`.
4. Server `workspace.Run:SetAttribute("DebugCarTime", 20) local d = game:GetService("ServerStorage").RunDebug d.SimulateLeave:Fire() task.wait(0.5) d.SimulateJoin:Fire() return "idle car of 20 s"`.
5. Client:
   ```luau
   local hb = game:GetService("Players").LocalPlayer.PlayerScripts.Client.HeartbeatClient
   hb:SetAttribute("Beats", 0)
   task.wait(9.5)
   return "beats " .. tostring(hb:GetAttribute("Beats"))
   ```
   Expected: `beats <3-8>`.
6. Server `task.wait(9) local run = workspace.Run return string.format("Car=%s Phase=%s LastFail=%s", tostring(run:GetAttribute("Car")), tostring(run:GetAttribute("Phase")), tostring(run:GetAttribute("LastFail")))`. Expected: `LastFail=timeout`, then `Car=10 Phase=running` (poll again if it is mid-fail).
7. Server `workspace.Run:SetAttribute("DebugCarTime", nil) return "cleared"`.
8. Call `get_console_output`. Expected: no errors and no `[PassengerVisuals]`, `[RunSession]` or `[AnomalyHost]` lines. Stop Play.

- [ ] **Step 5: Phone-size sheet**

```bash
python -I tools/assets/phone_sheet.py docs/qa/2026-11-16-feel-loop-sheet.jpg 844 spasm=assets/work/shots/spasm.jpg slumped=assets/work/shots/slumped.jpg collapsed=assets/work/shots/collapsed.jpg fail-lunge=assets/work/shots/fail-lunge.jpg fail-floor=assets/work/shots/fail-floor.jpg ads=assets/work/shots/ads.jpg face-far=assets/work/shots/death-face-far.jpg
```
Read the sheet. Check at 844 px:
- the death face reads (two sockets and a mouth) in `spasm`, `fail-lunge` and `face-far`;
- the slump and the collapse read as dead;
- the rear sight is a clear ring.

Ledger anything that doesn't read.

- [ ] **Step 6: Save and commit**

`mcp__Roblox_Studio__save_place` with `studio_id: STUDIO_ID` (expect `Saved`).
```bash
git add docs/qa/2026-11-16-feel-loop-sheet.jpg
git commit -m "test: M1.5a end to end, the countdown check again and the phone-size sheet" -m "Co-Authored-By: Claude Opus 5.5 <[email]>"
git log --oneline main..HEAD
```
Expected: 8 commits, one per task.

---

## Spec coverage (M1.5a)

| Spec | Task |
|---|---|
| §2 "Feel to match": no HUD; the spasm, not a break-apart; the blackout-lunge-floor fail; a heartbeat, not a clock | 3, 5, 6, 7 |
| §4 Timer: hidden, heartbeat from about 15 s, faster to the deadline | 3 |
| §4 Correct shot: one gunshot, spasm with the face, slump, nothing breaks, neighbours still, door clunk | 2, 4, 5 |
| §4 Fail: lights out, lunge with the face, camera to the floor, black, restart at car 10 | 6 |
| §6 Reveal face: our own eye hollows with a glint and a mouth, shown only in the spasm and the lunge | 4 |
| §7 Audio: gunshot, heartbeat, door clunk, one sting; no warning, shatter or chime | 2, 3, 5 |
| §8 Pistol: rear sight, no ammo text, no crosshair by default, dry click | 7 |
| §13 M1.5a: the "countdown sometimes doesn't work" check and fix | 1, 8 |

**Not in this plan:**
- M1.5b: the carriage, lamps, flicker and blackouts, the tunnel, reflections, the rumble and rain.
- M1.5c: the one-uniform commuter, the busy passengers, the reworked anomalies.
- M5: the heartbeat's protected sound group (there's no music slider yet).
