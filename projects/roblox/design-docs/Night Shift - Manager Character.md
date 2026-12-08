---
type: design-doc
status: in the game, clips uploaded and wired into the welcome (2026-12-05)
created: 2026-12-04
---
# Night Shift - Manager Character

Related: [[Night Shift - Manager Welcome Prompt]], [[Night Shift - Story (The Failed Ritual)]], [[Night Shift - Protagonist Model]]

## Core idea
An ordinary night-shift manager who moves just slightly wrong. Not a monster. The contrast with the Lamplighter: the Lamplighter is unnatural, the manager is controlled.

The story already says he is friendly on top and scared underneath, keeps glancing at the trees, and never explains the cult. The "slightly wrong" movement has to fit that. My read: he is not a monster, he is a man who has done this handover many times and knows what happens next. His stillness is fear held down, not menace. That makes the stare and the look-back land harder.

## What exists in the game now
- `ServerStorage.ManagerModel`: blocky placeholder. R15, 5.2 studs, FaceControls, no clothes or textures.
- `ServerScriptService.Systems.Manager`: welcome steps A-E are built. It loads `ManagerConfig.IdleAnimation` and `ManagerConfig.WalkAnimation` through the Humanoid's Animator.
- Swapping the model needs zero script changes: same name, Humanoid, PrimaryPart = HumanoidRootPart.
- New animations plug in as extra IDs in `ManagerConfig`. No new controller is needed.

## Look (proposal)
- Age 50-58. Slim, slightly tall: about 5.6 studs (the protagonist is 6, the placeholder 5.2).
- Pale, weathered face, slightly sunken cheeks, deep-set steady eyes, subtle wrinkles.
- Short neatly combed dark-grey hair.
- Neutral, polite expression. No glowing eyes, deformities or horror makeup.
- Dark charcoal manager blazer or work jacket, white shirt, thin black tie.
- Old-fashioned rectangular name badge (plain, no real brand). Old wristwatch on the left wrist (used by the "checks his watch" beat).
- Black formal trousers, worn polished black shoes.
- From your references: the hallway man in the long dark coat (silhouette and stiffness) and the bald manager in the suit and tie (face: tired authority, not evil).

## How it gets built
- Same pipeline as the protagonist: Roblox AI avatar generator, npc pipeline, dynamic head, standard R15. Clothes are baked into the body, so nothing clips when he moves.
- **This uploads the generated model as a permanent asset on your account.** That needs your OK.
- It goes into `ServerStorage.AssetStaging.Manager_V1`. The live placeholder stays until you approve the look.
- The name badge and watch might come out wrong from the generator (garbled text, like the protagonist's vest). If so, they become small separate props.

Generator prompt (draft):
> A realistic tired gas station night manager, a man aged about 55, slim and slightly tall, pale weathered face, slightly sunken cheeks, deep-set eyes, short neatly combed dark grey hair, subtle wrinkles, neutral calm expression. Dark charcoal manager blazer, white collared shirt, thin black tie, small plain rectangular name badge on the chest, old silver wristwatch, black formal trousers, worn polished black leather shoes. Realistic proportions, muted colours, no logos.

## Design sheet I will show you (stage 1)
Screenshots from the real model in Studio:
- front, side, back
- face close-up
- uniform details (badge, tie, watch)
- neutral standing pose, walking pose, look-back pose (posed by hand on the rig)

Then I stop for your review.

## V1 result (2026-12-04)
- Generated in the separate test place "Place1" (unsaved), not in the game. Model: `Workspace."Manager V1"`, at (30, 3, 30), facing -Z.
- R15, 6.05 studs tall, 16 parts, 15 SurfaceAppearances, dynamic head with FaceControls. Joints are AnimationConstraints with standard R15 names.
- The look matches the brief: grey combed hair, weathered face, sunken cheeks, deep-set eyes, charcoal suit, white shirt, thin black tie, black shoes, silver watch on the wrist.
- Missing or off:
  - **No name badge.** Better as a small separate prop anyway.
  - Slightly pale and yellowish lower lip in the texture.
  - The rest head tilt looks a bit upward.
  - 6.05 studs is a little taller than the planned 5.6. Easy to scale.
- Design sheet: `projects/roblox/assets/manager/` (01 front to 08 look-back pose). The poses were made by rotating the joint attachments in Edit mode. They are stills, not animations.

![[01_front.jpg]] ![[04_face.jpg]] ![[08_pose_lookback.jpg]]

## Stage 2: Manager_Walk (2026-12-04, built, waiting for review)
- Lives in the test place (saved as "Untitled Experience"): `ServerStorage.ManagerAnims.Manager_Walk` (KeyframeSequence). Not uploaded yet, and not in the game.
- Loop of 36 frames at 24 fps = 1.5 s. Keys: contact, passing, contact, passing.
- Legs:
  - Hips +24 / -20 deg, steps of 2.16 studs.
  - Swing knee bends 36 deg so the foot clears the floor.
  - Heel strike (ankle -12) and toe push (+16).
  - The legs use linear timing so the planted foot moves back at a constant speed.
- Upper body:
  - 6 deg forward lean.
  - Arm swing only 3-4.5 deg, with the left arm swinging less than the right.
  - Elbows slightly bent.
  - Body bobs 0.16 studs.
- **The "wrong" detail:** the neck cancels the torso's sway, so his head stays almost perfectly level and steady while his body walks. It looks normal at first glance and odd after a few seconds.
- **Foot-matched speed: 2.9 studs/s.** Planted-foot drift measured at 2.5 / 2.9 / 3.3 studs/s: 0.34 / 0.18 / 0.52 studs/s median. The first version, with smooth easing on the legs, slid at 2-3.5 studs/s.
- The game's manager currently walks at `ManagerConfig.WalkSpeed = 9`. To match, either:
  - set it to 2.9: realistic and very deliberate, but the tour gets slow;
  - or keep it faster and scale the clip: `walk:AdjustSpeed(WalkSpeed / 2.9)`. The cadence gets quicker but the feet still don't slide. Up to about 4.5 still reads as a calm walk.
- Clip: `projects/roblox/assets/manager/walk_v2.mp4`.

## Stage 3: Manager_LookBack (2026-12-04, built, waiting for review)
- `ServerStorage.ManagerAnims.Manager_LookBack` in the test place. 4.5 s, not looped, Action priority. 55 keys (every 2 frames), each joint on its own eased curve.
- Timing (s):
  - 0-0.3: still, feet planted.
  - 0.3-1.15: head turns about 56 deg to his right.
  - 0.55-1.4: torso follows to 22 deg. The shoulders start about 0.25 s after the head.
  - Hips and legs never turn.
  - 1.5-2.15: holds the stare.
  - 2.15-2.55: small head tilt (8 deg), then a pause.
  - 2.8: a tiny flick of the left hand.
  - 3.25-4.15: the head turns forward first, the torso follows, and he is back to neutral at 4.35.
- Head plus torso is about 80 deg in total, inside a believable range.
- **Eyes:** a body animation can't move the eyes. The sequence script fades `FaceControls.EyesLookRight` up to 0.7 from 1.0 s and back down from 3.3 s, so his gaze lands on the camera. The Manager script will need the same few lines.
- **How it chains (tested in Play):**
  1. The walk slows over 0.6 s (WalkSpeed and walk speed scale down together).
  2. He stops, and the walk fades out over 0.35 s while the look-back fades in.
  3. When the look-back ends, the walk fades back in and he walks on.
- It only turns to his right. A left-side version is a mirror copy if needed.
- Clip: `projects/roblox/assets/manager/lookback_v1.mp4`. Eye close-up: `09_lookback_eyes.jpg`.

## Stage 4: Idle, head tilt, twitches, eyes (2026-12-04, built, waiting for review)
All of these are in the test place under `ServerStorage.ManagerAnims`. Nothing is uploaded.

| Clip | Length | What it does |
|---|---|---|
| Manager_Idle | 8 s loop, Idle priority | Arms down, slight lean. One normal breath (chest and shoulders rise less than 1 deg, 0.012 studs), one shallower breath, then about 2 s where he barely moves at all. Tiny head drift under half a degree. |
| Manager_HeadTilt | 2.4 s | 7 deg sideways tilt with a slight nod, held 1 s, then back. Neck only. |
| Manager_Twitch_Head | 0.5 s | 3.5 deg snap in 2 frames, eases back. |
| Manager_Twitch_Shoulder | 0.6 s | Right shoulder jerks up about 3.5 deg, eases down. |
| Manager_Twitch_Hand | 0.7 s | Right wrist double-flick. This stands in for the finger twitch: the generated rig has no finger bones. |

- **Layering:** the tilt and the three twitches contain only their own joint. Their parent joints are weight-0 placeholders, so they play on top of the idle without stopping the breathing. Tested: the torso moved 0.03 while the tilt played, not the 4.7 deg it would if overridden.
- **Eyes and blinks:** `ServerStorage.ManagerAnims.ManagerFace` (ModuleScript) runs beside the Animator.
  - Blinks every 6-12 s: closed in 0.06 s, held 0.05 s, open in 0.14 s.
  - Eyes drift a small random amount every 3-7 s.
  - `hold(true)` and `lookRight(amount)` let a scripted stare take over the eyes (used by the look-back).
- **Planned in-game timing:** one random twitch every 20-40 s, never during dialogue or a stare. The head tilt only during dialogue, at most once per conversation. The demo runs everything faster so it all fits in 21 s.
- Clip: `idle_twitches_v1.mp4`. Order in the clip: hand twitch at 4 s, head tilt at 8.5 s, head twitch at 13 s, shoulder jerk at 16.5 s, with blinks throughout.

**Recording fix (2026-12-04):** the MCP tool resets a scripted camera to the player camera after each call, so the first walk and look-back clips probably showed the wrong view. All three clips (`walk_v2`, `lookback_v1`, `idle_twitches_v1`) were re-recorded with the camera held every frame. Checked: the camera stayed in place during recording.

**Elbow fix (2026-12-04):** the elbows in Walk, LookBack and Idle were bent slightly backwards (hyperextended). Fixed and rebuilt. The three clips above were recorded before the fix, so the arms in them look a bit straighter than the current version.

## Stage 5: the rest of the set (2026-12-04, built, waiting for review)
All in the test place under `ServerStorage.ManagerAnims`. Nothing uploaded, nothing in the game.

| Clip | Length | What it does |
|---|---|---|
| Manager_Stop | 0.9 s, full body | One short last step brings the back foot level, the torso settles forward and back. Ends in the idle stance. |
| Manager_TurnAround | 1.7 s | The script turns the root 180 deg over 1.5 s. The clip leads with the head (35 deg by 0.35 s), the torso follows, and the feet step in place three times. |
| Manager_Talking | 6 s loop, upper body only | One restrained palm-up gesture forward with the right hand (1.2-3.3 s), two small slow nods. The idle keeps breathing underneath. |
| Manager_Standing_Stare | 8 s loop, upper body only | Chin down 11 deg, dead still, a very slow lean in and back. Eyes on the player come from FaceControls. |
| Manager_WalkAway | 3.5 s, neck and waist only | Plays over the walk. Starts still looking back over his right shoulder (head 55, torso 18), holds 1.2 s, then slowly faces forward by 3 s. |
| Manager_TieAdjust | 3.6 s, right arm and neck | Hand up to the knot by 0.95 s, two small tugs, head down 24 deg, then the arm drops and the head comes back up. The script then turns his eyes to the player. |

- **How the tie pose was made:** angle guessing gave salute-like poses. I put an IKControl on the right arm in Play, aimed the hand at the knot, baked the solved shoulder and elbow angles into the clip, then nudged the shoulder 8 deg so the fingertips land on the knot (0.24 studs off).
- **Talking fix:** the first version swung the forearm out to the side. Turned the shoulder 25 deg inward so the hand comes forward, about 1 stud in front of him.
- Clip: `rest_of_set_v1.mp4` (26 s). Order: walk in, stop, idle, talking, tie adjust, eyes to camera, stare, turn around, walk away looking back. Stills: `10_tie_adjust.jpg`, `11_talking.jpg`, `12_walkaway.jpg`.
- No fingers on this rig, so the tie "grip" is the whole hand at the knot, not a pinch.

![[10_tie_adjust.jpg]] ![[11_talking.jpg]] ![[12_walkaway.jpg]]

## Integration plan (2026-12-04, waiting for your OK)
Approved set logged in `decisions/log.md`. Nothing below has been done yet.

### What the game has now
- `Systems.Manager` loads only `Config.IdleAnimation` and `Config.WalkAnimation` (Roblox defaults), and sets every track to `Looped = true`.
- He is anchored and moved with `PivotTo` at `Config.WalkSpeed = 9`, hurrying out at `Exit.HurrySpeed = 15`.
- `face()` snaps his whole body to a new direction in one frame.
- `leave()` already does `walk:AdjustSpeed(HurrySpeed / WalkSpeed)`. That assumes the walk clip's own speed equals WalkSpeed. Ours is 2.9.
- `standing()` uses `humanoid.HipHeight` to put his feet on the ground, so the new model's HipHeight must be right.

### Step 1: bring him over (you, 2 minutes)
1. Test place: in **Explorer**, click `Workspace > Manager V1`, press **Ctrl+C**.
2. Game place: click `ServerStorage`, press **Ctrl+V**.
3. Same for `ServerStorage > ManagerAnims` (the clips and the face module).
- Why you: the tools can't copy between two open places. Copy-paste keeps the textures.
- I then check HipHeight, root orientation and collisions, rename `ManagerModel` to `ManagerModel_Placeholder` and move it to the archive folder, and name the new one `ManagerModel`. Zero script changes needed for the swap itself.

**Step 1 done (2026-12-05).** Copied over by Claude with Studio copy-paste.
- `ServerStorage.ManagerModel` is now the generated manager. The placeholder is in `ServerStorage.Archive_2026-12-05_ManagerPlaceholder`.
- `ServerStorage.ManagerAnims` holds the 13 clips and `ManagerFace`.
- Two fixes so the existing script places him right: `HipHeight` 0 to 2.89, and the root's `PivotOffset` (3 studs down, at his feet) reset to zero. Without these he floated 6 studs up.
- Checked in Play: feet on the ground (0.0001 studs off), facing the cab drop-off. He still uses the old default idle and walk until step 3.

### Step 2: upload the 13 clips (permanent, needs your OK)
- Walk, Stop, LookBack, Idle, HeadTilt, Twitch_Head, Twitch_Shoulder, Twitch_Hand, Talking, Standing_Stare, WalkAway, TurnAround, TieAdjust.
- I'll try the Open Cloud upload first. If it isn't allowed for animations, I give you the clicks for the Animation Editor's **Publish to Roblox**.
- Each ID goes into `ManagerConfig.Animations`. The face module needs no upload.

**Step 2 done (2026-12-05).** All 13 uploaded through Open Cloud to your account (user 7191857114), every one moderation-approved. Each loads in Studio with the same length, loop and priority as its source clip. The uploaded tie adjust puts the fingertips 0.24 studs from the knot, same as the original.

| Clip | Asset ID |
|---|---|
| Manager_Idle | 138293746034296 |
| Manager_Walk | 138920607648381 |
| Manager_Stop | 138390806740863 |
| Manager_LookBack | 88928745126236 |
| Manager_HeadTilt | 77978024232503 |
| Manager_Twitch_Head | 95487013643633 |
| Manager_Twitch_Shoulder | 71621085379108 |
| Manager_Twitch_Hand | 76311605061649 |
| Manager_Talking | 101759634353538 |
| Manager_Standing_Stare | 103576365195599 |
| Manager_TurnAround | 97509657695038 |
| Manager_WalkAway | 90554416553948 |
| Manager_TieAdjust | 71041361915952 |

- The IDs are also stored as an `AssetId` attribute on each KeyframeSequence in `ServerStorage.ManagerAnims`.
- Source files: `projects/roblox/assets/manager/anims/*.rbxm` (exported from Studio with SerializationService).
- Wired in on 2026-12-05 (Step 3).

### Step 3: wire them into the welcome (only `Systems.Manager` + `ManagerConfig`)
| Moment in the welcome | Clip |
|---|---|
| Always underneath | Idle |
| Every walk | Walk, sped up with `AdjustSpeed(speed / 2.9)` so the feet don't slide |
| Arriving at a stop | Stop |
| Each subtitle line | Talking |
| Once during the opening lines | HeadTilt |
| Player falls behind during the tour | LookBack instead of snapping his whole body round |
| Waiting for the player's action (nozzle, generator) | Standing_Stare, eyes on the player |
| Turns over 90 deg | TurnAround over 1.5 s instead of the snap |
| Just before "Rules. Your name tag." | TieAdjust |
| Hurrying to the car | Walk + WalkAway (looks back at the player) |
| Random, every 20-40 s, never mid-line or mid-stare | One of the three twitches |

- Eyes and blinks: `ManagerFace` runs on the server next to the Animator, eyes locked on the player he is talking to. FaceControls replicate like any property.
- Every non-loop clip gets `Looped = false`. Right now `load()` forces everything to loop.
- I show you the exact changed lines before editing, and back up both scripts to ServerStorage first.

**Step 3 done (2026-12-05).** Wired in and play-tested from Talk to shift start.
- New module `ServerScriptService.Systems.Manager.ManagerBody` owns every animation, turn, eye and twitch. `Systems.Manager` only says when.
- Changes from the table above:
  - Player falls behind (over 18 studs): Stop, turn to the player, Standing_Stare until they catch up. LookBack is a set beat instead, at waypoint 4 of the generator walk (`Stops[3].lookBackAt = 4`).
  - HeadTilt is on opening line 2.
  - Sharp corners (100 deg or more) mid-path: he stops and turns properly, no spinning mid-stride.
- Speeds: `WalkSpeed = 2.9` (clip at 1.0x), `Exit.HurrySpeed = 3.6` (1.24x).
- Backups: `ServerStorage.ManagerBackups_2026-12-05_Animations` (old `Manager` script, disabled, and old `ManagerConfig`).
- Test result: talk, all 3 stops, look-back, generator prompt, tie adjust, handover, WalkAway, car, `Shift.State = Running`, `ManagerDone = true`. The 60 s action safety net fired correctly when the nozzle was not used. No manager errors in the console.
- Skip and Night 2 tested 2026-12-05 (after the turn refinement): holding X mid-tour removes the manager and car, gives the note, starts the shift and removes the skip button. Night 2 starts with no manager, prompt or skip button.

**Refinement (2026-12-05, after your note "a bit too slow, turns unrealistic").**
- Speeds: `WalkSpeed` 2.9 to 3.4 (94 steps/min, about 1 m/s). `Exit.HurrySpeed` 3.6 to 4.2 (116 steps/min). He eases up to speed over about two steps (`WalkAccel = 5`), slows a little in corners and into each stop.
- Corners: he now moves the way he faces and starts each corner early (turn radius from `TurnRate = 120` deg/s). Measured: 0 deg sideways slip over 1,476 walking frames (was up to 75 deg).
- Turns on the spot:
  - Under 35 deg (`StepTurnAngle`): a quick weight shift.
  - 35 deg and up: the stepping turn clip for that side, sped up and softened for smaller angles. The body only rotates during the clip's steps, so no spinning on planted feet and no stepping after the turn ends.
  - The Stop clip fades out when a turn starts, so two sets of steps never overlap.
- New clip: `Manager_TurnAround_L`, a mirror of the approved turn-around for left turns (head and chest lead left). Uploaded 2026-12-05, asset **91895433665180**, approved. Before this, left turns used the right-turn clip, so his head led the wrong way. File: `projects/roblox/assets/manager/anims/Manager_TurnAround_L.rbxm`.
- `TurnAroundSeconds` removed from the config (no longer used).
- Backups: `ServerStorage.ManagerBackups_2026-12-05_Turns`.
- Tested in Play: full welcome from Talk to `Shift.State = Running`, no manager errors. Left turns 81-119 deg and right turns 81-167 deg all used the correct side's clip.

### Decisions for you
1. **Walk speed. Decided 2026-12-05: 2.9 / 3.6, then raised the same day to 3.4 / 4.2.** 4.5 / 7 was picked, then the user found the walk too fast. At 7 the clip runs 2.4x (193 steps/min), a running cadence on a walk. Proposed: 2.9 tour (clip's own pace, 80 steps/min), about 3.6 when hurrying (99 steps/min). Preview panel in the test place has a speed switch (2.2 / 2.9 / 3.6 / 4.5) to judge it.
   - Recommended: `WalkSpeed = 4.5` (clip at 1.55x, calm and deliberate). The tour takes about twice as long. `HurrySpeed = 7` (2.4x) still reads as hurrying to the car.
   - Or keep 9 and 15 and accept a quick shuffle.
2. **Height.** He is 6.05 studs, the player is about 5.4-6. Keep it, or scale him to 5.6 as first planned.
3. **Name badge prop.** Now or later.

### Test after
A fresh Night 1 from the cab: talk, full tour, handover, car leaves, shift starts. No console errors, skip works at every step, Night 2 has no manager. Real Studio focused for the look check.

## Animation plan (later stages, one at a time)
| Stage | Animation | Notes |
|---|---|---|
| 2 | Manager_Walk | Slower than normal, short steps, almost no arm swing, slight forward lean. About 36 frames per cycle at 24 fps (1.5 s). Speed matched to WalkSpeed so the feet don't slide. |
| 3 | Manager_LookBack | Head leads, then neck, then shoulders 0.2-0.3 s later. Hips stay forward. Hold 1-2 s, tiny tilt, turn back. Head turn capped at about 70-80 deg so the anatomy stays believable. |
| 4 | Manager_Idle, Manager_HeadTilt, Manager_SubtleTwitch | Near-still idle with slow breathing. Twitches are short separate clips, played rarely from the script (e.g. one every 20-40 s, never during dialogue). |
| 5 | Stop, TurnAround, Talking, Standing_Stare, WalkAway, tie adjust | After the first four feel right. |

How the clips are made: keyframes on the R15 joints, saved as KeyframeSequences, then uploaded as Animation assets so the Animator can play them. Each upload is permanent too, so I'll ask before each stage's upload.

Not doable: blinking and eye movement are not animation tracks on a standard rig. They come from FaceControls (EyesLookLeft/Right, EyesClosed) driven by a small loop in the existing Manager script. That is the same method the taxi driver uses for lip sync.
