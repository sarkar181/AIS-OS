---
type: design-doc
status: ready to record
created: 2026-12-03
---
# Night Shift - Scene 1 Voice Script (protagonist, + Scene 4 taxi driver)

Scene plan: [[projects/roblox/design-docs/Night Shift - Opening Cutscene Plan|Opening Cutscene Plan]]

## Voice profile
- Young adult man, 20-24. Natural, conversational.
- Medium pitch, slightly warm. Tired, with quiet frustration.
- Talking to himself, not to an audience. Not a narrator. Not dramatic.
- Real breath and sighs between lines.
- No effects, no reverb, no supernatural quality. The room does the rest.
- At the end, a small bit of hope comes back. Not excitement.

## Recording setup
- Quiet room, close mic, about 15-20 cm away. Phone voice memo is OK if the room is dead quiet.
- Talk at the volume you'd really use at 1 AM: half voice, nearly under your breath.
- Do 3 takes per line. Pick the least "acted" one.
- Export mono WAV or OGG, 44.1 kHz, trim the silence, normalise to about -3 dB peak.
- Each file is under 7 s. Roblox audio upload limits are fine.

## Lines (in scene order)

| # | Key in `IntroConfig.Dialogue` | File | Line | Direction |
|---|---|---|---|---|
| 1 | `Again` | `ns_s1_again.ogg` | "...Again?" | Shot B, another REJECTED row. Flat, half a laugh through the nose. Not angry. Just worn out. |
| 2 | `JustOne` | `ns_s1_justone.ogg` | "Come on. Just one." | Shot C, hand on the mouse. Quiet, almost a plea, under the breath. Small breath in before "Come on". |
| 3 | `Weeks` | `ns_s1_weeks.ogg` | "Three weeks of this." | Shot D, leaning back. Long exhale first (1-2 s), then the line, slow. Trails off on "this". |
| 4 | `Expired` | `ns_s1_expired.ogg` | "Expired. 'Course it is." | Shot G, search dead end. Dry, bitter, tiny huff before "'Course". Fast. |
| 5 | `Huh` | `ns_s1_huh.ogg` | "...Huh." | Shot G, the already-visited NIGHTWORK result. Curious, not scared. Pitch rises a little. Short. |
| 6 | `NoExperience` | `ns_s1_noexperience.ogg` | "No experience needed..." | Shot G push-in. Reading off the screen, slowly. Hope coming back. Small smile in the voice on "needed". |

## Scene 4: the taxi (added 2026-12-03)

### The driver (a second voice actor)
- Man, 50-60. Low, a little rough, unhurried. Local, been driving nights for years.
- Friendly small talk at first. After "Pinewood Mart" he gets careful: shorter, quieter, pauses before he answers.
- **Uneasy, not scared.** He's not warning about a monster. He just doesn't like that place and won't say why.
- No spooky delivery, no whisper, no reverb. If it sounds like a horror trailer, do it flatter.

| # | Key | File | Who | Line | Direction |
|---|---|---|---|---|---|
| 1 | `TaxiLongNight` | `ns_s4_longnight.ogg` | Driver | "Long night, huh? Not many people heading out this late." | Easy, chatty. Eyes on the road. |
| 2 | `TaxiNewJob` | `ns_s4_newjob.ogg` | Him | "Yeah. Starting a new job tonight." | A bit proud, tired. |
| 3 | `TaxiWhatWork` | `ns_s4_whatwork.ogg` | Driver | "Oh, yeah? What kind of work?" | Polite interest. |
| 4 | `TaxiGasStation` | `ns_s4_gasstation.ogg` | Him | "Night shift at a gas station. Somewhere along the highway." | Looking out the window. Casual. |
| 5 | `TaxiWhichOne` | `ns_s4_whichone.ogg` | Driver | "Which one?" | Still casual. |
| 6 | `TaxiPinewood` | `ns_s4_pinewood.ogg` | Him | "Pinewood Mart. Out on Route 9." | Plain. Doesn't notice anything. |
| 7 | `TaxiThatOne` | `ns_s4_thatone.ogg` | Driver | "...That gas station?" | Beat first (1 s). Quieter. Not a gasp. |
| 8 | `TaxiKnowIt` | `ns_s4_knowit.ogg` | Him | "Yeah. You know it?" | Light, curious. |
| 9 | `TaxiDrivenPast` | `ns_s4_drivenpast.ogg` | Driver | "I've driven past it a few times." | Careful. Picks his words. |
| 10 | `TaxiSomethingWrong` | `ns_s4_somethingwrong.ogg` | Him | "Is something wrong with it?" | Half joking, half not. |
| 11 | `TaxiProbablyNothing` | `ns_s4_probablynothing.ogg` | Driver | "Nah. Probably nothing. Just... an unusual place to work nights." | Brushes it off. Real pause on "Just...". |
| 12 | `TaxiJobsAJob` | `ns_s4_jobsajob.ogg` | Him | "Well, a job's a job. I can't really be picky right now." | Shrug in the voice. |
| 13 | `TaxiSuppose` | `ns_s4_suppose.ogg` | Driver | "Yeah... I suppose." | Not convinced. Trails off. |
| 14 | `TaxiGetHome` | `ns_s4_gethome.ogg` | Driver | "Just make sure you get home in the morning, kid." | After a long silence. Warm, quiet, sincere. The line players should remember. |

Hook-up is the same as Scene 1: paste each ID into `IntroConfig.Dialogue.<Key>.Voice`.

## Non-verbal sounds (record in the same session)

| File | What | Where it plays |
|---|---|---|
| `ns_s1_sigh_long.ogg` | Long tired sigh through the nose and mouth, 2-3 s | Shot D, with the chair creak |
| `ns_s1_breath_rub.ogg` | Slow exhale into the hands, muffled | Shot D, rubbing his face |
| `ns_s1_breath_small.ogg` | Short sharp breath in | Shot F, the phone buzzes |
| `ns_s1_scoff.ogg` | Quiet nose laugh | Spare, for any rejection beat |

## Avoid
- Shouting, swearing, crying. He is tired, not broken.
- Radio or "trailer" voice. If it sounds like a narrator, do it again quieter.
- Robotic text-to-speech. Windows voices fail this brief.
- AI voice clones of a real person. Only use a TTS service whose terms allow commercial use in games, and only with a stock voice.

## Hooking it up (after recording)
1. Upload each file: Creator Dashboard > Creations > Audio > Upload Asset (or Studio: View > Asset Manager > Bulk Import). **Uploading makes a permanent asset, so check the takes first.**
2. Copy each asset ID.
3. In Studio, open `ReplicatedStorage > Intro > IntroConfig`, find `Dialogue`, and paste the IDs into each line's `Voice = ""` as `"rbxassetid://123..."`.
4. The subtitles stay on. The voice plays flat (2D, centred), at the moment its subtitle appears. That suits a mumbled-to-himself line. It's a single change if you want it placed at his head later.
5. Press Play (set `PlayInStudio = true` first), listen, then set it back to `false`.
6. Sighs and breaths are wired the same way once you have the IDs. Send them to me and I'll add the sound cues.
