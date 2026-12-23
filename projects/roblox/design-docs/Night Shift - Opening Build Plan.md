---
type: design-doc
status: M1 built, tested and saved 2026-12-23 (v1064). M2 (bedroom) built and tested 2026-12-23, NOT saved in the place yet, needs yungpl4to's OK
created: 2026-12-23
place: v1064
---

# Night Shift - Opening Build Plan

Master prompt: [[Night Shift - Opening Master Prompt]]. Lines and answers: [[Night Shift - Opening Requirements Prompt]].
Storyboard: `projects/roblox/assets/opening/storyboard.jpg` (mood and framing only, never used as an asset).

**How we work:** one milestone, one backup, one test, one report, one OK. Nothing from the next milestone starts before that.

---

## 1. What I found

### Already there, and good enough to keep
| Prompt asks for | We have | What happens to it |
|---|---|---|
| Camera, subtitle, sound, skip and cleanup controllers | `Intro.IntroDirector` does all of it, for every scene | Kept. Splitting a working script into five new ones only adds risk |
| One settings file | `Intro.PrologueConfig` (lines, times, sounds) | Kept and extended |
| Character animation | `Intro.ActorPose` moves bodies by joint angles, nothing uploaded | Kept, new poses added |
| Rain | `WeatherClient`: drops, curtains, splashes, puddles, roofs, thunder | Kept. The opening gets to switch it on |
| Bedroom, computer pages, job listing, keys | `IntroSets.BedroomSet`, `BedroomMonitorBuilder` | Kept |
| Car | `TaxiSet` with your own car, wipers, headlights | Kept, new road around it |
| Dan | `Story.Dan` (body), `FriendPortrait` (drawn photo), `DanPortrait` (photo on the board) | Recoloured |
| The good ending's phone | `FinaleBedroom`, function `callScreen` | Moved to one shared script, used by both |
| Guard rails, power poles, puddles | `HighwaySystem`, puddles at the station | Copied to the drive road |
| Dev menu | Studio only, on the server and on the player's side | New buttons |

### Problems the plan has to solve
1. **The station is dry because the night has not started.** The storm follows the shift clock, and that starts after the opening. (I first told you the intro switches it off. That is only true for the bedroom and the car.)
2. **After the opening the rain starts again from zero** and needs about 45 seconds to build up. So it would rain, stop, and start again.
3. **The forest on the real map ends where the car starts.** Trees reach X -167. The car starts at -172 and the camera at -196. So the first outside shot looks at the edge of the forest.
4. **The road in the car scene is thin:** 54 trees on 360 studs, no rails, no poles, dry asphalt.
5. **The bedroom window is behind you** and looks at a neon street. The storyboard has a rainy forest next to the monitor.
6. **The MISSING poster has no picture.** Only text.
7. **The scenes load one at a time, behind black.** The wiper cuts need everything loaded before the drive starts.
8. **The scene script is one file of 1,018 lines.** I split it into one small script per scene, as each milestone reaches it.

### Where the prompt and the game disagree (my pick, tell me if you want the other)
| Topic | Prompt | Game now | My pick |
|---|---|---|---|
| SKIP | Goes to normal gameplay | Your decision from 22 Dec: SKIP skips one chapter (opening, manager, station tour) | **Keep yours.** Opening skipped: your two lines on black, then the manager. SKIP again and you are past him |
| "The player never wears orange" | Never | At the desk you see each player's own avatar. I can't control their clothes | **In the memories "you" is a fixed boy in a dark blue hoodie,** like in your storyboard. At the desk it stays their avatar |
| Phone buzzing | Shown at the start | The call is a year old, so it can't ring now | **The buzz is only heard on the black screen.** Then we see the old missed call |
| Bedroom lines | Not listed in the prompt | You chose them today | **Use the ones you chose** |
| Memory 1 look | Storyboard: golden and realistic. Third picture: bright and cartoon | | **The storyboard's light,** with the path, grass and flowers of the third picture |

---

## 2. M1: storm and environment (built 2026-12-23)

**Goal:** the road, the forest and the station look like panels 3 and 4 of your storyboard. No story changes yet, the old scene still plays on top.

| # | What | How | Where |
|---|---|---|---|
| 1 | **Backup** | Copies of every script and set I touch | `ServerStorage.Backup_OpeningM1_20261223` |
| 2 | **Rain at the station** | The opening tells the weather how hard to rain on your screen, then hands it back softly to the night | `WeatherClient`, `PrologueConfig` |
| 3 | **No dry gap after the opening** | Night 1 starts with the rain already falling | `WeatherConfig` |
| 4 | **New road** | Wet dark asphalt, double yellow line, guard rails, power poles, grass edge | `TaxiSet.Road` |
| 5 | **Deep forest** | Three layers: full trees at the road, cheap trees behind them, dark silhouettes in the fog. Three road pieces, each denser than the last. On the last one the branches meet over the road | `TaxiSet.Road` |
| 6 | **Cold light** | Deep blue, fog that hides the end of the road, headlights that light the rain, weak dashboard | `PrologueConfig` |
| 7 | **Wet ground** | Shine from the headlights on the road, long amber reflections under the station lamps, more puddles | Drive road and station |
| 8 | **Outside shot** | The high shot of the small car is filmed on the new forest road, then we cut to the station | `PrologueConfig`, prepared here, used in M6 |
| 9 | **Dev buttons** | "Rainy drive" and "Station in the storm" | Dev menu 0, STORY 1-3 |

**Limits, said up front**
- Roblox has no real mirror reflections. The shine is highlights plus soft light streaks on the ground. It reads as wet, it is not a mirror.
- No picture uploads needed. If I ever need one, I ask first.
- Station lamps are a mix of green-white and amber today, the storyboard is all amber. I leave them, and show you a picture of both so you can choose.

**What could break, and how I check it**
- `WeatherClient` runs all game long. So I also check the rain on a normal night: outside, under the roof, inside the shop.
- The denser forest costs frames. I measure the drive and the station before and after. Target: no more than 10% slower than today, and fewer trees on Low graphics and phones.

**M1 is done when**
- [x] It rains on the road, on the car and at the station, and never under the roof.
- [x] The rain does not stop between the opening and Night 1.
- [x] You can't see the end of the road or a gap in the forest from the drive or the outside shot.
- [x] The ground reads as wet in a screenshot.
- [x] SKIP during the drive and at the station puts light, fog and rain back.
- [x] Before and after pictures and frame rates are in the report.
- [x] No new errors in Output.

### M1 report
**Pictures:** `projects/roblox/assets/opening/m1/` (drive and road before and after, station, station with all-amber lamps, drive on Low graphics).

**Changed**
- **Drive:** five new road pieces (wet asphalt, double yellow line, rails, poles with wires). Each has more forest than the last, the last three go round. The car set moved 600 studs away, because the bedroom was standing on the end of the old road: that was the grey box in the distance.
- **Rain:** fine drops that shine in the headlights, warm shine on the road, a darker mirror.
- **Station:** the opening brings its own rain and hands it to the night over 12 seconds. The outside shot starts inside the forest now, so it is about 4 seconds shorter.
- **Wet ground:** ten lamps at the station mirror on the ground, for the whole night, not only in the opening. Five more puddles.
- **Low graphics and phones:** no furthest row of trees (877 parts down to 575), less rain, own blue fog.
- **Dev menu 0, STORY 1-3:** "Rainy drive" and "Station in the storm".
- **High camera point** for M6 is in `PrologueAnchors` (Prologue_Car_HighCam and _End). Not used yet.

**Scripts:** WeatherClient, WeatherConfig, IntroDirector, IntroConfig (one position), PrologueConfig, PrologueCutsceneController, DevTools, DevToolsClient. New: PrologueDrive (the drive), PrologueKit (shared helpers), PrologueStation (dev button).

**Frame rate** (this laptop, High graphics, in Studio)
| | Before | After |
|---|---|---|
| Drive | mostly 58 to 60 | mostly 55 to 60, dips to 49 |
| Outside shot | mostly 40 to 48 | 45 to 49 |

**Checked in Play:** the whole opening from desk to station, the manager scene, SKIP in the drive (all 22 changed values go back) and at the station, rain running out slowly after the opening, a normal night outside, under the roof and in the shop, Low graphics (simulated).

**Not checked:** a real phone, two players, sound by ear, a brand new save from the menu (I used the dev buttons with the night's storm switched off, so the save stays).

**Good to know**
- The manager scene has almost no rain in view: the car stands under the roof. That shot is M6.
- The high shot is only seen in the editor so far, not with rain.

---

## 2b. M2: the bedroom (built 2026-12-23, approved, saved v1077)

**Goal:** panel 1 of the storyboard. About 25 seconds, it became 27.

### M2 report
**Pictures:** `projects/roblox/assets/opening/m2/`

**What you see**
| Time | Shot | Line |
|---|---|---|
| 0:00 | Black. Rain on the window, a phone buzzes on wood and stops | A year ago, my best friend Dan went to work. / He never came home. |
| 0:04 | Over your shoulder: the MISSING post | They say he just left. |
| 0:08 | Same move, closer: his profile | He wouldn't do that. Not without telling me. |
| 0:13 | The phone: MISSED CALL, Dan, 11:42 PM, 1 year ago. The rain gets quieter | He called me that night. I told myself: one more game. |
| 0:17 | The map with the same minute, then the job. APPLY. A low hum | His last signal came from a gas station on Route 9. |
| 0:23 | Your hand takes the keys, then the photo of you two | (no words) |

**Changed**
- **Room:** a second window next to the monitor with a forest and rain. Framed photo on the desk. The kids' photo on the wall is gone (one photo is enough, the one on the desk stays). The desk lamp stays off, the monitor lights the room.
- **Pictures of Dan:** dark messy hair and rust orange hoodie at every age, you in dark blue. All drawn in the game, no uploads.
- **Phone:** one script (`PhoneCall`) draws the missed call and the call in the good ending. Same phone, same place on the desk, same buzz.
- **SKIP text:** your two exact lines.
- **Good ending:** the camera points at the phone's new place, and it is morning behind the new window too.
- **Dev menu 0, STORY 1-3:** "Bedroom".

**Scripts:** new `PrologueBedroom` (the scene, out of the big controller) and `PhoneCall`. Changed: PrologueCutsceneController, PrologueConfig, PrologueKit, IntroConfig (the buzz), FriendPortrait, FinaleBedroom, DevTools, DevToolsClient.

**Frame rate** (this laptop, in Studio): 60 in the desk, phone, monitor and keys shots, the slowest moments 54. Before: 55 to 61.

**Checked in Play:** the scene alone, the whole opening into the drive and to its end, SKIP at the keys (rain, call, keys and camera all go back) and at the desk, the text after a skip, the good ending from the start to the last picture, Low graphics (a quarter of the rain). No errors.

**Not checked:** a real phone, two players, sound by ear, a brand new save.

**Good to know**
- At the desk you see each player's own avatar, so not always a dark blue hoodie.
- His profile says "Last active: 11 months ago", but he vanished a year ago. Kept, because it was an approved text. Decide: mistake, or a creepy hint?

---

## 2c. M3: memory 1, the woods (built 2026-12-23, saved v1077, waiting for your OK)

**Goal:** panel 2 of the storyboard. About 3 seconds, it became 3.8 so Dan has time to vanish.

### M3 report
**Pictures:** `projects/roblox/assets/opening/m3/` (picture 2 was taken just before the flashlight beam got shorter)

**What you see**
| Time | Picture | Sound |
|---|---|---|
| 0:00 | Golden evening. Two boys run down a forest path towards the sun, the camera runs behind you | Birds, feet on dirt, no rain |
| 0:00.4 | Dan looks back over his shoulder, laughing | Dan: "Bet you can't find me!" |
| 0:02.3 | He leaves the path | |
| 0:03 | He is gone behind the big tree. You slow down | |

**Inspected:** Dan's model and how the chair scenes move it, the road trees and ferns, the director, the graphics settings, who else changes the light.

**Changed**
- **Woods:** new set `IntroSets.MemoryWoods`, 1,416 parts. 525 of them (far trees, half the grass, sun shafts, dust) are left out on phones and Low.
- **The boys:** Dan's own body at a child's size, bigger eyes, open laugh, flashlight. Dan in rust orange, you in dark blue.
- **The run:** made in code, no uploaded animation. Steps follow the ground speed, so the feet do not slide much.
- **Dev menu 0:** "Memory 1: the woods".

**Reused:** Dan's body and joints, the trees and ferns from the road, subtitles, SKIP, the birds from the good ending.

**Scripts:** new `PrologueMemory1` (the scene) and `MemoryBoy` (moves a boy; memories 2 and 3 can use it). Changed: PrologueConfig (all numbers are in `Prologue.Memory1`), DevTools, DevToolsClient, FriendPortrait (the wall photo's drawing code is out).

**Fixed while testing**
- Dan ran through the big tree. He goes round it now.
- The shift clock on the server kept turning the evening back to night. The scene holds its own time.
- On Low the sky was teal. The scene brings its own haze.

**Checked in Play:** the scene alone four times on High (60 frames per second, slowest frame 24 ms), Low graphics, SKIP in the middle (light, sky, camera and set all go back), the bedroom with one photo, the whole opening to its end (43 seconds, 60 frames per second). No errors.

**Not checked:** a real phone, two players, sound by ear.

**Good to know**
- It is not in the opening yet. The wiper cuts from the drive into the memories are M5. Until then: dev menu only.
- No song yet. You pick it in M5, and it plays warm and clear here.

---

## 3. The other milestones (short, each gets its own OK)

| | What | Reused | New | Biggest risk |
|---|---|---|---|---|
| **M2 Bedroom** | Missing post, Dan's profile, missed call, map, job, keys, photo. 25 seconds | Room, monitor pages, keys, drawn photo, call screen | Second window with rain and forest beside the monitor, framed photo on the desk, missed call page, one shared phone script | The good ending uses the same room and phone. I play it after the change |
| **M3 Memory 1** | Two boys, flashlights, golden light | Trees, ferns, Dan's body scaled down | Clearing in the woods, running animation, boy version of "you" | The run has to look alive. It is the hardest animation in the opening |
| **M4 Memories 2 and 3** | Teenagers gaming. "Wish me luck" | Bedroom, door, Dan | Second chair, warm light, Pinewood badge, his smile, orange hoodie | The hoodie also changes his tape, the chair and both endings. You get before and after pictures first |
| **M5 Drive** | Wiper cuts, side window, road sign, one lightning flash, song that breaks | M1 road, wipers, radio sound | All sets loaded up front, one song in four conditions, empty seat | A visible pop at a cut, mostly on phones |
| **M6 Manager** | High shot, station reveal, talk, poster, one flicker, keys | Manager, his animations, flicker, keys | Dan's face on the poster, camera timing | He was changed often. His Night 1 lines must stay as they are |
| **M7 System** | Skip at every point, loading, phone size, all dev buttons | Director, dev menu | 8 buttons from the prompt | Skipping in the middle of a wiper cut |
| **M8 Check** | Full run, skip tests, phone size, good ending phone, Output | | | Needs you: a real phone and your own eyes and ears |

**Order inside the game stays playable:** after every milestone the opening still runs from start to end, half old and half new.

## 4. Needed from you
- **M1:** look at the drive and the station, and pick the lamps: the mix of green-white and amber (now) or all amber.
- **M4:** yes or no on the hoodie, from pictures.
- **M5:** pick the song. I give you 3 licensed ones to listen to. I can't hear them, you can.
- **M8:** one run on your phone.

## 5. Report after each milestone
Inspected, changed, reused, scripts touched, tested, still open, what comes next.
