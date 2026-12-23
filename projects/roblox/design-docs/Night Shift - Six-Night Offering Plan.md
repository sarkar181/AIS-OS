---
type: design-doc
status: Stages 1-7 done, Stage 8 part 1 done, Ending A "The Next Vessel" reworked (v1032: short chair scene, hell with the seven, burned Dan). Night 6 manager now turns into bats, crows in the tree (v1040). Next: Stage 8 part 2 (phone layout, a full Night 1-6 run both ways)
created: 2026-12-20
source: yungpl4to's "complete six-night offering & story progression" spec, 2026-12-20
---
# Night Shift - Six-Night Offering Plan

Related: [[Night Shift - Story Bible]], [[Night Shift - Offering Questions]], [[Night Shift - Lamplighter Visits Audit]].

Goal: one connected six-night mystery. The tree's questions drive everything. Night 6 is the final night (the manager, the ritual room, the chair, two endings).

## 1. What already exists (reuse, don't rebuild)
| Need in the spec | Existing system | State |
|---|---|---|
| Question data (night, text, answer, effects, unlock) | `Story.QuestionBank` (List with Night, Text, Answer, Effects, Needs, GoneBy; `open()` decides what shows) | Works. Already data-driven. |
| Answered state, flags, save | `Story.StoryState` (Know / Lies / Names / Asked, saved in `PlayerData.Story`, wiped by START OVER) | Works |
| Tree interaction + menu (PC + phone) | `Story.Offerings` (server) + remotes OfferingMenu / Ask / Answer, client menu | Works. Server-checked (range, cooldown, hidden questions refused) |
| Envelopes ($20 each, one envelope = one question, per player, saved) | `Story.Envelopes` (Night 1: shed, counter, coffee drawer; KEEP per night) | Works. Counts differ from the spec |
| He brings envelopes | `Story.Deliveries` (disguised visit, Nights 2-5, VISIT_WINDOW per night, hiding, paralysis) | Works. Times differ (Night 3+: 1:30-4 AM) |
| Warning on Night 1 (K_Visit) | `N1_Tomorrow` + Deliveries (warned vs unwarned) | Works. Only the text changes |
| Dance on CCTV + key at the tree | `Story.TreeDance` (CAM 01, KeyTree), `Story.CellarKey` (K_CellarKey) | Works. No 1-hour timer yet |
| Basement access | `Systems.Basement` (chained Nights 1-2, open to all from Night 3; key opens it early) | Works. "Open from Night 3 for everyone" conflicts with "no auto-progress" |
| Cassette + TV | `Story.TapeTV` + `TapeSceneClient` (K_Cassette, K_TapeSeen) | Works (the ritual tape) |
| Holy Light | `Story.HolyLight` + `04_Props.HolyLight` (a lamp found in the cellar) | Exists. **Decided "remove" this morning** (see conflicts) |
| Manager NPC | `Systems.Manager` (welcome), `Systems.ManagerAudit` (5 AM count) | No Night 6 encounter |
| Ritual room | `Basement.RitualChamber`, steel door needs K_RitualKey | Locked, nothing gives the key |
| Endings, chair, Dan's body | (old finale removed 2026-12-20) | Not built |
| Bedroom for the true ending | Intro set (`Scene1_Bedroom`) | Exists, reusable |
| Seven souls splitting | Tape soul models (`Story.TapeSoul`, `TapeFace`) | Reusable for the true ending |

## 2. What's missing (new mechanics or assets)
- 1-game-hour key timer (asked at 4 AM -> appears 12 AM next night).
- Basement light rule: a switch at the exit; leaving without it on kills you. Clues before Night 3.
- Second cassette (Dan's recording) and its scene. Dan's lines need a voice or subtitles only.
- Candle at the offering tree + an empty lamp in the basement -> Holy Light. (The existing HolyLight lamp could become the empty lamp.)
- Night 6: manager arrives, Holy Light exposes him, he drops the ritual key. Without it: you die, with his line.
- Ritual chair with Dan's body (model), the choice prompt (free / sacrifice).
- Ending A scene (merge, capture, you in the chair). Ending B scene (souls split, wish, bedroom, phone call).
- Night 6 itself (MAX_NIGHT 5 -> 6, plus Night 6 values in NightPlan, Deliveries, Envelopes, Lamplighter chase).

## 3. The question table (from the spec)
| Night | Envelopes | Id (proposed) | Question | Answer | Type | Sets |
|---|---|---|---|---|---|---|
| 1 | 1 | N1_Tomorrow | Who comes tomorrow? | Lamplighter in disguise. Watch the CCTV and hide tomorrow. | important | K_Visit (existing) |
| 1 | | N1_Below | What's below me? | Secret. | bait | B_N1_Below |
| 2 | 2 | N2_Below | How do I go below? | Watch the camera. Watch where he dances. | important | K_Key (existing) + key timer |
| 2 | | N2_Why | Why does he come? | To give envelope. | bait | B_N2_Why |
| 2 | | N2_Sacrifice | Sacrifice? | **not final: hidden** | unresolved | |
| 3 | 2 | N3_Tape | Hand me the cassette. | (gives the cassette) | important | K_Cassette (existing) |
| 3 | | N3_Safe | Is it safe down there? | Always turn the light on when coming out. | important | K_LightRule |
| 3 | | (C) | **not final: hidden** | | unresolved | |
| 4 | 2 | N4_Ritual | How do I get to the ritual room? | Sacrifice the manager. Shine the Holy Light on him. | important | K_ManagerKey |
| 4 | | N4_When | When will the manager come? | Night 6, 3 AM. **(time not confirmed)** | important | K_ManagerTime |
| 4 | | N4_Friend | Where is my friend? | Vessel? He's ours. | important | K_Vessel |
| 5 | 2 | N5_Light | Where is the Holy Light? | There is an empty lamp in the basement. Light it with the candle from here. | important | K_HolyLightHow |
| 5 | | N5_Tape | Hand me the cassette. | (gives Dan's cassette) | important | K_DanTape |
| 5 | | N5_Last | What were Dan's last words? | Sacrifice me. | important (true clue) | K_LastWords |
| 6 | - | - | (final encounter, no questions) | | | |

Old questions not in this table (N1_Place, N1_Safe, N1_Lamp, the Night 2 lights / dark / name questions, the Night 3 fuse / name / ritual key / quit questions, all Night 4-5 ones) would be retired. Their flags (K_Circle, K_Generator, K_Road, K_Cage, the seven names, K_Reverse) would no longer be set. K_Road also switches on RoadWatch's early road hunt: retiring N2_Dark means that only happens from 1 AM for everyone.

## 4. Progression flags (spec list -> flag)
N1 warning K_Visit · N2 key clue K_Key · key discovered K_CellarKey · basement entered K_BasementSeen (new) · N3 cassette K_Cassette · first recording K_TapeSeen · light rule K_LightRule (new) · N4 manager clue K_ManagerKey (new) · N5 candle K_Candle (new) · Holy Light crafted K_HolyLight (existing name) · Dan's cassette K_DanTape (new) · last words K_LastWords (new) · manager exposed K_ManagerExposed (new) · ritual room K_RitualKey (existing) · ending E_Ending (saved in PlayerData.Endings, existing field).

## 5. Stages (each tested before the next)
1. **Data:** rewrite `QuestionBank.List` to the table above (type + envelope night per entry, unresolved ones `Hidden = true`), bait flags. Retire the old questions (backup first).
2. **Tree:** no rebuild. Only check the menu shows 2-3 questions per night, refuses hidden ones, one envelope per answer, no repeat.
3. **Envelopes:** Night 1 = 1 envelope, Nights 2-5 = he brings 2 at 12:00 AM. `Envelopes` KEEP / Night 1 envelopes, `Deliveries` VISIT_WINDOW.
4. **Key timer:** `CellarKey` shows the key 60 game minutes after N2_Below (4 AM -> 12 AM next night). Dance stays on CAM 01. Basement opens only with the key.
5. **Basement:** light switch + exit rule, the tape (exists), candle at the tree, empty lamp -> Holy Light, Dan's cassette.
6. **Night 6 + manager:** MAX_NIGHT 6, manager arrives at the confirmed time, Holy Light exposes him -> ritual key. Without it: death + his line.
7. **Ritual room + endings:** chair, Dan's body, the choice, Ending A, Ending B (bedroom + call).
8. **Whole run:** save/load, phone, exploits (server checks on every step), a full Night 1 -> 6 playthrough both ways.

Dev menu: one button per new step (memory rule), e.g. "Key now", "Light rule death test", "Give candle", "Night 6 manager now", "Ending A / B".

## 6. Decisions (yungpl4to, 2026-12-20)
1. **Holy Light + manager sacrifice: back (this spec wins).** Replaces this morning's cut. The existing `04_Props.HolyLight` lamp becomes the empty lamp you light with the tree's candle.
2. **Envelopes:** Night 1 = 1 envelope, on the counter (the shed and coffee-drawer envelopes go). Nights 2-5: he brings 2 new ones at 12:00 AM. **Unused envelopes carry over.**
3. **Missed questions:** important ones carry over to later nights until asked. Bait questions stay tonight-only.
4. **Manager on Night 6: 3 AM.** The Night 4 answer stays "Night 6, 3 AM."
5. **Basement light rule:** the Lamplighter kills you (waits at the top of the stairs in the dark, the normal kill and death screen). No AI changes.
6. **Nights 4-5 hold: lifted.** Build in stage order: Nights 1-3 first (Stages 1-4), then 4-6 (Stages 5-7).
7. **Still unwritten (kept hidden):** the answer to "Sacrifice?" (Night 2) and Night 3 question C.
8. **Friend's name: Dan.**

## 7. Progress
- **Stage 1 done (2026-12-20, place v869).** `Story.QuestionBank` now holds the 13 questions above (2 hidden), with Type (important / bait / unresolved). `QuestionBank.open`: important questions carry over to later nights until asked, bait is tonight only, Hidden never shows. Old list: `ServerStorage.Backup_SixNightStage1_20261220`.
  - N5_Tape needs K_Cassette (the first tape comes first). Its answer reuses N3_Tape's line until Dan's tape exists (Stage 5).
  - Tested in Play (server steps the tree runs): bait sets nothing, the warning sets K_Visit, each ask uses one envelope, a repeat or a hidden question is refused, no envelope = refused, Night 2 menu shows N2_Below + N2_Why. Not tested by hand: pressing E at the tree (MCP input doesn't reach the game window).
  - Save/load not re-tested: the playtest lost the PlayerData session lock (no saves that run). Asked/Know already saved through the existing profile, unchanged.
- **Stage 2 done (2026-12-20, place v870).** The tree menu (`OfferingClient`) already scrolls, has 44 px buttons and works with mouse, touch and gamepad: not changed. `Story.Offerings.available` now lists tonight's questions first, then carried-over important ones (story order), so tonight's stay at the top on a phone. Backup of the old Offerings in `Backup_SixNightStage1_20261220`.
  - Tested with the live modules: Night 5 with nothing asked shows its 2 visible questions first, then 7 carried over.
  - Not tested by hand: the Studio game view was frozen during the test (no keys, no camera), so the real menu still needs one look on PC and phone (Device Emulator).
- **N1_Tomorrow stops after Night 2 (2026-12-20, v871).** New question field `LastNight` (checked in `QuestionBank.open`). "Who comes tomorrow?" carries over to Night 2 only; once he has come it is out of date.
- **Stage 3 done (2026-12-20, place v872).** Night 1 has one envelope (counter); the shed and coffee-drawer envelopes are in `ServerStorage.Backup_SixNightStage3_20261220` (with the original Envelopes and Deliveries scripts; the coffee drawer lost its EnvelopeDrawer tag). `Story.Envelopes`: each visit brings `PER_VISIT` = 2 new envelopes on Nights 2-5 (replaces the top up to 3-4), unused ones carry over on the worktop, none on Night 6. `Story.Deliveries`: VISIT_WINDOW is 12:00 AM (minute 60) on Nights 2-5 (was up to 5 AM on Nights 3-5).
  - Tested in Play: Night 1 world has only N1_Counter and no visit. Night 3 visit time = minute 60; forced delivery put exactly N3_Delivery1-2 on the worktop and they are the player's (EnvelopesGone). Delivery logic: 2 per night, no extra on a second call, nothing on Night 6.
  - Economy not changed: Night 1 pays ~$72 and now only $20 goes into an envelope (was $60 for three).
  - Seen, not from this change: Customers.dropAll error "Parent property of Item is locked" when he panics customers (line 593).
- **Stage 4 done (2026-12-20, place v873).** `Story.CellarKey`: the key lies at the lone pine one game hour after the player first knows K_Key (asked "How do I go below?"); a due time past 5 AM moves to 12:00 AM the next night. Saved as `Story.KeyDue = {Night, Minute}`, wiped by START OVER. Seeing the dance on CAM 01 (K_KeyTree) is still needed too. `Systems.Basement`: the cellar doors stay chained every night until someone uses his key (no more open-for-all from Night 3); a blown fuse still opens them. Dev menu: CELLAR + KEY -> "Key timer (1 game hour)"; "His key at the pine" now skips the hour. Backups: `ServerStorage.Backup_SixNightStage4_20261220`.
  - Tested in Play (game's own modules, via the dev command): asked Night 2 minute 7 -> due minute 67; not there at 65, there at 67. Asked at 4:05 AM (minute 305) -> due Night 3 at 12:00 AM. Night 3, no key, fuse fine -> chained.
  - Not tested: taking the key and opening the chain with it (prompts can't be pressed from MCP). That code was not changed.
- **Cellar is key only (yungpl4to, 2026-12-20).** A blown fuse no longer opens the cellar doors. `Systems.Basement` sets Trapdoor attribute `Chained`; `NightEvents.outage` only blows a fuse when the cellar was opened with his key this shift, otherwise the outage is a generator stall (pull cord in the shed). Tested: Night 3, fuse blown, no key -> still chained; outage while chained -> stall. Not tested: a fuse after the key opened it (prompt can't be pressed from MCP). The dev "Blow a fuse" button still forces a fuse.
- **Stage 5, part 1: the basement light rule (2026-12-20, place v876).** Decisions (yungpl4to): a wall switch at the stairs (not the flashlight); the old exit hint only after the Night 3 answer; the clue is a scratch "he waits where it's dark".
  - New props `Basement.StairLight`: switch at the foot of the stairs, conduit, caged stairwell bulb, the scratch (SurfaceGui).
  - New `Story.StairLight`: the switch toggles the bulb (model attribute On). Climbing out with it off: he waits at the top, `Systems.Lamplighter` new BindableFunction `StairKill` stands him in front of you and plays his ritual kill. The light goes off once the cellar is empty 3 s, and at every new shift. Player attribute LightRule (from K_LightRule) gates `BasementExitHint`.
  - Dev menu CELLAR + KEY: "Stairs, light off" (opens the hatch via new `Basement.DevOpen`), "Learn light rule". Backups: `ServerStorage.Backup_SixNightStage5_20261220`.
  - Tested in Play: dark climb -> killed at the hatch ("he was waiting"); light on -> walked out alive; light off again 5 s later. Not tested: pressing the switch prompt by hand (set by attribute in the test, same code path after the press).
  - Exit hint text changed (yungpl4to OK, 2026-12-21, v883): "Turn the stair light on before you climb out." (ReplicatedStorage.HintConfig, was "Keep your light on while exiting the basement.").
- **Stage 5, part 2: the Holy Light (2026-12-21, place v889).**
  - New prop `04_Props.OfferingTree.TreeCandle` (tag TreeCandle): a tall candle on a dish by the altar, shown only to players who asked "Where is the Holy Light?" (K_HolyLightHow; player attribute CandleHere). Take -> K_Candle.
  - `04_Props.HolyLight` is now the empty lamp: its candle and flame hidden (part attribute Look = 1), its PointLight moved to the Stage 5 backup. Prompt "Light it": with the candle -> K_HolyLight (the lamp is yours, hidden for you); without -> toast "It's empty. It needs a flame".
  - `Story.HolyLight` rewritten to own both. `CellarKeyClient` shows the candle per player, and now also hides parts that stream in after their model (fixes a pickup showing to everyone on load; affected the key and lamp too).
  - Dev menu NIGHT 3 STORY: "Candle at the tree", "Empty lamp (Holy Light)".
  - New player-facing text (change if you want): "You take the candle. The flame doesn't move" and "It's empty. It needs a flame". Kept: "The holy light. It's warm".
  - Tested in Play: candle hidden until asked, shown after; lamp shows empty with the "Light it" prompt; flags saved across play sessions. Not tested: pressing Take / Light it by hand.
- **Stage 5, part 3: Dan's tape (2026-12-21, place v893).** Spec: yungpl4to's "Dan's VHS recording" prompt. Decisions (yungpl4to): moves keyframed in code, no uploaded animations; Dan is an R15 body built in Studio; no mouth tape, he speaks; the real ritual chamber gets the centred chair and one hanging bulb.
  - Same player as the first tape: `TapeSceneClient` plays `WatchingTape = "Dan"` through its new child module `DanTape` (same cassette-in shot, screen, static, sounds; the Elias tape is unchanged in the else branch). `Story.TapeTV` plays Dan's tape once you hold K_DanTape; watching it to the end saves K_DanTapeSeen and does nothing to the cellar.
  - Set: `ReplicatedStorage.Story.DanSet` is a copy of `Basement.RitualChamber`, placed 2500 studs to the side at the same depth (deeper, the fog turns solid). Re-copy it if the chamber changes. Camera: fixed in the chamber's south-east corner; the real chamber has the matching wall camera (`Lights.CornerCamera`).
  - Real chamber: new `Dressing.RitualChair` in the centre (cut ropes left on it) and `Lights.HangingBulb`. The old small seat is in `ServerStorage.Backup_DanTape_20261221` with the script backups.
  - Dan: `ReplicatedStorage.Story.Dan` (R15 body, messy dark hair, faded hoodie, jeans, sneakers, a face with eyelids, eyes and mouth, ropes). `ReplicatedStorage.Story.DanRig` poses him and holds the 8 reusable moves: RaiseHead, LookAtCamera, Struggle, LeanForward, Speak, LookOff, Freeze, LookBack (plus Slump). Night 6 can reuse it.
  - The 77 s follow the spec beat by beat. Lines verbatim as subtitles, no voice. Tells: two blinks in the whole tape, he listens off camera, the mouth stays open a beat after "save me", and after the look away he is completely still (no breath, no tremor).
  - Cassette label: "DAN — DO NOT ERASE" in marker. Sounds (Roblox licensed): low hum, quiet breaths, chair creaks, tape static, silence before the end.
  - Dev menu CELLAR + KEY: "Dan's tape (plays it)".
  - Tested in Play: the whole tape runs, subtitles at the right times, K_DanTapeSeen saved, no errors. NOT seen: the picture itself. Studio was not drawing 3D during the test (a test block in front of the camera didn't show either). yungpl4to needs to watch it once.
- **Stage 6: Night 6 and the manager (2026-12-21, place v895).** Decisions (yungpl4to): the Holy Light is a prompt on him while you hold it; it burns him away (option A, a stand-in until yungpl4to adds the animation); without it he says the line and the Lamplighter kills; at 12 AM on Night 6 the Lamplighter comes to drop a note that reveals part of the story.
  - `shiftclock` MAX_NIGHT 6. Night 6 values added: Deliveries (visit 12 AM, senses, find chance), Lamplighter chase, OmniPredatorConfig. NightPlan reuses Night 5's customers. Night 6 card: no line written, a random one shows. Also fixed: the end of the shift now waits for Dan's tape too.
  - **12 AM note:** `Story.Deliveries` leaves `LamplighterNote` on the worktop after the Night 6 visit (no envelopes). Text: `ReplicatedStorage.Story.Notes.N6_LamplighterNote`. **Placeholder, yungpl4to writes it.**
  - **Holy Light item:** Carry item `HolyLight` (glowing lamp in hand). Since 2026-12-23 it has its own box next to the hotbar from the moment you light the lamp (player attribute HasHolyLight, `Systems.KeyItems`) and is never carried in the hand. On Night 6 the manager talks first, then the prompt opens within 10 studs of him.
  - **3 AM manager:** new `Story.ManagerNight6` (server) + `ManagerNight6Client`. A copy of ServerStorage.ManagerModel walks in from the lot (pathfinding) to the nearest clerk and stops 7 studs away. Holding the light: prompt "Shine the Holy Light" (only you see it) -> flash + beam, he chars and turns to ash, the ritual key drops ("Ritual key" / "Take" -> K_RitualKey, toast "You have the ritual key", the clock stops: Shift.FinalHold). Knowing K_HolyLight but not using it: he waits 20 s, then the line. No light: "If you had made enough offering, you would have made your way out." (manager subtitles), he steps aside, `Lamplighter.FinalKill` (new BindableFunction).
  - Animation slot: `EXPOSE_ANIMATION` at the top of `Story.ManagerNight6`.
  - Dev menu: "Night 6"; NIGHT 6 group: "Manager now (with Holy Light)", "Manager now (no Holy Light)", "Lamplighter's note (Night 6 first)". Backups: `ServerStorage.Backup_SixNightStage6_20261221`.
  - Tested in Play: no light -> walked in, line at the counter, Lamplighter kill, "Died". With light -> HolyLight in hand (with glow), prompt shown, shine (dev hook, same checks) -> burned away, key dropped. Clock stops with FinalHold and resumes without. Night 6 visit left the note, 0 envelopes. NOT tested by hand: pressing the prompts (shine, take key), the visuals (Studio wasn't drawing 3D).
  - Open: after the key the clock stops and nothing ends the night until Stage 7. New player text to review: "You have the ritual key", "Free a hand for the Holy Light".
- **Stage 7: the chair and the two endings (2026-12-21, place v907).** Decisions (yungpl4to): a dramatic chair scene, then two buttons, "Untie him and leave" / "Sacrifice him and leave" (both say "and leave"; only one is true); the first choice decides for the server and everyone watches it; the ending names on the card are the same two lines. Default (not asked back): after the card, a fresh run on Night 1.
  - Server `Story.Finale`: prompt "Go to him" on the chair seat (Night 6, needs K_RitualKey, 12 studs). Pauses the world (DeathScene hold "Finale"), the chooser gets the buttons. Saves `PlayerData.Endings` (A_Untie / B_Sacrifice, kept forever) + RunsCompleted, then wipes the story, Night 1 (shift Result "Ending"). Chooser leaves before picking: cancelled.
  - Client `FinaleClient` (+ `FinaleChamber`, `FinaleBedroom`), using the intro's own director (bars, subtitles, HUD hidden):
    - Night 6: Dan tied in the real chair (Story.Dan + DanRig, never blinks); the loose cut ropes are hidden while he's there.
    - Chair scene: slow push in, he raises his head and looks at you, then the choice.
    - **A:** the ropes come off, candles flare red, the bulb dies, he snaps to look at you, his body goes black into the Lamplighter (client puppet) rising behind the chair, he lunges, hard cut. Then your view from the chair, him bending down to you. Fade.
    - **B:** candles flare gold, Dan goes still and glows, the Lamplighter rises and reaches, then convulses and bursts; seven pale lights circle and bow ("Thank you." / "One wish. Anything."), "I want my friend back.", white. The bedroom: he wakes at the desk, the phone rings ("Dan", incoming call), he answers: "Yo, you there?" / "Why aren't you picking up?" / "Hop on, man. I've been waiting." Fade.
    - End card: the ending's line + "Ending N of 2 found", stays until Night 1 runs.
  - Lines in `IntroConfig` (Config.Dialogue Fin_* / Call_*, Speakers Seven + Dan). **Drafts to approve:** "Thank you.", "One wish. Anything." Card text "Ending N of 2 found".
  - Stand-ins: the seven are lights, not bodies; Dan's merge is a black glow + fade; sounds are licensed ones already in the game; the phone ring is the intro's stand-in buzz. No skip button during the finale.
  - Dev menu NIGHT 6: "The chair: choose now", "Ending A (untie)", "Ending B (sacrifice)". Backups: `ServerStorage.Backup_Stage7_20261221`.
  - Tested in Play (dev buttons, solo): both endings run start to finish with no errors, subtitles in order, the bedroom call, the card, then Night 1 running, camera back to normal. NOT checked: how it looks (Studio wasn't drawing 3D), the buttons by hand, phone screens, two players.
- **Stage 8, part 1: exploit and save checks (2026-12-21, place v909).**
  - Exploits: every story step is checked on the server: tree questions (menu open, cooldown, near the tree), the tapes (started at the TV, minimum time), the dance (seed + time), candle (only when it's there), lamp (needs the candle), cellar key, steel door (K_RitualKey), the manager's light (holding it, in range), the ritual key (in range), the chair (Night 6, K_RitualKey, in range; only the chooser picks). DevTools does nothing outside Studio.
  - Save: every story flag is in the saved profile (PlayerData.Story). Fix: the story wipe and Night 1 now happen the moment the ending is chosen (with the ending save), not after the scene, so leaving mid-ending can't bring the old Night 6 back. Tested: during the ending the story was already empty, SavedNight 1, the ending counted.
  - Known and accepted: rejoining Night 6 after taking the ritual key keeps the key (the night restarts, the door still opens).
- **Ending A rebuilt (2026-12-21, place v911).** Spec: yungpl4to's reference board + "ENDING A: UNTIE HIM AND LEAVE" prompt. 75 s, played on every screen from one server clock moment (`workspace:GetServerTimeNow`), so subtitles and the room line up for everyone.
  - After "Untie him and leave" the chooser holds "Hold E to untie" / "Hold to untie" (1.6 s, fill bar); others see "<name> is untying him...". Starts anyway after 25 s.
  - 0-15 ropes come off in three pulls, he raises his head: "You actually came back." / "I knew you would." 15-25 "Don't turn around." / "It isn't behind you.", every candle out at once, the bulb flickers. 25-35 candles back red, red grade, the room "breathes" (FOV), the CCTV turns to him. 35-47 he leans forward into black, the Lamplighter behind the chair: "You should have left me here." / "Now you can stay." 47-55 you turn to the steel door: the server slams and locks it (Systems.Basement ChamberDoor "Slam"); he's gone, then in your face, cut. 55-62 black, creaks, you in the chair (a copy of Dan's body in your skin colour and a dark jacket), the ropes tighten in three pulls. 62-75 he bends down, lantern brightening on you; the CCTV feed from straight above ("CAM 0 REC 03:14:07"), NO SIGNAL, black, a last rope pull.
  - End card: ENDING A / UNTIE HIM AND LEAVE / "You were never supposed to save him." (Ending B card: ENDING B / SACRIFICE HIM AND LEAVE.)
  - Fix: the steel door now closes and locks again when a new run starts (ChamberDoor "Reset"); it used to stay open.
  - Sounds (Pro Sound Effects, licensed): Candles Blow Out 9113702967, Bow Stretches Wood Creaking 9125407481, Steel Lockers 9119634225 + the tape's static/hiss.
  - Not done from the prompt: first-person hands untying the knots (no hand rig; would need an animation). Backups: `ServerStorage.Backup_Stage7_20261221` (*_beforeEndingA).
  - Tested in Play (dev, solo): every beat on time (lines 11.5-43.5 s, Lamplighter 35, door slam 48.3, chair 54.5, CCTV 66.9, card 75), Night 1 after, nothing left behind (no tint, camera normal). NOT checked: how it looks, the hold button by hand, two players.
- **Ending A v3 (2026-12-21, place v919).** yungpl4to's v3 board: Dan turns into the Lamplighter, ties you up, the ritual, the kill. 95 s, same shared server clock.
  - 0-15 untie (as v2). 15-25 "Don't turn around." / "It isn't behind you.", every candle out, the steel door slams at 22 (server).
  - 25-43 transformation: his head tilts too far, he goes black in the chair, the Lamplighter unfolds up out of him (smoke, whispers). Dan: "You thought you were saving me." Then "???" (the Lamplighter): "You should have left me here." / "But you untied me. Now... it's your turn."
  - 43-58 he comes at you, black, creaks, you wake tied in Dan's chair looking at the floor, look up: he's there.
  - 58-70 the ropes tighten in three pulls, you struggle (shake). "Stay still."
  - 70-86 the ritual: candles relight red in a ring round the room, the floor symbols glow neon, the lantern raised. "One body." / "One soul." / "One more night."
  - 86-95 the lantern fades, the corner CCTV shows you not moving, NO SIGNAL, black. Card unchanged.
  - Tested in Play (dev, solo): every beat on time, card at 94.9 s, Night 1 after, symbols/lights/camera restored. NOT checked: how it looks, two players.
- **Ending A, played in game, part 1 (2026-12-21, place v921).** yungpl4to: no cutscene, "it actually happens in game". Plan: untie him yourself, his lines, the trap, he turns into the Lamplighter, you run, he catches you, the chair, the ritual, death, end card. Death is certain. Other players just watch (the Lamplighter only wants the chooser).
  - Built: after "Untie him and leave" the chair scene hands control back. Four rope prompts on Dan (left wrist, right wrist, legs, then the chest last); only the chooser sees and can use them (server checks, other screens hide them). Each rope vanishes with a creak, he shifts and looks at you. Rope 1 "You actually came back.", rope 2 "I knew you would." (the manager's subtitle card, name DAN, his mouth moves). Last rope: "Don't turn around." / "It isn't behind you.", every candle out and the red lights off for everyone (server), the bulb flickers down, the steel door slams shut.
  - The world stays paused (no clock, no roaming Lamplighter). Ropes, candles and lights reset on abort and on the next run.
  - NOT built yet: everything after the trap. For now the game stops there (phase "Trapped"). The v3 cutscene code is still in FinaleChamber.untie, unused; parts of it (you in the chair, CCTV) will be reused.
  - Tested in Play (dev auto-untie): prompts, ropes, lines, candles out, control back, no errors. NOT checked: how it looks, untying by hand, two players.
  - Backups: `ServerStorage.Backup_EndingAPlayable_20261221`.
- **Ending A, played in game, part 2 (2026-12-21, place v926).** After the trap, all real and server-driven (Story.Finale), the real Lamplighter body borrowed from the brain (Lamplighter.BorrowBody):
  - Changing: Dan's head tilts too far, he goes black, smoke, gone; the Lamplighter stands where he sat. Dan: "You thought you were saving me." ??? : "You should have left me here." / "But you untied me. Now... it's your turn."
  - Hunt: he walks you down, 5 studs/s rising to 11 over 12 s (the passage through its mouth). Not caught after 25 s: he is behind you. Death is certain.
  - Captured: your screen goes black, you wake pinned in Dan's chair; Dan's 24 rope pieces on your body pull tight in three (a jolt each). He stands in front of you.
  - Ritual: "Stay still.", the candles relight red one by one round the room, the floor symbols glow, "One body." "One soul." (lantern held out, brighter) "One more night.", the lantern goes out, your screen fades. End card on black, then Night 1.
  - Everything is put back after (body to the brain, you free, ropes gone, candles/symbols/lights restored), also if the chooser leaves or the shift ends. Other players watch; he only wants the chooser.
  - The v3 cutscene code (FinaleChamber.untie) is removed. Backups: `ServerStorage.Backup_EndingAPlayable_20261221`.
  - Bug fixed in testing: the end card step crashed and left the screen black into Night 1 (a helper defined below its user).
  - Tested in Play (dev, standing still): every phase in order, card at 63 s, Night 1, cleanup complete, no errors. NOT checked: how it looks, really running from him, the sitting pose/rope fit on your avatar, two players.
- **Stage 6 again: the manager turns into bats (2026-12-23, place v1040).** Replaces the ash burn.
  - Hold E 1.6 s with the Holy Light (`Story.ManagerNight6`): he shields his face, then comes apart into bats (48 on High, 34 Medium, 24 phone, 18 Low). Let go early: he recovers.
  - The server finds the way out and opens the front doors for them (`HoldUntil` on the door, read by `Systems.AutoDoors`). They fly to the offering tree. The ritual key falls where he stood.
  - The lamp in the hand is a real model now (`StoreModels.HolyLamp`), and it goes up while you shine.
  - `StarterPlayerScripts.OfferingCrows`: seven crows. They watch you, shout when you come close, go quiet when the tree takes a gift, and all fly up when the gift is used or the bats arrive.
  - Dev menu: STORY 5-6 "In front of you (hold E)", "Bats now"; SCARES "Crows fly up". Pictures: `assets/holy-light/screenshots/`.
  - NOT checked: sound by ear, two players, a real phone.
- **Stage 5, part 2 changed (2026-12-23, place v1044):** `TreeCandle` shows for everyone from Night 5 (`CANDLE_NIGHT` in `Story.HolyLight`), asked or not. Before, only after "Where is the Holy Light?".
