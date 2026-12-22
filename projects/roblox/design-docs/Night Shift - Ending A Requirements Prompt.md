---
type: design-doc
status: requirements, waiting for yungpl4to's master prompt
created: 2026-12-22
place: v990
---

# Night Shift - Ending A Requirements Prompt

**How to use this**
1. Fill in **Part 1** (your answers) and do the 2-minute sound test in **Part 2**.
2. Copy everything from **"PROMPT STARTS HERE"** down, improve it, and send it back as the master prompt.
3. Anything you leave blank, I use the pick marked **(my pick)**.

Story: [[Night Shift - Story Bible]]. Plan: [[Night Shift - Six-Night Offering Plan]].

---

## Part 1: What I need from you

| # | Question | Options | Your answer |
|---|---|---|---|
| 1 | Who shouts "Save me"? | Decided 2026-12-22 | **Subtitle only.** No voice file. |
| 2 | How is the shout felt without a voice? | **A (my pick):** two bangs on the steel for every "Save me!", like the two words, 3 times, each harder. The text shakes with the bangs. **B:** text only, no shaking. | |
| 3 | What is Dan doing when the door opens? | **A (my pick):** head down, dead still, mouth shut. So who was shouting? **B:** he looks up and begs you. | |
| 4 | Going to the chair is a cutscene today (the camera cuts away from you). | **A (my pick):** stay in your own eyes and walk up to him. **B:** keep the cutscene. | |
| 5 | How strong is the dark energy at the door? | **A (my pick):** it hits your face and pushes you back a step. **B:** it knocks you to the floor for 2 seconds. | |
| 6 | Reference for the door moment | 1 to 3 pictures or a video link | |
| 7 | Anything in the ending you hate or love | Name the moment, e.g. "the sniffing", "the drop" | |

**Why pick 3A works for the story:** Dan's cassette on Night 5 already says "come and save me", and it is a lie. The words behind the door are the same trick. Later he says "You thought you were saving me." The player understands then.

## Part 2: The late sound, what I need to find it

Inside the game every hit now measures on time, and you still hear it late. So I need to see what your PC does.

**Test 1, turn off Windows sound effects (30 seconds)**
1. Windows key, type `Sound settings`, press Enter.
2. Under **Output**, click **Speakers (Realtek(R) Audio)**.
3. Set **Audio enhancements** to **Off**.
4. Play the ending again. Better, same, or worse?

**Test 2, record it (this one matters most)**
1. Click the Studio window and start Play.
2. Press **Win + Alt + R**. Recording starts.
3. Press **0**, click **Ending A (untie)**, let it run to the end card.
4. Press **Win + Alt + R** again. The video is in `Videos > Captures`.
5. Give me the file path.

Then watch the video yourself:
- **Sound late in the video too:** the game is wrong. I go through it frame by frame and fix it.
- **Video fine, but late while playing:** it is most likely your PC or Studio, not the game. Then we check it in the real Roblox player.

**Also tell me:** the exact moment it is late ("the drop", "his hands", "the grab"), and whether you wear headphones or use the laptop speakers.

---

# PROMPT STARTS HERE

## 1. Goal
Rebuild how the final scene of **Night Shift** (first-person horror, Roblox) feels, from the steel door to the end card. It should feel like the reward for six nights: claustrophobic, physical, uncanny. Fix every late sound. Add the missing door opening. Better animation, light, camera and shake, without clutter.

## 2. Fixed rules (do not change)
- First person. No camera cuts and no black screens. The one exception is the grab, which is in third person.
- No blood, no gore, no monster screaming.
- Do not redesign Dan, the Lamplighter or the chamber. Reuse the systems that exist.
- Licensed Roblox audio only (Pro Sound Effects, APM, DistroKid), or voices we record ourselves.
- Never use sound 9047014318 ("ding ding") or 1837950656 (the orchestra jump scare hit).
- Keep the current background music.
- Few sounds with gaps between them. One clear sound beats five at once.
- Every word is a subtitle. "Save me!" has no voice, only the fists on the door.
- Everyone on the server sees it together. Others can watch but not interrupt.
- Works on phones and on a GTX 1650. Respects Reduced Motion (no shake).
- He, the chair and the ritual must stay readable in the dark.

## 3. What the game has today
- **Steel door:** 4 x 8 studs, at the end of the maintenance room. Press "Open": the text "The ritual key turns" shows, 1.2 s wait, the door swings 90 degrees in 3 s. No key in your hand, no wind, no shake, no voice.
- **Behind it:** a short passage of about 9 studs, then the chamber. The chair faces the door, so Dan is the first thing you see.
- **Dev button "The chair: choose now":** drops you in front of the chair and starts the scene at once. You never see the door.
- **Ending A:** about 2 minutes. Untie, trap, transformation, chase, grab, forehead touch, asleep, wake in the chair, ceiling, drop, sniffing, ritual, kill, end card.
- **Dan can:** slump, raise his head, look at you, struggle, talk.
- **The Lamplighter can:** walk, crawl on floor, wall and ceiling, leap, rear up, hold out his lantern. About 10 studs tall, no face.
- **Camera:** field of view stays at 70. Shake only on the grab, the drop and the rush.

## 4. NEW: the door

### Dev button
"The chair: choose now" must:
1. Set Night 6, shift running, and give the ritual key.
2. Shut and lock the steel door.
3. Stand you about 5 studs in front of it, facing it.
4. Start nothing. You use the key and open it yourself.

"Ending A (untie)" and "Ending B (sacrifice)" stay as quick shortcuts.

### The scene, beat by beat

| Time | You see | Camera | You hear |
|---|---|---|---|
| Walking up | Cold light flickering in the gap under the door. Dust sucked towards it. | Normal | Low hum through the steel. Your own breath. |
| 5 studs away | The door jumps in its frame, twice. A shadow of feet in the gap. | Tiny jolt per hit | Two fist hits per line, in time with the subtitle: **"Save me!"** No voice. |
| Hold E, "Use the ritual key" (1.5 s) | Your hand comes up with the key, goes in, turns. Dust falls from the frame. | Leans in slightly, view 70 to 64 | Key in, one heavy clunk. Subtitle again, **"Save me!"**, with the two hardest hits yet, right where your hand is. |
| Lock opens | Everything stops. The light under the door goes out. | Dead still | **Total silence for 1 second** |
| 0 s | The door opens 10 degrees by itself. Black inside. | Holds its breath | One slow metal groan |
| 0.8 s | It is thrown open. Black smoke, ash and candle embers fly **into your face**. Your torch dies. | View 64 to 82, strong shake, pushed back one step, arm up over your eyes | **The howl:** a wall of wind with a voice inside it, plus one deep hit |
| 0.8 to 3 s | The wind pulls past you. Dust streaks, edges of the view go dark. | Shake fades out, slow sway | The howl passes behind you and dies in the basement |
| 3 to 5 s | The candles at the end of the passage light one by one, towards the chair. Dan is in it, head down, not moving. | Settles, view back to 70 | One small flame sound per candle. Then only the hum. |
| Walking in | Your torch flickers back, weak. | Slow, heavy steps | Your steps, your heartbeat, very slow |

## 5. The rest of the ending: what gets better

| Moment | Animation | Visuals | Camera | Sound |
|---|---|---|---|---|
| **Go to him** | Dan's fingers twitch. His head comes up too slowly. | Candles lean towards him | Your own eyes, no cutscene | Rope creak, his dry breath |
| **Untying** | Your hands on the knots. The rope drops and swings. His eyes never leave you. | Rope marks on his sleeves | Leans down to each knot | Rope slide and drop, one per knot |
| **"Don't turn around"** | He looks past you, over your shoulder | Your shadow on the wall has a second one beside it | Lets you turn. Nothing there. | Total silence, then one breath behind you |
| **Transformation** | Dan's back arches, arms get longer, head tilts past what a neck can do | Black creeps up his skin. The light leans away from him. | Slow push in, small shake that grows | Three bone cracks with gaps. No sting. |
| **The chase** | He slams onto all fours, hands on the walls | Lantern light swinging behind you | Bob and breath, stronger the closer he is. No forced look back. | His hands behind you, your breath |
| **The grab** | Fingers close one by one round your neck. Your feet kick. | Lantern light from below | One hard jolt, then third person, slow closing in | One deep hit, breath cut off |
| **Forehead touch** | One finger straightens. Everything else freezes. | A cold spark, colours drain | Goes back into your eyes at the touch | Every sound sinks as if under water |
| **Waking** | Your wrists pull at the ropes | Blurry, then sharp. Two blinks. | You can look around, heavy head | Heartbeat and breath first, then the room |
| **"I'm up here"** | Only his hands reach into the lantern light, then his head turns over | Dust falls where he crawls | You have to look up | His hands on the ceiling, moving over you |
| **The drop** | Lands on hands first, back sinks, head comes up last | Dust ring on the floor, candles blow flat | Hardest shake of the scene, 0.4 s | Thud and low boom at the exact frame |
| **Face to face** | He stops 1 stud from you. Head tilts in small, wrong steps. | The lantern lights one side of him | Completely still. No shake. | Silence, clicks, three sniffs |
| **Behind the chair** | One long finger comes over your shoulder | His shadow on the floor in front of you | You turn, he is already gone | Breath in the left ear, then the right |
| **Seven candles** | He lights them with a touch, one per soul | Red light grows, symbols glow | Slowly pulled towards his face | One voice joins the chant per candle |
| **Soul transfer** | He puts his palm on your chest. Your body goes stiff. | A thin cold light leaves you and goes into the lantern | View narrows, the sound of your heart gets slower | Chant at its peak, then your heart misses a beat |
| **Second face** | For one second his blank head has **your** face | Seen only in the lantern flicker | Still | Your own breath, coming from him |
| **The end** | The lantern goes out. One wrist drops in the ropes. | Black room, one ember | Eyes close | One last breath. Nothing. "Someone will find you here." |

## 6. Camera and shake limits
- **Big shake, only 4 times:** door blast, grab, drop, soul transfer. Up to 2.5 degrees, gone within 0.6 s.
- **Small shake:** fists on the door, transformation, the rush. Up to 0.8 degrees.
- **Everything else is still.** Stillness makes the shakes work.
- View range 58 to 82. Every change is eased, never snapped, except the door blast.
- Reduced Motion on: no shake and no view pulse. The light and sound do the work.

## 7. Sounds I need
Fill in the ID column. Listen on the link first. I picked these by name and description, and I can't hear them.

| # | Sound | What it should be | Length | Options | Your ID |
|---|---|---|---|---|---|
| 1 | **"Save me!"** | Subtitle only (decided). The fists in row 2 carry it. | none | No file | none |
| 2 | **Fists on steel** | Flat palms on a heavy door, two hits: "SAVE ME". Three pairs, each harder. This sound replaces the voice, so it matters most. | 1 s per pair | Have one: [Door Pound 2](https://create.roblox.com/store/asset/9114148088). A deeper steel one would be better. | |
| 3 | **Key and lock** | Key in, turn, one heavy clunk | 1 to 2 s | Have a small click. Try [Mack Truck unlatch](https://create.roblox.com/store/asset/9116363194) | |
| 4 | **Steel door groan** | Slow, deep, long | 3 to 6 s | [Metal Screech 7](https://create.roblox.com/store/asset/9116830849), [Metal Tank Scrape 3](https://create.roblox.com/store/asset/9116893799) | |
| 5 | **The howl** | Wind with something alive in it. Hits at once, then passes behind you. | 3 to 5 s | [Whoosh By Howling Wind](https://create.roblox.com/store/asset/9120697823), [Ghost Wind](https://create.roblox.com/store/asset/9114574104) | |
| 6 | **Dark energy hit** | One deep hit under the howl. Not an orchestra. | 1 to 2 s | Have one: [Deep Hits](https://create.roblox.com/store/asset/9125484526) | |
| 7 | **Hum behind the door** | Low, dirty, loops | 10 s or more | [Heavenly Presence, dark choral](https://create.roblox.com/store/asset/9125602736) | |
| 8 | **Candle lighting** | Tiny flame catching | under 1 s | You pick | |
| 9 | **Rope slide and drop** | Dry, heavy rope | 1 s | You pick | |
| 10 | **Your breathing** | Slow and scared, then panicked, then choked. One person. | 3 to 6 s each | Record it, or you pick | |
| 11 | **Under water** | Everything sinks at the touch | 2 s | No file. I do it with a filter. | none |
| 12 | **Voices for the candles** | One voice each, low, wordless | 5 to 10 s | Have a monk chant. I can layer it. | |

**Every file must:**
- Be free to use in Roblox games.
- Hit within 0.05 s of the start of the file. If it opens with silence, tell me and I skip it.
- Be one sound, with no music under it.

**If you record your breathing (row 10):** quiet room, phone about 20 cm away, no music, 3 takes each. The [[Night Shift - Scene 1 Voice Script]] has the setup and where the IDs go.

## 8. Sound timing rules
- The loud part of a sound lands within **0.05 s** of what you see. Early is better than late.
- Every sound is loaded before the scene starts.
- Hits play on the player's own screen, from the same frame as the animation. The server never sends them afterwards.
- Add a dev button **"Sound sync test"**: a white square and a click on the same frame, once a second. If the click is late there, the delay is the PC or Studio and not the scene.
- Test in the real Roblox player too, not only in Studio.

## 9. How to build it (one part at a time, I test each)
1. **Sound sync:** the test button, my recording, fix what is late.
2. **The door:** dev button, key, fists and subtitle, silence, blast, candles.
3. **Go to him and untying:** first person, no cutscene.
4. **Transformation, chase and grab.**
5. **Chair scene:** waking, ceiling, drop, face, behind.
6. **Ritual:** seven candles, soul transfer, second face, the end.
7. **Phone, two players, and a full run from the door to the end card.**

## 10. It is done when
- The dev button puts me at the shut door and I open it with the key.
- The blast makes me flinch, and I can still see where I am.
- No sound is late in a screen recording.
- No old stinger, no screaming, no two loud sounds on top of each other.
- The new run starts with the door shut and locked again.
- No errors in Output. The frame rate in the door blast and the ritual stays close to the rest of the basement.
- It works on a phone, and a second player sees the same thing at the same time.

# PROMPT ENDS HERE
