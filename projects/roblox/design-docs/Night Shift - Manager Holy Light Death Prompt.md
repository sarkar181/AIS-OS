# Night Shift - Manager Holy Light Death Prompt

> **Replaced 2026-12-23 (v1040):** he turns into bats instead. See decisions/log.md. Kept for reference.

Night 6, 3 AM: you shine the Holy Light on the manager, he dies, he drops the ritual key.
Related: [[Night Shift - Story Bible]], [[Night Shift - Six-Night Offering Plan]], [[Night Shift - Manager Welcome Prompt]].

Two prompts. **Prompt 1** makes the reference (a storyboard or a short video) in your image or video tool. **Prompt 2** builds it in the game. Do 1 first, change what you don't like, then paste the result together with 2.

## What the game does today
- He walks in from the lot and stops 7 studs in front of you.
- You hold the Holy Light, hold E for 0.6 s: "Shine the Holy Light".
- White flash, a thin light beam, he slowly turns black and fades out in about 7 seconds. He never moves. That is the placeholder.
- The key appears on the floor where he stood. Take it: "You have the ritual key".

## Prompt 1: the reference (storyboard or video)

Attach: a picture of the manager (`assets/manager/`) and the lamp (`assets/holy-light/holy-light.jpg`).

```text
Horror game scene, first person, 9 seconds, one continuous shot, no cuts. 1990s gas station shop at 3 AM, dark, cold blue-green light from the drink fridges, rain on the windows behind him.

I am holding a small old brass candle lamp in my right hand, low right in the frame. A middle-aged station manager (same face and clothes as the attached picture) stands two metres in front of me and looks at me, calm, with a small polite smile.

0-1 s: I raise the lamp to chest height. The small flame grows tall and turns white-gold. The light falls on his chest.
1-2 s: The light hits him like a push. His chest caves in, one foot slides back, both arms jerk up in front of his face, fingers spread, head turned away. The smile stays a moment too long.
2-4 s: Where the light touches him his shirt and skin turn to black, dry, cracked charcoal. The black spreads outward from the chest. Thin orange embers glow in the cracks. He does not scream. He takes one heavy step toward me against the light, one arm stretched out for the lamp, and his fingertips already crumble into ash.
4-5 s: On the wall behind him his shadow is wrong: far too tall, thin, with long fingers. It bends away from the light on its own.
5-6.5 s: His strength is gone. He drops to one knee, then both. His right hand goes into his trouser pocket and pulls out an old brass key. He holds it up and looks at it, then at me. The smile is gone. He looks tired, almost relieved.
6.5-8 s: Ash lifts off him from the outside in: fingers, arms, shoulders, face last. It floats up through the light beam. There is no body left, only a low pile of grey ash.
8-9 s: The key hangs in the air for a heartbeat, then falls. It hits the floor, bounces twice, spins and lies still in the ash, glinting in the lamp light. My flame shrinks back to normal. Silence.

Style: realistic, grounded, slow and heavy, film grain, deep shadows, the lamp is the only warm light. No blood, no gore, no wounds, no skeleton, no text, no crosses or religious signs, no explosion, no superhero light beam.
```

Want a storyboard instead of a video? Put this line on top:

```text
Draw this as a 9-panel storyboard, 3 by 3, one panel per beat, with the time written under each panel. Same man, same room, same camera height in every panel.
```

## Prompt 2: the build

```text
Build the manager's death in my Roblox game Night Shift (Night 6, 3 AM). Use Roblox Studio MCP. I attach my storyboard or video. Follow it beat by beat.

READ FIRST
- ServerScriptService.Story.ManagerNight6 (server: his walk in, the prompt, expose(), dropKey(), EXPOSE_ANIMATION) and StarterPlayerScripts.ManagerNight6Client (flash and beam).
- ServerStorage.ManagerModel: R15, 6 studs tall, joints are AnimationConstraints, no finger joints. Systems.Manager.ManagerBody plays his idle, walk and stare.
- Tell me your plan before you change anything. Back up every script into ServerStorage first.

WHAT I WANT: 9 seconds, all in first person, no cutscene camera, no black screen
1. 0.0-1.0  I hold E. The lamp comes up in my hand, the flame grows, warm light falls on his chest.
2. 1.0-2.0  The hit: chest back, one foot slides, both arms up in front of his face, head turned away.
3. 2.0-4.0  He burns to charcoal from the chest outward, embers in the cracks. One heavy step toward me, right arm reaching for the lamp.
4. 4.0-5.0  His shadow on the wall behind him is not his: tall, thin, long fingers.
5. 5.0-6.5  One knee, then both. His right hand goes to his pocket and holds up the key.
6. 6.5-8.0  Ash lifts off him from fingers to face and floats up through the light. A low pile of ash stays on the floor.
7. 8.0-9.0  The key hangs for a moment, falls, bounces twice, spins, lies still. Now the "Take" prompt shows.

THE ANIMATION
- One R15 animation for beats 2 to 5, made as keyframes on his own rig, priority Action4, not looped, last pose held.
- Weight first: hips and chest move before the arms, the head follows last. Ease in and out, no robotic straight lines. Both feet stay on the floor (no sliding) except the one step.
- Animation events, so effects sit on the right frame: Hit, Step, KneeOne, KneeTwo, KeyOut, Ash.
- Small shaking in the arms and head from 2.0 to 5.0. It gets weaker as he does.
- He faces the player who shines the light for the whole scene.

THE KEY
- One key model from pocket to floor: in his hand from KeyOut (welded to RightHand), then it drops from exactly that spot. No second key popping in.
- The fall is animated, not physics, so it always lands where I can reach it. The two bounces match two metal sounds.
- It never lands inside a shelf or a wall. If there is no free floor under his hand, move it toward me.

LIGHT AND EFFECTS
- The warm light comes from the lamp in my hand, soft cone, dust in it. Remove the thin solid beam and the full-screen white flash. ReduceFlashing on: no flicker at all.
- Charcoal spreads from the chest outward (not the whole body at once), embers pulse, then ash.
- Everything on the client except: who shone the light, when he is dead, and the key.

SOUND (licensed Roblox audio only, show me the list first)
- Low hum of the flame growing, a dry crackle while he burns, two knee thuds, ash hiss, the key: ring, ring, spin, stop.
- After the key stops: one second of nothing, then the room comes back.
- No screaming, no "ding ding" sting, no orchestra hit.

RULES
- The server checks everything it checks today: I hold the light, I am in range, once only. The ritual key still gives K_RitualKey and stops the clock.
- I can walk and look around the whole time. If I walk away or die, he still dies and the key still drops.
- The other players see the same scene from where they stand. Anyone can take the key, as today.
- If the animation fails to load, he still burns and the key still drops. Never a softlock.
- No blood, no gore. Phone: at most 60 ash particles at a time.
- Dev menu buttons "Manager now (with Holy Light)" and "(no Holy Light)" keep working. Add one: "Manager death: play again".

BUILD ONE STEP AT A TIME, TEST EACH, STOP FOR MY OK
A. The animation alone on him, with its events, no effects.
B. The key: hand, fall, bounces, prompt.
C. Charcoal, embers, ash, shadow.
D. Lamp light and sound.

DONE WHEN
Night 6 at 3 AM plays the full 9 seconds with no console errors, the key can always be picked up, and it still works with 2 players and with ReduceFlashing on.
```

## Decide before you send it
These are my ideas. Change or cut them in both prompts:

| Idea | Why | If you cut it |
|---|---|---|
| His shadow shows something tall and thin | The tree says the light "exposes" him. The shadow shows it without a word | Remove beat 4, he kneels one second earlier |
| He holds the key up himself | It reads as "he gives it to you", not as random loot | The key falls out of the ash instead |
| He never screams, he looks relieved | You said no screaming. It also makes him sadder and creepier | Tell me what he should do instead |
| He says nothing | A line here would need to fit the story | Write the line, I put it at 5.5 s |

## If you make the animation yourself
- Use a copy of `ServerStorage.ManagerModel`, R15, 9 seconds or less.
- Publish it from your own account, then send me the `rbxassetid://` number.
- It goes in `EXPOSE_ANIMATION` at the top of `Story.ManagerNight6`. It already plays from there today.
