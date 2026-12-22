---
type: design-doc
status: draft (2026-12-09), needs yungpl4to's review
created: 2026-12-09
---
# Night Shift - Offering Questions

Related: [[projects/roblox/design-docs/Night Shift - Story Bible|Story Bible]], [[projects/roblox/design-docs/Night Shift - Design Doc|Design Doc]].

## 1. Who answers at the tree
The Seven. The cultists trapped inside the Lamplighter speak through the old tree, all at once, like a crowd whispering.
Some of them want to be freed, so they tell the truth. Some want a new vessel so they can get out of the Lamplighter, so they lie.
There is no tell. The player only finds out which answers were lies from clues.

## 2. Envelopes and limits (changed 2026-12-10, replaces the price ladder)
- **1 envelope = 1 question.** Night 1 has 3 envelopes. From Night 2 the Lamplighter tops you up to 3 unused ones each visit, 4 on Night 3 (2026-12-16): used 1, he brings 1; used all, he brings 3; used none, nothing. The player can never ask everything.
- Night 1 has 3 hidden in the store: generator shed shelf (`N1_Shed`), the counter envelope (`N1_Counter`), the coffee-station drawer (`N1_Coffee`, open the drawer first).
- The other 11 come from the Lamplighter: 2 on Night 2, 4 on Night 3, 2 on Night 4, 3 on Night 5 (built 2026-12-10).
  - Night 2: at 12:00 AM sharp (changed 2026-12-10, was 2:30 AM; the Night 1 answer "What comes tomorrow?" says midnight). Nights 3-5: a random time in a window. He walks out of the forest beside the old tree, crosses the road at the knocked-down guardrail, walks over the forecourt, opens the front door, goes to the checkout and leaves the envelopes on the worktop in a pile. He looks behind the counter for 4 s, then walks back out the same way. About 55 s.
  - Hiding (Milestone 4, built 2026-12-10): crouch (C) in the strip of floor behind the checkout counter. A "HIDDEN" hint shows while you're safe.
    - Not hidden and in his line of sight (45 studs, 70 degrees either side of where he faces): found.
    - Hidden: found if you move more than 1.5 studs or stand up while he's inside the shop, or on a roll when he looks behind the counter: 10% Night 2, 18% Night 3, 26% Night 4, 35% Night 5.
    - Found: the visit stops (envelopes still appear, always all of them) and he hunts that player for up to 25 s. Light does not stop him for that player. No lunge for the first 3 s, so get up and run. Break line of sight for 5 s and he searches, then gives up.
    - Night 1 never kills, so being found on Night 1 (dev key only) just sends him away.
    - Code: tuning at the top of `Story.Deliveries` (HIDE_ZONE, FIND_CHANCE, SIGHT_RANGE, MOVE_LIMIT). The hand-off to the hunt is in `Systems.Lamplighter` (BorrowBody, `chaseActive`, CHASE_SECONDS, CHASE_GRACE). Hint: `StarterPlayerScripts.HideClient`.
    - Dev key - (minus): sets Night 2 if lower, puts you crouched behind the counter, starts the delivery.
  - Memory (Milestone 5, built 2026-12-10): every visit you spend hidden behind the counter is saved (`Story.CounterHides`, wiped by NEW GAME / START OVER).
    - Next visit he may walk round into the strip and check it himself: 40% per remembered hide (1 = 40%, 2 = 80%, 3+ = always). Anyone crouched there in his view is found.
    - He checks and nobody is there: the memory drops by one. So the smart play is to vary where you hide (behind shelves, out of his sight).
    - Dev key = (equals): cycles your memory 0, 1, 2, 3.
  - Difficulty (Milestone 6, built 2026-12-10). Night 2 is fixed at 2:30 AM. Nights 3-5 roll a random visit time at the start of each shift.

    | Night | Visit time | Sight | View each side | Hide shift allowed | Chase | Head start |
    |---|---|---|---|---|---|---|
    | 2 | 2:30 AM | 45 studs | 70 deg | 1.5 studs | 25 s | 3 s |
    | 3 | 12:30-3:00 AM | 50 | 75 | 1.2 | 30 s | 2.5 s |
    | 4 | 12:00-3:30 AM | 55 | 80 | 0.9 | 35 s | 2 s |
    | 5 | 12:00-4:00 AM | 60 | 85 | 0.6 | 40 s | 1.5 s |

    - Tuning: `VISIT_WINDOW` and `SENSES` at the top of `Story.Deliveries`; `CHASE_BY_NIGHT` in `Systems.Lamplighter`. Shift.Minutes counts from 11 PM (210 = 2:30 AM). Before 2026-12-10 the visit ran at 1:30 AM by mistake.
    - Dev key ] (right bracket): prints tonight's visit time and difficulty, then skips the clock to 2 minutes before the visit.
    - Dev key 7 now also prints envelopes used, offerings and his counter memory.
  - Teasing (Milestone 5): he talks during the visit, as whispered subtitles (no voice recorded yet). Lines for coming in, leaving the envelopes, looking, remembering the counter, giving up, finding you, and leaving. All in `LINES` at the top of `Story.Deliveries`; shown by `HideClient` to players within 80 studs.
  - An earlier night's envelopes are already in the pile when a night starts, even if a visit was missed (late join, restart). Night 1 / START OVER clears the pile.
  - Only the top envelope of the pile shows Take.
  - Code: `ServerScriptService.Story.Deliveries` (route, timing, counts at the top). It borrows the body through `Lamplighter.BorrowBody`, a small hook added to `Systems.Lamplighter`.
  - Dev key Z: he delivers now (on Night 1 he brings Night 2's envelopes).
  - No sound when he puts them down yet: the game has no paper sound. Upload one and add it in `Deliveries`.
- **Paid envelopes (2026-12-10):** every envelope starts EMPTY. Its prompt says "Put in $20" first: that takes $20 from your cash (`Economy.spend`). One wallet since 2026-12-15: serving adds to it, envelopes take from it, and it carries over between nights. Only during the shift. Then the same prompt says "Take". Not enough: "It's empty. You need $20 to fill it". Deliveries work the same way.
  - Since 2026-12-16 Night 1 has 5 customers with up to 5 items: ~$72 fast, ~$52 slow. Old tiers (4 customers, 1 car; Register bonus fast +50%; the perfect and receipt bonuses were removed 2026-12-12, so these tiers need a re-check): noob ~$20, average ~$40, good ~$60, pro ~$80. Pro = 3 envelopes + $20 kept.
  - Filled is saved per envelope (`Story.EnvelopesFilled`), so losing a filled envelope to a death or a full hotbar keeps the money in it. START OVER wipes the story, so money in filled-but-unused envelopes is lost.
  - New players start with little cash, so on a first Night 1 they must sell before they can make an offering (about one offering on a first Night 1).
  - Code: `Economy.spendCash` (new), `Story.Envelopes.take` (fills first), `EnvelopeClient` (prompt text per player via attribute `EnvelopesFilled`). Dev key I also empties them again. Backup: `ServerStorage.Backup_PaidEnvelopes_2026-12-10`.
- **Offering notice (2026-12-10):** `04_Props.OfferingNotice`, a red-bordered paper with its own lamp: "MAKE AN OFFERING / $20. One envelope. One question. / The old tree waits." (text changed 2026-12-22) Final spot (confirmed 2026-12-10): on the wall above the counter envelope.
- The tree only offers tonight's questions (changed 2026-12-15). Unasked ones are gone for that run, asked ones disappear.
- Pick up: Take prompt (E; Q on the counter envelope, where E reads the note). One item in hand, like the fuel can.
- Tree: hold E while carrying one. Asking takes the envelope. "Walk away" keeps it.
- Die, rejoin or pick up something else: the carried envelope goes back where it was. Used ones are saved and never come back. START OVER brings all of them back.
- Per player: in multiplayer everyone has their own envelopes. Taking one hides it only for you. Drawers open for everyone.
- Saved in the story: `EnvelopesUsed`, `EnvelopesFilled` and `Offerings` (night, envelope, $, question).
- Code: `ServerScriptService.Story.Envelopes` (the envelopes), `Story.Offerings` (the tree), `StarterPlayerScripts.EnvelopeClient` (hides them per player), `OfferingClient` (menu). New envelope = tag a copy "Envelope" + attribute `EnvelopeId`; in a drawer add `InDrawer` = drawer name (drawer tagged "EnvelopeDrawer").
- Dev keys: T = tree, then each unused envelope in turn. I = all your envelopes unused again.
- Backup of the old system: `ServerStorage.Backup_Envelopes_2026-12-10`.

## 3. Hidden flags (saved per player)
**Truths** (K = knows)
| Flag | Meaning |
|---|---|
| K_Circle | The counter stands on the centre of the old ritual circle |
| K_Seven | Seven people are trapped inside the Lamplighter |
| K_Cage | The lights and generator are a cage for it, not protection for you |
| K_Chosen | You were picked before you applied |
| K_Breaker | The cage can be opened where the wires go down, under the floor |
| K_Reverse | The rite can be undone: all seven names, spoken in the circle, lantern lit |
| Names | How many of the seven names you know (0-7) |

**False beliefs** (F = believes a lie)
| Flag | The lie | The clue that breaks it |
|---|---|---|
| F_Light (no source since 2026-12-10: Night 1 now tells the truth) | "Stay in the light and it can never take you." | Night 4: a previous clerk's log, "I never left the light. It came anyway." |
| F_Manager | "He watches over you. He wants you safe." | Night 4: hiring records dated weeks before you applied |
| F_Elias | "His name was Elias. He lit the first candle, and he never stopped." (asked on Night 1: "Who is the man with the lamp?") | Night 3: the Elias recording. He ran from it. He's a victim, not the monster |
| F_Keeper | "Take its place, and you walk out free." | Night 4: two photos, the same uniform behind the counter, 20 years apart |

Finding the clue clears the lie. Some clues also give a truth (the hiring records give K_Chosen).

## 4. The seven names
Ruth Calder, Amos Pike, Ida Wren, Thomas Hale, Margaret Dunn, Silas Orr, Nell Ashby.
Elias Voss led the rite but is NOT one of the seven.
- 3 names come from the tree ("Tell me one of your names", Nights 2-4)
- 4 names come from clues (Ruth Calder on a Night 1 clue, back of the chapel photo N2, a voice in the Elias recording N3, a manuscript page N4)

> 2026-12-12: every answer was shortened after the playtest. The wording in the tables below is the old, long one. The live text is in `ServerScriptService.Story.QuestionBank`. Meanings and flags did not change.

## 5. The questions
T = truth, L = lie. Answers are short on purpose: kids skip long text.

**Night 1: The New Employee** (4 new, changed 2026-12-10)
| Question | Answer | Effect |
|---|---|---|
| What is this place? | "A lid. You're standing on what it covers." | T: K_Circle |
| How do I stay safe? | "Feed the generator. In the dark, he can take you. But when he comes inside, the light won't save you. Only hiding will." | T: K_Generator (survival) |
| Who is the man with the lamp? | "His name was Elias. He lit the first candle, and he never stopped." | L: F_Elias |
| What comes tomorrow? | "He comes tomorrow in disguise. Watch the CCTV, then hide." | T: K_Visit (survival) |

- The two survival questions are the ones that get a player through Night 2. Skip them and the visit (2:30 AM, hide behind the counter) and the dark generator kill come with no warning.
- "Who are you?" (K_Seven) was cut. The old "Stay in the light" lie (F_Light) is gone, so the "Stay in the light" trap ending below has no source for now.
- "He won't look like himself": the Night 2 visitor will be the Lamplighter in a shapeshift form (model coming later). Players should recognize him, but something is off. Night 2 code is not changed yet.
- Code: `Story.QuestionBank`. Backup: `ServerStorage.Backup_N1Questions_2026-12-10`.

**Night 2: The Seven** (5 new, changed 2026-12-12)
| Question | Answer | Effect |
|---|---|---|
| What happened here? | "Thirty years ago, seven of us lit seven candles. Something answered." | T: K_Seven (story) |
| Why do the lights matter? | "They aren't for you. They're the bars of a cage." | T: K_Cage |
| Is it safe to cross in the dark? | "No. He waits by the road. Carry a light, and put it on him when he comes." | T: K_Road (survival). Turns the road hunt on |
| Tell me one of your names. | "Amos Pike. I held the third candle." | T: name 2 |
| How do I go down? | "With his key. Watch the cameras. Where he dances, he leaves it behind." | T: K_Key (progress). Turns the CAM 01 dance on |

- Set by yungpl4to 2026-12-10 (replaced "When does he come next?" and "Is the counter still safe?").
- **Asking switches things on (2026-12-12):**
  - Road: asked = he hunts you near the road with the torch off from then on (`Story.RoadWatch`). Not asked = safe until 1 AM each night, then he hunts you with no warning. Nights 2-5.
  - Dance: 30 s after asking, the next time you open the cameras he dances on CAM 01 (about 16 s). Never during his visit or a hunt. Missed = carries over.
- BUILT 2026-12-12: his key lies on the kerb of the lone pine after the dance (`Story.CellarKey`, K_CellarKey). Cellar doors beside the shed open to everyone from Night 3; his key opens the chain one night early, on Night 2 (changed 2026-12-15). The steel door to the ritual room now needs the ritual key, see Night 3 and 4.
- Cut: "Will the manager help me?" (F_Manager, so the "Finish the rite for the manager" trap ending has no source now) and "What do the symbols mean?" (hint only).

**Night 3: The Summoning** (3 new, then 3 others after the cassette, changed 2026-12-15)
| Question | Answer | Effect |
|---|---|---|
| Hand me the cassette. | "Take it. Play it below. Don't turn around." | T: K_Cassette. Plays on the old TV in the cellar (`Story.TapeTV`): K_TapeSeen, breaks F_Elias. The tape ends with the seven merging into him |
| What if the lights die? | "The fuses are in the cellar. Bring your flashlight." | T: K_Fuse |
| Tell me one of your names. | "Ida Wren. I was the youngest." | T: name 3 |

**After "Hand me the cassette."** (set by yungpl4to 2026-12-15, built). The fuse and name questions are gone and these take over:
| Question | Answer | Effect |
|---|---|---|
| How do I get the ritual key? | "A sacrifice. The boss never takes it off." | T: K_Sacrifice |
| Who comes tomorrow? | "The manager. Shine the holy light on him." | T: K_HolyLightUse. Night 3 only |
| How do I quit? | "Nobody quits. The last one is under your counter." | Mood only |

- Never asked for the cassette = the three never show.
- He tops you up to 4 that night (2026-12-16): the cassette + all three questions ($80). Estimate from the prices: serving everyone makes about $93, or $118 with fast checkouts.
- True ending: ask for the name (Ida Wren) BEFORE the cassette. It is gone after it.
- **Ritual room:** the steel door in the cellar says "Locked. It needs the ritual key". Nothing gives that key on Night 3.
- **Holy light:** a small brass candle lamp on the cellar floor, between the old machine and the barrels near the steel door (`Story.HolyLight`, K_HolyLight). Saved per player. It has no use until Night 4.

**Night 4 blueprint** (yungpl4to 2026-12-15, NOT BUILT, Nights 4-5 are on hold)
1. The manager comes to the station.
2. You shine the holy light on him.
3. You sacrifice him. That gives the ritual key (K_RitualKey).
4. The key opens the steel door: the ritual room.
- Still open: what happens if you never found the holy light or never asked for the cassette, and what happens in the ritual room.

- Cut: "Can I quit?", "Why me?" (K_Chosen) and "What's under the floor?" (K_Breaker). Night 4 gives both flags.

**Night 4: The Vessel** (5 new, changed 2026-12-12)
| Question | Answer | Effect |
|---|---|---|
| How does this end? | "Take its place, and you walk out free." | L: F_Keeper |
| How do we free you? | "Say all seven of us, in the circle, with the lantern lit." | T: K_Reverse |
| How do I break the cage? | "Cut what feeds the light. All of it. At once." | T: K_Breaker (if not known yet) |
| Does the manager know? | "He chose you. He is more afraid of it than you are." | T: K_Chosen (story) |
| Tell me one of your names. | "Thomas Hale. Tell them we tried to stop it." | T: name 4 |

**Night 5: The Last Light** (2 new, the tree is dying)
| Question | Answer | Effect |
|---|---|---|
| Which of you lied to me? | The truthful voices name one lie you still believe | Clears one F flag (the oldest) |
| Is there a way out? | "There are three doors. Only two are real." | Hint only |

## 6. The ending: the final choice
On Night 5, in the chamber under the counter, the player picks one action. **What you learned decides which actions you see.** Truths unlock real options. Lies you still believe unlock trap options that look right.

| Action shown | Shown when | Ending |
|---|---|---|
| Break the cage | K_Cage and K_Breaker | **A - The Escape** |
| Speak their names | K_Reverse | **C - Seventh Sin** if Names = 7, otherwise **Failed Vessel** (the rite breaks halfway) |
| Take your place (shows as "Be free" if F_Keeper) | always | **B - The New Keeper** |
| Stay in the light | F_Light | **Failed Vessel** |
| Finish the rite for the manager | F_Manager | **Failed Vessel** |
| Smash Elias's lantern | F_Elias | **Failed Vessel** |

- **Failed Vessel:** the ritual tries to use you and fails, like every clerk before you. You're consumed and the station goes dark. A new job ad appears.
- **New Keeper:** the default. You give in and become the thing behind the counter (the existing "Taking your place" scene).
- If the player waits too long without choosing: New Keeper.

## 7. Why this works
- **Correct questioning matters.** Escape needs 2 specific truths. Seventh Sin needs K_Reverse plus all 7 names (3 tree questions + 4 clues), so it's the hardest ending.
- **Lies are fair.** Every lie has a clue that breaks it, placed on the main path the player will very likely see.
- **Replay value.** About 12 of 20 questions get asked, so a second run asks different ones and sees other endings.
- **Kid-friendly.** Short answers, and the choice is a menu of actions, not a puzzle.

## 8. Death (decided 2026-12-09)
- Dying + START OVER: back to Night 1 with a **fresh story** (truths, lies, names, asked questions all wiped). Cash is kept. Reason: players often die because of wrong choices, so a fresh run lets them choose differently.
- Robux "Continue Your Shift" (no limit since 2026-12-22; R$25, and every revive doubles the next price up to R$400, back to R$25 every new night and with a new run): stay on the same night, story kept.
- Getting fired was removed (2026-12-09). Replaced by **the manager's count**: if **nobody was served** that night ($0 earned; spending doesn't count since 2026-12-15), the manager shows up at 5 AM, asks how much you made, sees $0 and snaps (jumpscare). Then the normal death screen: START OVER = Night 1, fresh story; Robux Continue = the night still passes.
- Any amount above $0 at 5 AM = safe. No quota (removed 2026-12-10): the HUD shows "TONIGHT: $X", green above $0. Buying envelopes never brings the manager (2026-12-15).
- Confirmed 2026-12-10: the code had grown a strike system (second night under quota = the manager kills you). Removed; `Systems.ManagerAudit` now matches this section again.
- Code: `Systems.ManagerAudit` (lines + timing at the top), `ManagerAuditClient` (camera, light, face, sting). Studio test: DevCommand "Audit".
- Still open: a catch-up so replaying Nights 1 to N isn't a chore (shorter replay nights or a pre-filled envelope).

## 9. Where the tree is (decided 2026-12-09)
- Directly across the highway from the gas station front, at about (2, 0, -89), just past the far shoulder, with the offering side facing the station.
- One guardrail beam opposite the station lies knocked down on the gravel, so players (who can't jump) can step across. Original beam backed up in `ServerStorage.Backup_OfferingTreeMove_2026-12-09`.
- Envelope note (2026-12-10): "There's money in this envelope... One envelope, one question."

## 10. Build notes
- Flags live in StoryState (server only) and save with PlayerData. The client never sets a flag.
- The question remote sends a question ID only. The server checks it's on tonight's list, not already asked, and that the player is carrying an unused envelope.
- Answers: whispered voice lines + subtitle, maybe carved into the bark after.
- Questions and answers go in a config module, so the writing can change without code.
