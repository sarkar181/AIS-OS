# Night Shift: Ending A Master Implementation Prompt

yungpl4to's master prompt, pasted 2026-12-23. Built from [[Night Shift - Ending A Requirements Prompt]].

One change after the prompt: "Save me!" stays **subtitle only** (yungpl4to, same day). Pick 1A (recorded voice) can be added later.

## Build status

**Changed by yungpl4to the same day.** Sections about the ceiling, the stalk and the second face are replaced by this:

1. Two ropes only, left and right. Each one drops into a loose pile.
2. Dan fights the thing inside him: "Run. Run. RUN!" The door bursts open and you can run right then.
3. After he catches you: a short chair scene. He ties you, speaks a foreign line in your face, sits down in meditation, and every candle lights one by one.
4. The floor breaks. You fall into hell. The seven speak, then the burned Dan.

| Stage | What | Status (place v1032) |
|---|---|---|
| 1 | Sound sync test + preloader | built, needs yungpl4to's ears |
| 2 | Door + dev button | played |
| 3 | First-person untie, new rope | played |
| 4 | Dan fights it, chase, grab | played |
| 5 | Short chair scene | played |
| 6 | Hell, the seven, burned Dan, end card | played |
| 7 | 2 players + mobile soak test | not started |

## 1. Goal

Rebuild the Night Shift (Roblox, first-person horror) Ending A finale from the steel door to the end card so it feels claustrophobic, physical, and uncanny, fixing all late audio, implementing the interactive steel-door opening, and upgrading animation, lighting, camera work, and performance without visual clutter.

## 2. Non-Negotiable Rules

- **Perspective:** First-person throughout, except the grab (third-person). Avoid jarring cuts; ease camera transitions. No black-screen loading transitions (end-of-scene ember/fade is allowed only if explicitly specified in Section 5).
- **Content boundaries:** No blood, no gore, no monster screaming.
- **Reuse existing assets:** Do not redesign Dan, the Lamplighter, or the chamber. Reuse existing rigs/systems.
- **Audio compliance:** Licensed Roblox audio only (Pro Sound Effects, APM, DistroKid) or self-recorded voices. Never use `9047014318` or `1837950656`. Keep current background music.
- **Mix discipline:** Sparse, readable audio beats overlapping noise. Every spoken line must have a matching subtitle.
- **Multiplayer sync:** Server-synchronized scene state; non-activating players watch without interrupting.
- **Performance & accessibility:** Target smooth frame times on mobile and GTX 1650. Honor `GuiService.ReducedMotionEnabled` (disable camera shake and FOV pulses; rely on lighting/audio cues).
- **Readability:** Dan/Lamplighter, the chair, and ritual cues must stay legible in the dark.

## 3. Existing Systems to Integrate

- Steel door (4x8 studs, maintenance room exit), ~9-stud passage into chamber facing Dan's chair.
- Dev shortcuts: "The chair: choose now": sets Night 6 active shift, grants ritual key, closes & locks the steel door, places activator ~5 studs in front facing it, and does not auto-start the scene. "Ending A (untie)" and "Ending B (sacrifice)" remain as fast debug shortcuts.
- Existing Dan rig states (slump, lift head, gaze, struggle, speak) and Lamplighter rig states (walk, crawl surfaces, leap, rear, hold lantern; ~10 studs, faceless).

## 4. Door Sequence (Default Picks Applied: 1A, 2A, 3A, 4A, 5A)

- **Approach:** Flickering cold light under gap, dust pulled toward seam, low hum + player breath.
- **~5 studs:** Door jolts twice with foot shadows; muffled steel impacts + "Save me!" (3x, desperate/muffled, then silence).
- **Hold E, "Use the ritual key" (1.5 s):** Key viewmodel animates in/turns, dust falls, FOV eases 70 -> 64, heavy clunk + voice once more right behind door.
- **Unlock:** Light under door cuts; 1.0 s dead silence.
- **t = 0 s:** Door drifts open ~10° into darkness; slow metal groan.
- **t = 0.8 s (Blast):** Door swings open; smoke/ash/embers rush toward face, torch dies, FOV 64 -> 82 (or <= 2.5° shake), push activator back 1 step, arm raises over eyes; howling wind + deep hit (no orchestra sting).
- **t = 0.8-3.0 s:** Wind/dust streaks pull past; shake decays (<= 0.6 s for peak hit), gentle sway.
- **t = 3.0-5.0 s:** Passage candles ignite sequentially toward chair; Dan sits head-down, still. Torch flickers back weakly; heavy footsteps + slow heartbeat on walk-in.

## 5. Ending A Beat Upgrades (No Cutscene Walk-Up: 4A)

- **Walk to chair & untie:** First-person movement (no cutscene); Dan's fingers twitch, head lifts slowly; rope creaks/drops per knot; eyes stay locked on player.
- **"Don't turn around":** Gaze shifts past shoulder; twin shadow cue on wall; free look reveals nothing; silence then single breath behind.
- **Transformation:** Spine/limb/neck distortion + dark creep + light bias; 3 spaced bone cracks (no sting).
- **Chase & Grab:** Quadruped pursuit + swinging lantern; proximity-scaled bob/breath; transition to third-person grab (neck/feet cues, one deep hit).
- **Forehead touch:** Freeze/desaturate cue, return to first-person, low-pass/underwater audio sink.
- **Waking & Ceiling:** Wrist tugs, 2 blinks, look-up to ceiling crawl + falling dust.
- **Drop & Face-off:** Hardest shake (<= 2.5°, decays <= 0.4-0.6 s), floor dust ring, candles blow flat; stops ~1 stud away, clicks + 3 sniffs.
- **Behind chair:** Finger/shadow cue; turn reveals empty space; breath shifts left ear -> right ear.
- **Seven candles & Soul transfer:** Sequential lighting + layered chant; palm on chest, FOV narrows, heart rate slows/skips.
- **Second face & End:** Brief 1 s flicker showing player's face on blank head; lantern dies, wrist drops, final breath, subtitle "Someone will find you here."

## 6. Camera, Shake & Audio Timing Rules

- **Shake budget:** Max 4 heavy events (door blast, grab, drop, soul transfer) up to 2.5°, decaying within 0.6 s; minor cues (knocks, transformation, rush) <= 0.8°. Zero shake/pulse under Reduced Motion.
- **Sync target:** Loud transient within <= 0.05 s of visual frame (favor slightly early over late).
- **Preload & playback:** Preload all Ending A assets before arming the scene; trigger impacts locally via animation events/client timeline (never rely on post-frame server remotes).
- **Dev tool, "Sound sync test":** 1 Hz white square + click on the exact same client frame to isolate PC/Studio vs. game latency.
- **Asset table:** Keep IDs 9114148088, 9116363194, 9116830849, 9116893799, 9120697823, 9114574104, 9125484526, 9125602736 as starting candidates; trim leading silence (> 0.05 s) before wiring.

## 7. Phased Build & Exit Criteria

Build and verify one stage at a time:

1. Sound sync test + preloader
2. Door + dev button
3. First-person walk/untie
4. Transformation/chase/grab
5. Chair/ceiling/drop
6. Ritual/second face/end
7. 2-player + mobile soak test

Done when: dev button spawns locked door & key opens it; blast flinches without losing orientation; screen capture shows <= 0.05 s sync; zero banned stingers/overlaps; clean replay reset; zero Output errors; synced for a second observer.
