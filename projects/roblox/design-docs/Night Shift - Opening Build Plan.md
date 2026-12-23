---
type: design-doc
status: plan, waiting for yungpl4to's OK on M1. Nothing built yet
created: 2026-12-23
place: v1055
---

# Night Shift - Opening Build Plan

Master prompt: [[Night Shift - Opening Master Prompt]]. Lines and answers: [[Night Shift - Opening Requirements Prompt]].
Storyboard: `projects/roblox/assets/opening/storyboard.png` (mood and framing only, never used as an asset).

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

## 2. M1: storm and environment (needs your OK)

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
- [ ] It rains on the road, on the car and at the station, and never under the roof.
- [ ] The rain does not stop between the opening and Night 1.
- [ ] You can't see the end of the road or a gap in the forest from any opening camera.
- [ ] The ground reads as wet in a screenshot.
- [ ] SKIP during the drive and at the station puts light, fog and rain back.
- [ ] Before and after pictures and frame rates are in the report.
- [ ] No new errors in Output.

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
- **M1:** your OK, and the playtest that is running in Studio has to stop.
- **M4:** yes or no on the hoodie, from pictures.
- **M5:** pick the song. I give you 3 licensed ones to listen to. I can't hear them, you can.
- **M8:** one run on your phone.

## 5. Report after each milestone
Inspected, changed, reused, scripts touched, tested, still open, what comes next.
