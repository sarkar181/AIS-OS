---
type: design-doc
status: ready to use
created: 2026-12-03
---
# Night Shift - Bedroom Sound Prompts (Scenes 1-3)

Plan: [[projects/roblox/design-docs/Night Shift - Opening Cutscene Plan|Opening Cutscene Plan]]

## The vibe in one line
3 AM in a small, cheap apartment bedroom. Quiet, close, a bit lonely. The old PC is the loudest thing in the room. The outside world is far away and muffled behind a closed window. No music. Nothing scary yet, just tired and real.

## Use this as the master prompt
Paste this first in any AI sound generator (or give it to a sound designer), then add one of the prompts below.

> Realistic, close-miked foley for a quiet bedroom at 3 AM. Small room, carpet, soft furnishings, almost no reverb. Natural and understated, nothing cinematic or exaggerated. No music, no risers, no whooshes, no horror stingers. Mono, 44.1 kHz, clean start and end, no background hiss baked in unless asked.

## The sounds

| # | Name in IntroConfig | What it is | Prompt | Length / loop |
|---|---|---|---|---|
| 1 | `RoomTone` | Old PC humming | "Old beige desktop PC tower running at night: low steady fan hum, faint hard drive spin, slight electrical whine. Heard from 1 metre away in a small quiet bedroom. Seamless loop, no clicks." | 20-30 s, **seamless loop** |
| 2 | (new) `CRTWhine` | Old monitor hum | "High-pitched faint whine of an old CRT computer monitor, very quiet, steady, with a soft low electrical buzz under it. Seamless loop." | 10-20 s, loop, keep very quiet |
| 3 | `Keys` | Typing | "Single bursts of typing on an old mechanical-ish office keyboard, tired slow rhythm, 3-6 key presses per burst, soft not clacky. Separate takes." | 4-6 one-shots, 0.5-1.5 s each |
| 4 | `Click` | Mouse click | "Single click of an old cheap computer mouse, left button, close up. Plastic, dry." | 3 takes, under 0.3 s |
| 5 | `ChairCreak` | Office chair | "Cheap worn office chair creaks as a tired person leans back slowly: plastic and metal spring creak, one long creak." | 2-3 takes, 1-2 s |
| 6 | `ClockTick` | Alarm clock | "Quiet tick of a small cheap digital-style alarm clock with a mechanical ticking movement, single tick, heard from 1.5 metres in a silent room." | single tick, 0.2 s (the game repeats it) |
| 7 | `PhoneBuzz` | Phone on desk | "Smartphone vibrating face-down on a wooden desk: two short buzzes, slight rattle against the wood. Close and realistic." | 1-1.5 s, **currently a stand-in, top priority** |
| 8 | `MailDing` | New email | "Soft, slightly dated computer email notification chime, two gentle notes, quiet, from small desktop speakers in a dark room. Not a phone sound, not cheerful." | under 1 s |
| 9 | (new) `FanSpinDown` | The freeze | "Old desktop PC fan and hard drive slowly winding down and stalling for a moment, then spinning back up. Subtle, like the computer froze." | 3-4 s |
| 10 | `Neighborhood` | Outside | "Night ambience heard through a closed apartment window: distant crickets, one far-away dog bark, a car passing far away. Muffled, low, calm. Seamless loop." | 60 s+, loop |
| 11 | `Traffic` | Distant road | "Very distant highway wash at night, heard through a closed window, faint and steady. Seamless loop." | 60 s+, loop |
| 12 | `Wind` | Draught at the blinds | "Light night wind against a window, with a very faint rattle of cheap plastic window blinds now and then. Seamless loop, quiet." | 30-60 s, loop |
| 13 | (voice) Sighs and breaths | Him | "Tired young man, early 20s, long exhale through the nose, alone at night, not dramatic. Separate takes: long sigh, short breath in, slow exhale into his hands." | 4 takes, 1-3 s. Best recorded with the voice, see [[projects/roblox/design-docs/Night Shift - Scene 1 Voice Script|Voice Script]] |

## Mix notes (how they should sit together)
- Loudest: PC hum, typing, clicks, the chair. Everything close.
- Middle: clock tick, phone buzz, the mail chime.
- Quietest: outside (neighbourhood, traffic, wind). Always muffled, like through glass.
- In the freeze (Scene 2) almost everything drops out: only the clock and a faint outside. Silence sells it.

## Before uploading
- **AI generated sounds:** use a tool whose terms give you commercial rights (for example a paid ElevenLabs Sound Effects plan). Free tiers often don't.
- **Roblox:** every upload is checked by audio moderation and becomes a permanent asset. Send me the files first and I'll check names, length and loudness, then confirm with you before uploading.
- Export: mono, 44.1 kHz, OGG or MP3, trimmed, peaks around -3 dB.
- Naming: `ns_bedroom_<name>.ogg`, for example `ns_bedroom_roomtone.ogg`.
- After upload, the IDs go into `IntroConfig.Sounds` (same names as the table). Loops need `Looped = true`.
