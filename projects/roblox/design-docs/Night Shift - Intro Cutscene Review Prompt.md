# Night Shift - Intro Cutscene Review Prompt

Copy the block below into any AI (Claude, ChatGPT, etc). It explains the intro exactly as it is now (2026-12-20, after the trim) and asks how to make it better. Bring the answer back and we turn it into build steps.
Related: [[Night Shift - Opening Cutscene Plan]], [[Night Shift - Scene 1 Voice Script]], [[Night Shift - Bedroom Sound Prompts]], [[Night Shift - Manager Welcome Prompt]].

```text
You are a horror game cinematic director and a Roblox game designer. Review the opening cutscene of my Roblox game and tell me how to make it better. Be honest and specific. Don't flatter it.

THE GAME
- "Night Shift": first-person horror. You work the 11 PM - 5 AM shift alone at Pinewood Mart, a gas station on a remote highway (Route 9) by a forest.
- Players: kids to adults on Roblox. Mostly PC, some phone. Many players leave in the first 60 seconds if nothing grabs them.
- The monster is the Lamplighter: a tall thin figure with a lantern who lives in the trees. He is NOT in the intro.
- The intro plays once, after the main menu (NEW GAME). Players can hold SPACE to skip, and can speed it up to 1.5x / 2x with TAB. CONTINUE skips straight to the drop-off.

HOW IT IS BUILT (limits you must respect)
- Built in Roblox Studio with scripted cameras, posed R15 characters (no mocap, poses blend between set angles), subtitles, and Roblox-licensed sound effects.
- No recorded voice yet: subtitles only. Text-to-speech was tried and sounded robotic, so it's off.
- Faces: only the taxi driver has a few facial expressions. The main character's face barely moves.
- The computer screen is a real in-world screen I can put any page on (websites, mail, a form).
- Cheap to change: timings, lines, shots, sounds, screen pages, cutting beats.
- Expensive to change: new sets, new character animation, new models.

THE STORY IT TELLS
A broke young guy, desperate for work, finds a creepy job listing at 3 AM, applies, gets hired with no interview, and takes a taxi to the gas station. The tone is quiet and realistic. The wrongness is small details, not monsters.

THE CUTSCENE NOW (about 2:35 plus the time the player spends on the form)

Before it starts: about 6 s of black while the bedroom lighting loads.

Scene 1 - Bedroom, 3 AM (about 42 s)
- Background sound: PC fan, crickets, distant road, wind at the window, a ticking clock, and soft sad lo-fi music playing quietly from his PC speakers.
- Wide shot: dark room, the monitor is the only light. He's typing.
- Over the shoulder: a job portal, a column of REJECTED applications. He clicks the last one still "Under review"... it flips to REJECTED. Line: "...Again?"
- Push in on his face: he leans back, the chair creaks, rubs his face. "Three weeks of this."
- His phone buzzes on the desk: a text from Mom: "You still up? Don't stay up too late. Call me tomorrow, ok? x". He picks it up, reads it, doesn't answer, puts it down.
- He types a new search: "night shift jobs no experience start immediately". Three dead-end results. "Expired. 'Course it is."
- The fourth result is wrong: its link is already purple ("visited") though he's never been there, it's in an old serif font, and for one frame its text reads "We've been expecting you." "...Huh."
- He clicks it: NIGHTWORK, a black and blood-red 2003-style site. Night Shift Attendant, Pinewood Mart, 11 PM - 5 AM. Visitor counter: 0000007. "Posted: Friday, October 13". "No experience needed..." Fade out.

Scene 2 - The application (about 11 s plus the form)
- He reads the hours: "Eleven to five... out in the middle of nowhere." Hovers APPLY NOW, pulls back. Chair creak. "...What've I got to lose."
- THE PLAYER fills in the form: types any name (filtered, never stored). Email and phone fill themselves in the moment he clicks (could be autofill... or not). Tick "I am available to start Friday, October 13", press SUBMIT. If the player does nothing for 75 s, it fills in for them.
- On submit the PC freezes: the fan and the music slow and drop, the screen dims, 1.4 s of near silence. Then: "Thank you. Your application has been received. Please do not close this window." He leans back. Fade.

Scene 3 - The reply (about 20 s)
- Card: "TWO DAYS LATER". Same chair, same hour, 3:19 AM.
- A mail chime. "New message from Management". The email uses the name the player typed: "Dear [name], ... We are pleased to confirm your employment ... No interview is required. START DATE: October 13 - Friday. REPORTING TIME: 11:00 PM." Signed only "Management".
- "...No way." He slumps back, relieved. "I got it. I actually got it." Wide shot of the quiet room. Fade.

Scene 4 - The taxi (about 46 s)
- Card: "FRIDAY, 10:38 PM". Rainy back road, wipers, quiet radio, an older driver (50-60).
- Driver: "Long night, huh? Not many people heading out this late." / Him: "Yeah. Starting a new job tonight." / "Night shift at a gas station. Somewhere along the highway."
- Driver: "Which one?" / "Pinewood Mart. Out on Route 9."
- The radio hisses with static; the driver's eyes find him in the rear-view mirror. Driver: "...That gas station?" / "Yeah. You know it?"
- Driver, uneasy: "I've driven past it a few times." ... "...Probably nothing. Just an odd place to work nights."
- Silence, just rain and wipers. The driver looks at him in the mirror again: "Just make sure you get home in the morning, kid." Fade.

Scene 5 - The drop-off (about 18 s)
- On the real game map, in the game's own rain and lighting. Wide from the storefront: the cab comes off the highway, pulls in between the pumps. Car door. He's out.
- His point of view: the lit front door of the shop. Behind him the cab backs out and drives off down the highway. Fade, and the player has control standing at that exact spot. The night starts.

WHAT I WANT FROM YOU
Answer in this order, short bullets, no essays:
1. Your honest verdict in 3 lines: does this intro hook a Roblox player in the first 30 seconds? Where will people skip or leave?
2. Pacing: which beats drag, which are rushed, which can be cut entirely. Give a target total length and say why.
3. The hook: what should happen in the first 10 seconds so nobody skips? (Remember: no monster in the intro, the dread must be earned.)
4. Wrongness: rate each creepy detail (visited link, "We've been expecting you", counter 0000007, Friday 13th, autofill, the freeze, no interview, unsigned email, driver's warning). Which land, which are too subtle, which are too obvious? Suggest 2-3 better ones that are cheap to build.
5. Sound: how should the bedroom sound (lo-fi music, room tone, silence) be used to build dread? Where should the music cut out, and why?
6. The player's role: they only act once (the form). Should they do more, or less? What small interactions would raise investment without slowing it down?
7. The ending: does the drop-off hand over to gameplay well? What should the very last shot be?
8. Dialogue: rewrite any line that sounds fake, and say which lines to cut. Keep it quiet, tired, realistic, never dramatic.
9. Top 5 changes ranked by impact vs effort (cheap changes first). For each: what to change, why, and how hard (cheap / medium / expensive).

Don't suggest: a monster appearing in the intro, voice acting I don't have, new full sets, or anything that copies another existing game.
```
