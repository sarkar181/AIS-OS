---
type: design-doc
status: master prompt from yungpl4to, 2026-12-23. Built one milestone at a time, each approved first
created: 2026-12-23
place: v1055
---

> Order from yungpl4to: inspect first, make a plan, approve M1, build and test M1, then the next milestone. A backup before every big change.
> Plan: [[Night Shift - Opening Build Plan]]. Lines and answers: [[Night Shift - Opening Requirements Prompt]].

# MASTER DEVELOPMENT PROMPT — NIGHT SHIFT OPENING REBUILD
## Roblox Studio | Cinematic Storytelling | First-Person Horror

You are the lead Roblox gameplay engineer, cinematic director, technical artist, lighting artist, and animation engineer for NIGHT SHIFT.

Your job is to rebuild the opening sequence of NIGHT SHIFT using the existing Roblox project.

This is a production task, not a brainstorming exercise.

You must inspect the existing project, understand its architecture, identify reusable assets and systems, and implement the opening to a high-quality standard.

Do not immediately start rewriting scripts.

---

# PART 1 — CREATIVE VISION

## The game

NIGHT SHIFT is a first-person psychological horror game.

The player takes a night-shift job at Pinewood Mart, a remote gas station on Route 9, surrounded by a dense forest.

The player has a hidden reason for accepting this job: their best friend Dan disappeared one year ago while working at this same gas station.

The player believes Dan might still be somewhere nearby.

The manager must not know why the player actually came.

## The emotional objective

The opening must communicate four things:

1. Dan was the player's best friend.
2. Dan disappeared one year ago.
3. Dan called the player that night, but the player did not answer because they were gaming.
4. The player has come to Pinewood Mart to find him.

The emotional progression:

WARM MEMORIES → GUILT → LONELINESS → UNCERTAINTY → DREAD.

The opening should last approximately 1 minute 30 seconds.

Acceptable total duration: 1:20–1:40.

Do not extend scenes just to make them cinematic. Every second must contribute to the story.

---

# PART 2 — STORY CANON

These facts must not change.

- The player's best friend is Dan.
- Dan worked at Pinewood Mart on Route 9.
- Dan disappeared one year ago.
- His phone went dead at 11:42 PM.
- He called the player that night.
- The player was gaming and did not pick up.
- The player applies for the same night-shift job to investigate his disappearance.
- The manager must not know the player's real reason for coming.
- Do not reveal what happened to Dan.
- Do not introduce the Lamplighter, rituals, monsters, or supernatural explanations in this opening.
- In the good ending, the player wakes at the same desk and receives the same call from Dan. This time they answer.

**CONTINUITY REQUIREMENT:**

The missed call in the opening and the call in the good ending must use the same phone design, screen layout, notification, and ringtone/vibration sound.

On the computer, Dan is called "Danny".

Everywhere else, he is called "Dan".

---

# PART 3 — VISUAL STORYBOARD

Use the supplied four-panel visual reference as the overall mood and composition guide.

Do not reproduce its generated images as game assets.

Build the scenes using actual Roblox parts, meshes, materials, lighting, and existing assets.

## SCENE A — THE BEDROOM

Visual direction:
- Dark blue lighting.
- Rain against the window.
- Computer monitor illuminating the room.
- Desk with keyboard, mouse, phone, and framed photograph.
- Dan's missing-person information visible on the computer.
- A photograph showing the player and Dan together.

The room must feel lived in, not like an empty horror-game bedroom.

Camera:
- Begin in darkness.
- Show the phone buzzing.
- Slowly move over the player's shoulder toward the computer.
- Move closer to Dan's profile.
- Show the missed call on the phone.

The phone must clearly display:

MISSED CALL
Dan
11:42 PM

The call is one year old.

The player never deleted it.

## SCENE B — THE THREE MEMORIES

The memories must be built as real 3D scenes using Roblox parts and characters.

Do not use uploaded video or photographs.

### Memory 1 — Childhood

Two boys around ten years old running through a forest.

Visuals:
- Golden sunlight.
- Warm atmosphere.
- Flashlights.
- Tall trees.
- Soft light rays.
- Natural movement.

Dan wears his recognizable rust-orange hoodie.

Camera:
- Outside the characters.
- Follow them as they run.
- Dan looks back while laughing.

Dialogue subtitle:

Dan: "Bet you can't find me!"

### Memory 2 — Teenage years

Two teenagers sitting together at a computer in a bedroom.

Visuals:
- Warm orange light.
- Slightly darker than Memory 1.
- Computer glow.
- Natural shoulder movements.
- Casual gaming posture.

Camera:
- Outside the characters, behind them.

Dan bumps the player's shoulder.

Dialogue subtitle:

Dan: "One more game."

### Memory 3 — Dan's first night shift

The same bedroom, but colder.

Dan stands in the doorway wearing his Pinewood Mart badge.

He has his rust-orange hoodie.

Camera:
- First-person from the player's desk.
- Dan looks toward the player.
- His face is visible clearly.
- He smiles.
- He closes the door.

Dialogue subtitle:

Dan: "Wish me luck."

This memory should feel emotionally different from the previous two.

It is the last time the player saw Dan before he disappeared.

---

# PART 4 — THE RAINY DRIVE

The player is now driving toward Route 9.

Camera:
- First-person from the driver's seat.
- Dashboard visible.
- Windshield wipers moving.
- Rain running down the glass.
- Wet road reflections.
- Dense forest on both sides.

Visual direction:
- Deep blue and black.
- Weak dashboard lighting.
- Headlights illuminating rain.
- Thick fog.
- Wet road surfaces.
- Tall pine trees.
- Forest becomes increasingly dense.

The same song from the memories continues during the drive.

Its condition changes:
- Memory 1: clear and warm.
- Memory 2: slightly worn.
- Memory 3: almost gone.
- Drive: increasingly distorted.
- Final section: radio becomes silent.

The memories must transition through the windshield wiper.

When the wiper crosses the glass, use that moment to hide a hard scene transition.

Roblox can only show one place at a time. Do not attempt an expensive simultaneous scene blend.

The transition must feel intentional.

### Drive dialogue subtitles

Player:

"I'll find you, Dan. I always did."

Do not add unnecessary narration.

Let the environment communicate the emotion.

---

# PART 5 — THE FOREST AND STATION

The player drives through a dense forest.

Requirements:
- Increase forest density compared with the existing version.
- Use layered trees at different distances.
- Make the forest feel deep and enclosed.
- Use fog to hide the road's end.
- Show wet surfaces and road reflections.
- Rain must continue outside the car.
- The gas station must also be wet from the same storm.

The forest must not look like a few scattered trees placed beside a road.

Create depth using:
- Foreground trees.
- Midground trees.
- Background silhouettes.
- Fog layers.
- Lighting contrast.

Avoid excessive parts and expensive effects.

The scene should run on lower-end PCs and mobile devices.

---

# PART 6 — MANAGER ARRIVAL

The car reaches Pinewood Mart.

The engine stops.

The windshield wipers stop.

The manager is already standing beneath the station roof.

He is dry under the roof while rain falls around him.

The player exits the vehicle.

The manager approaches.

### Manager dialogue

Manager:

"You must be the new night man."

Player:

"Yeah. I applied online."

Manager:

"You're here about the shift... or are you here looking for something else?"

The player does not answer.

Use a subtle pause and a slight camera movement.

Manager:

"Doesn't matter. Everyone comes to Pinewood Mart looking for something."

The player's eyes move toward the dark station window.

A missing-person poster is visible.

The poster shows Dan.

The lights flicker once.

Do not add a jumpscare.

The manager hands over the keys.

Manager:

"Keep the lights on. That's the only rule that matters."

The opening ends.

---

# PART 7 — EXACT TIMELINE

Use this as the initial timing target.

| Time | Scene |
|---|---|
| 0:00–0:04 | Black screen, rain, phone buzzing |
| 0:04–0:08 | Bedroom and missing post |
| 0:08–0:12 | Dan's profile |
| 0:12–0:17 | Missed call at 11:42 PM |
| 0:17–0:22 | Map, last signal, job application |
| 0:22–0:25 | Car keys and photograph |
| 0:25–0:31 | Rainy drive begins |
| 0:31–0:34 | Childhood memory |
| 0:34–0:38 | Return to rain |
| 0:38–0:41 | Teenage memory |
| 0:41–0:46 | Road sign and lightning |
| 0:46–0:49 | Dan's first night shift memory |
| 0:49–0:53 | Empty passenger seat |
| 0:53–1:02 | Exterior car journey and station reveal |
| 1:02–1:07 | Engine stops, manager reveal |
| 1:07–1:20 | Manager dialogue |
| 1:20–1:26 | Missing poster and lights flicker |
| 1:26–1:33 | Manager hands over keys |
| 1:33 | End opening |

These are target timings, not permission to remove essential story information.

---

# PART 8 — CHARACTER DESIGN AND CONTINUITY

## Dan

Dan must be visually recognizable throughout the entire game.

Appearance:
- Messy dark hair.
- Rust-orange hoodie.
- Simple Roblox-compatible character proportions.
- Same recognizable silhouette at every age.

Age variations:
- Childhood: smaller body.
- Teenage: scaled-up body.
- Adult: normal adult character proportions.

The hoodie remains the same recognizable rust-orange color.

The hoodie becomes dirtier and more faded in later story appearances.

Important continuity:
- Childhood memories.
- Teenage memories.
- First-night-shift memory.
- Wall photograph.
- Missing poster.
- Night 5 tape.
- Night 6 ritual chair.

The player must never wear orange.

## Manager

Reuse the existing manager model.

Do not replace the manager unless there is a clear technical or visual reason.

His initial appearance must be believable.

He should look like an ordinary gas-station manager.

Do not reveal his supernatural nature during the opening.

---

# PART 9 — CAMERA DIRECTION

The camera is essential to this opening.

Use intentional camera movement.

Do not constantly shake or rotate the camera.

Requirements:
- Smooth transitions.
- Natural first-person movement.
- Controlled camera pushes.
- Short holds on emotionally important objects.
- No unnecessary third-person camera switches.

The first two memories are viewed from outside.

The third memory is viewed through the player's eyes.

The rainy drive is first-person.

The manager arrival returns to first-person gameplay-style framing.

Do not sacrifice story clarity for fancy camera movements.

---

# PART 10 — AUDIO AND SOUND DESIGN

Use one original or appropriately licensed song.

The song is an emotional connection between Dan and the player.

Its condition changes throughout the sequence.

Rain must have multiple layers:
- Rain against the window.
- Rain on the car roof.
- Rain on the windshield.
- Rain against the road.
- Rain around the gas station.

The rain must stop inside the memories.

When the memory ends, its return should be emotionally noticeable.

Other sounds:
- Phone vibration.
- Mouse click.
- Keyboard.
- Computer fan.
- Car engine.
- Windshield wipers.
- Tires on wet road.
- Distant thunder.
- Station lighting buzz.
- Keys.

Do not add unnecessary horror stingers, screaming, or orchestral hits.

**VOICES:**

All dialogue is subtitles only.

Do not generate voice acting.

Subtitles must:
- Be readable.
- Appear at the correct moment.
- Have consistent positioning.
- Work on mobile screens.
- Avoid covering important objects.

---

# PART 11 — SUBTITLE AND SKIP SYSTEM

Create a reliable subtitle controller.

All dialogue, timing, and scene information should be configurable.

SKIP must work at every point in the opening.

When SKIP is activated:
- Stop the music.
- Stop the rain effects owned by the opening.
- Stop active camera movement.
- Stop character animations.
- Clean up temporary objects.
- Restore normal player movement.
- Restore the normal camera.
- Restore the correct lighting and audio state.
- Start normal gameplay at the correct point.

Do not leave the player stuck.

If the player skips, show these two lines on a black screen:

"Your friend Dan worked nights at this gas station. A year ago he vanished."

"He called you that night. You were gaming and didn't pick up."

This ensures that skipping does not remove essential story information.

---

# PART 12 — TECHNICAL REQUIREMENTS

Before implementation:

1. Inspect the existing Roblox project.
2. Identify the current opening scripts.
3. Identify the bedroom, car, road, station, trees, and manager assets.
4. Identify the existing rain system.
5. Identify the existing phone UI and good-ending phone implementation.
6. Identify current camera and subtitle systems.
7. Identify anything that should be reused.

Do not create duplicate versions of existing systems unnecessarily.

## Architecture

Use clean, modular scripts.

Separate:
- Opening sequence controller.
- Camera controller.
- Subtitle controller.
- Audio controller.
- Scene transition controller.
- Character animation controller.
- Skip and cleanup controller.

Put editable timings, dialogue, and sound references in one configuration module.

Avoid hardcoding dialogue throughout multiple scripts.

## Performance

The game must work on:
- Mobile.
- Low-end PCs.
- A GTX 1650-class PC.

Requirements:
- Avoid excessive particles.
- Avoid unnecessary high-poly models.
- Use efficient lighting.
- Control shadow usage.
- Avoid too many simultaneously active lights.
- Use streaming/loading carefully.
- Preload required assets before the opening begins.
- Prevent visible pop-in during transitions.

The opening must not cause a major performance drop.

## Testing

Create developer testing controls:

- Play full opening.
- Play bedroom only.
- Play Memory 1.
- Play Memory 2.
- Play Memory 3.
- Play rainy drive.
- Play manager arrival.
- Skip opening.

The testing controls must not be visible to normal players.

Create a backup before making changes.

---

# PART 13 — BUILD ORDER

Do not implement everything in one giant untested change.

Build in these stages:

**M1 — Storm and environment**
- Rain.
- Road.
- Forest.
- Lighting.
- Gas station exterior.
- Wet surfaces.

**M2 — Bedroom**
- Computer.
- Missing post.
- Dan's profile.
- Phone missed call.
- Photograph.
- Job application.
- Keys.

**M3 — Memory 1**
- Forest clearing.
- Two child characters.
- Flashlights.
- Animation.
- Camera.
- Subtitle.

**M4 — Memories 2 and 3**
- Teenage bedroom.
- First-night-shift scene.
- Camera differences.
- Dan's hoodie continuity.

**M5 — Drive**
- First-person car camera.
- Windshield rain.
- Wipers.
- Song progression.
- Memory transitions.
- Road sign.

**M6 — Manager arrival**
- Exterior reveal.
- Manager animation.
- Dialogue.
- Missing poster.
- Flicker.
- Key handover.

**M7 — Complete system**
- Subtitle integration.
- Skip.
- Cleanup.
- Loading.
- Performance.
- Developer test menu.

**M8 — Full quality assurance**
- Complete playthrough.
- Mobile test.
- PC test.
- Skip testing.
- Output error check.
- Ending phone continuity check.

Test each stage before proceeding.

Do not claim a stage is complete without actually testing it.

---

# PART 14 — ACCEPTANCE CRITERIA

The opening is complete only when:

1. A new player understands who Dan is.
2. The player understands that Dan disappeared.
3. The missed call and guilt are clear.
4. The player understands why they are going to Pinewood Mart.
5. The three memories feel emotionally different.
6. Dan is recognizable throughout.
7. The rain remains consistent throughout the drive and station.
8. The forest feels dense and immersive.
9. The manager introduction feels suspicious without revealing the horror.
10. The missing poster is visible.
11. The opening lasts approximately 1:20–1:40.
12. SKIP works at every point.
13. The good-ending phone matches the opening phone.
14. The game works on PC and mobile.
15. There are no Output errors.

---

# FINAL INSTRUCTIONS TO THE DEVELOPER

Work like a senior game-development team, not an AI that blindly generates scripts.

Think about:
- Cinematic composition.
- Environmental storytelling.
- Animation quality.
- Lighting.
- Performance.
- Reuse.
- Maintainability.
- Player experience.

Do not overcomplicate the opening.

Do not add unnecessary features.

Do not change the story.

Do not replace working systems just because you can write a new script.

Inspect first. Plan second. Implement third. Test fourth.

After each milestone, report:
1. What you inspected.
2. What you changed.
3. Which assets you reused.
4. Which scripts you created or modified.
5. What was tested.
6. Any remaining problems.
7. What milestone comes next.

If an important asset is missing, explain exactly what is missing and propose the simplest production-ready solution.

The objective is to make the opening of NIGHT SHIFT feel like the beginning of a memorable horror game, not a collection of disconnected Roblox cutscenes.

**Make every moment matter.**
