# Decisions Log

Append-only record of meaningful decisions and why they were made. `/level-up` Phase 2 (Method interview) writes scoped automation specs here. You can also append manually whenever you decide something worth remembering.

**Format per entry:**

```
## YYYY-MM-DD — Short title

**Decision:** what was decided.

**Why:** the reasoning, constraints, and what would change your mind.

**Alternatives considered:** what else was on the table.

**Owner:** who's accountable.
```

Keep it terse. Future-you will thank present-you for capturing the *why*, not just the *what*.

---

## 2026-09-06 - Audit evidence and routing maintenance

**Decision:** Ship audit rubric v2 and a small /link skill. Audit scores working evidence across the Four Cs, checks operating-manual routing and freshness, and passes one concrete gap into /level-up. A selected repair can improve an existing workflow instead of creating another skill.

**Why:** File counts, configured keys, named rituals, and recent edits do not prove an operational AIOS. Source findability and freshness need explicit checks.

**Alternatives considered:** Keeping presence-based scoring or requiring a hot cache. Neither reliably establishes retrieval quality or successful execution.

## 2026-09-06 - Portable skills and automatic audit history

**Decision:** Ship all four skills for Claude Code and Codex, with bundled resources, matching operating manuals, and a script for regenerating Codex copies. Audit reports are saved automatically, preserve previous runs, and track findings across comparable inspections.

**Why:** Students need the same shared guidance when switching assistants and evidence of actual improvements over time. Intentional runtime adaptations, unknown verification, and confirmed defects are reported separately.

## 2026-09-06 - Portable 3D Brain skill

**Decision:** Add `/3d-brain` for Claude Code and Codex. Ask for a name and categories, map selected local folders, and scaffold a bundled, configurable application with spherical placement, Cinema, and interactive growth replay.

**Why:** Shipping the working renderer preserves the intended appearance and interactions across AIOS installations. A prose-only prompt would produce inconsistent recreations. User config and graph data remain local; the public package includes only code, documentation, dependency notices, and fictional test inputs.

## 2026-09-06 - Add ongoing context interviews

**Decision:** Adapt Herk-2's grill-me skill for the student kit and ship matching Claude/Codex packages. Save every answer to brainstorms/, preserve resumable Q&A history, and update canonical context only with confirmed facts during requested context-building sessions.

**Why:** Onboarding is an initial snapshot. Ongoing interviews capture changing priorities, decisions, and preferences while keeping tentative ideas distinct from current business facts.

## 2026-11-27 - Adopt fwjelaa vault plugin

**Decision:** Move the fwjelaa vault to `C:\Vaults\fwjelaa` and install it as a Claude Code plugin. Use its skills for scaffolding (maps, UI, safety checks) and its notes as reference.

**Why:** Directly targets the top pain: idea to build in Studio. The Luau check hook catches common remote, DataStore and purchase mistakes.

**Guardrail:** Still build one core system per game by hand (90-day priority). Don't let the plugin write everything.

**Alternatives considered:** Keep using notes only in Obsidian. Rely on Roblox Studio MCP alone.

**Owner:** yungpl4to

## 2026-11-27 - Game #1 is Night Shift

**Decision:** Game #1 is Night Shift: single-player forest gas station, job sim plus horror. Threat is the Lamplighter (light-based AI). I build the shift clock myself. Claude builds the rest in 7 milestones, one at a time, with a check-in after each. Target ship Jan 15, 2027.

**Why:** Small map, strong mood, replayable 6-minute nights, fits 7 weeks. Single-player servers keep AI and sync simple.

**Alternatives considered:** Simulator (crowded), obby (weak monetization), tycoon (easy to overscope). Data saving or generator as my system (picked shift clock).

**Owner:** yungpl4to

## 2026-11-27 - Night Shift: daily cash quota

**Decision:** Each night has a cash quota (night 1 $40, +$15 per night; retuned same day to $30 +$12 after playtest: customers too frequent, now 45-65s apart, max 2 waiting). Reaching 6 AM under quota = "FIRED", replay the night. Prices: Chips $5, Soda $4, Coffee $6, Batteries $8, Fuel $15. Quota logic publishes Shift.QuotaMet; the 6 AM result stays in the user's shiftclock script.

**Why:** Gives each night a goal and pressure beyond surviving, and makes serving customers matter. ~8 customers (~$80) per night leaves room for mistakes early, tighter later.

**Alternatives considered:** No quota (cash only for upgrades). Softer penalty (lose cash instead of replay).

**Owner:** yungpl4to

## 2026-11-27 - The Lamplighter design locked

**Decision:** Night Shift's threat is the Lamplighter: the station's old night worker, wants your place behind the counter. Signature mechanic Imperfect Mimicry (rare, delayed, slightly wrong copying). Light is the only defense ("Light is safety, not walls"): can intimidate in light, can only kill in darkness with a 1.5s grab window. No monster sounds, no jumpscare stingers. Death scene "Taking your place". Escalates over nights (N1 watch only).

**Why:** Original identity and motive, built for paranoia instead of a learnable chase pattern; ties generator, flashlight and batteries into one survival loop.

**Alternatives considered:** Ancient forest entity; light-baiting hunter; constant chaser.

**Owner:** yungpl4to (full spec: brainstorms/2026-11-27-lamplighter-design.md)

## 2026-11-27 - Night Shift: paid revive after death

**Decision:** After the death scene the player chooses: CONTINUE for R$ 25 (Developer Product), once per night = revive on the spot behind the counter, same time of night, free generator refuel, Lamplighter pushed back; or START OVER for free = back to night 1, cash kept. Night clock pauses while choosing (30s timeout = start over).

**Why:** First real monetization in game #1 (toward the 1,000 Robux goal). Cheap impulse price; once per night keeps the Lamplighter scary. Free option keeps cash so a death hurts without making players quit.

**Alternatives considered:** Restart same night (current free behaviour), skip to next night (buys past quota/danger), full reset to $0, R$ 49, unlimited revives.

**Owner:** yungpl4to

## 2026-11-28 - Night Shift: cashier redesign (M4.5)

**Decision:** Replace "deliver the requested item" with real checkout: customers browse, take items from shelves, put them on the belt, the player scans each one into a POS screen, customer pays and leaves. Front door becomes automatic sliding glass. Fuel-pump customers walk in and pay at the register. The player keeps carrying for their own use only (fuel can to the generator, batteries). Customers react to the Lamplighter by threat level (uneasy, stare, drop baskets, run, hide). Night 1 sightings vanish when looked at instead of standing still. The checkout counter is moved next to the entrance and built first, because queue spots, the scanner and customer paths depend on it.

**Why:** The old loop was repetitive and didn't feel like a cashier job. Ordinary work makes the horror land harder, and customers in the store give the Lamplighter something to disrupt.

**Alternatives considered:** Keep delivery customers. Keep the swing door. Fuel customers auto-pay. Remove carrying completely.

**Owner:** yungpl4to

## 2026-11-28 - Night Shift: Pinewood mart model replaces the old shop

**Decision:** Use the user's gas-station-mart model as the whole building (shop, canopy, pumps, lot). It was rebuilt in Studio as 1,616 plain Parts (every piece of the model is a box), not uploaded meshes. Every product is its own part, so customers can take real items. The front doors become automatic sliding glass that needs generator power; with the power out they are opened by hand. The old shop, the custom checkout lane and the old props are archived in ServerStorage, not deleted. The working checkout parts (scanner, belt, POS, card terminal) get fitted onto the model's own counter in step 2.

**Why:** The user prefers their model's look. Parts instead of meshes give exact collisions for players, customers and the Lamplighter's line-of-sight checks, individually pickable products, and no upload or moderation wait.

**Alternatives considered:** Use the model only as a layout blueprint. Use only its interior pieces. Upload it as meshes.

**Owner:** yungpl4to

## 2026-11-30 - Night Shift: 1-4 player co-op (replaces single-player)

**Decision:** Night Shift becomes 1-4 player co-op. A lobby comes later: players form a group, choose 1-4, and are sent together into a private server. When the Lamplighter catches a player, they spectate a living teammate until dawn; the shift keeps running; if everyone is caught, the night is lost. A caught player can be revived with Robux, paid by themselves or by a teammate. Money: one shared team quota per night, each player keeps their own cash for their own upgrades. Order: server size 4, Lamplighter multi-target, per-player peripheral sightings, death -> spectate + Robux revive (self or teammate), money check, then saving (built multiplayer-ready), then the lobby. The story line moves to the first update after launch.

**Why:** The big Roblox horror hits are co-op, and playing with friends drives recommendations. Co-op fits the station naturally (register, fuel, generator) and the Lamplighter gets scarier when it picks off whoever is alone in the dark. The paid revive becomes a co-op purchase.

**Alternatives considered:** Stay single-player (simpler, worse growth). 1-2 duo. 1-6 (horror weakens). Teammate revive by reaching the body with a light (more to build). Respawn after a delay (death stops being scary). Fully shared wallet. Fully separate quotas.

**Owner:** yungpl4to

## 2026-12-03 - Night Shift: intro set lighting and rendering rules

**Decision:** Every light in the intro sets (Workspace.IntroSets) has Shadows off. Light that must not pass through walls uses a SpotLight aimed away from the room, not a PointLight. IntroSets and every model inside it use LevelOfDetail = Disabled. Scene 1 keeps subtitles on, and voice lines are added later via `IntroConfig.Dialogue[*].Voice` once the user records them.

**Why:** Shadow-casting lights rendered black in this place. With StreamingEnabled and the character waiting at the station 3000 studs away, LevelOfDetail Automatic drew the bedroom as a far-away proxy, so the room was invisible at the start of the intro. Robotic text-to-speech would break the voice brief.

**Alternatives considered:** Keep shadows on and debug the black render. Move the intro sets next to the station. Move the character to the set during the intro. Use Windows text-to-speech voices.

**Owner:** yungpl4to

## 2026-12-03 - Night Shift: playable job form asks for a name only

**Decision:** In the opening cutscene (Scene 2) the player types only a name on the job form. Email and phone are never asked: they fill in by themselves with fictional values (the email is built from the name). The name is filtered on the server (`IntroNameFilter`, TextService) before it is shown again, stays on that player's client, and is never saved. The form says "Type any name. Don't use your real details." Empty, idle 75 s, or filter failure falls back to "Alex Carter". Scene 3's email greets the player by the filtered first name.

**Why:** The user wanted players to fill in the form themselves. Asking for an email or phone risks Roblox's personal-info rules, and younger players would type real details. Roblox requires player-typed text to be filtered before it is shown, even only to that player. Autofilled contact details keep the creepy "they already know you" beat.

**Alternatives considered:** Let players type name, email and phone. Keep the form fully scripted with no player input. Show the typed name without filtering.

**Owner:** yungpl4to

## 2026-12-04 - Night Shift: manager character and animation set approved

**Decision:** The generated "Manager V1" (R15, dynamic head, charcoal suit) is the manager's look. All 13 clips built in the test place are approved: Walk, Stop, LookBack, Idle, HeadTilt, three twitches (head, shoulder, hand), Talking, Standing_Stare, WalkAway, TurnAround and TieAdjust, plus the ManagerFace eye and blink module. The "slightly wrong" movement is controlled stillness: a perfectly level head while walking, a head-first look-back, and long near-motionless pauses. The name badge becomes a separate prop. Next: upload the clips and swap him into the game (needs a separate OK).

**Why:** The movement reads as a tired man holding fear down, which fits the story better than monster-style twitching. Building and reviewing everything in a separate test place kept the game untouched until the set was approved.

**Alternatives considered:** Keep the blocky placeholder. Use Roblox default walk and idle. Hand the animation to a Blender workflow.

**Owner:** yungpl4to

## 2026-12-05 - Night Shift: manager walks at 2.9, hurries at 3.6, animations live in ManagerBody

**Decision:** The manager tours at 2.9 studs/s, the walk clip's own pace (80 steps per minute), and hurries to the car at 3.6. The 13 uploaded clips are wired into the welcome through a new module, `Systems.Manager.ManagerBody`, which owns animation, turning, eyes and twitches. `Systems.Manager` keeps the tour logic.

**Why:** 4.5 and 7 were tried first and read as unrealistic: at 7 the walk clip ran 2.4x, a running cadence. Matching the clip's own pace keeps the feet planted and fits a tired, careful man. One module for the body keeps the welcome script readable and makes a later model swap safe.

**Alternatives considered:** 4.5 / 7. Keeping Roblox's default 9 / 15. Putting the animation code straight into the Manager script.

**Owner:** yungpl4to

## 2026-12-05 - Night Shift: manager walk raised to 3.4 / 4.2, turns rebuilt

**Decision:** The manager walks at 3.4 studs/s and hurries at 4.2. He follows his facing round corners (120 deg/s, started early) instead of sliding sideways. Turns of 35 deg or more on the spot use a stepping turn clip for the correct side. A mirrored left-turn clip (Manager_TurnAround_L, asset 91895433665180) was uploaded for this.

**Why:** The user found 2.9 a bit slow and the turns unrealistic. Measured causes: up to 75 deg of sideways slip at corners; small turns spun on planted feet; left turns played the right-turn clip, so his head led the wrong way.

**Alternatives considered:** Keep one turn clip for both sides. Use a plain rotation with no steps. Stop at every corner and turn on the spot.

**Owner:** yungpl4to

## 2026-12-05 - Night Shift: landscape only, no jumping

**Decision:** The game is locked to landscape (`StarterGui.ScreenOrientation = LandscapeSensor`) and the player can't jump (`StarterPlayer.CharacterJumpHeight = 0`), which also removes the phone jump button.

**Why:** First step of the mobile plan. Portrait was allowed but nothing was laid out for it. The game never needs a jump, and the jump button took the best thumb spot and sat on top of the action buttons and the POS panel. Checked: no script relies on jumping, and every interaction spot is reachable on foot.

**Alternatives considered:** Keep the jump button and only move the action buttons. Support portrait with a second layout.

**Owner:** yungpl4to

## 2026-12-05 - Night Shift: phones get their own lighting tier

**Decision:** Phones and tablets (touch, no keyboard) on Automatic or graphics 1-5 use a new `Mobile` lighting tier (`LightingConfig.QualityTiers.Mobile`): exposure 0.25, ambient a bit above PC, lamps x1.1, softer contrast, classic fog to 130 studs. They used to get the `Lowest` tier.

**Why:** Real-phone test was nearly black. `Lowest` was built to darken low-graphics PCs (where lights spread into a flat glow), but on phones it stacked lower exposure, half the ambient, dimmer lamps and harder contrast on top of the phone's own weaker lights. Horror games keep darkness through contrast between light pools, not by dimming everything.

**Alternatives considered:** Retune `Lowest` for everyone (would also brighten low-graphics PCs). A brightness slider only (still planned as fix B, but players shouldn't need it to see the store).

**Owner:** yungpl4to

## 2026-12-10 - Night Shift: the manager only comes at $0

**Decision:** The 5 AM manager audit only happens when the player earned $0 that night. Under quota but above $0 shows a "Short tonight: $X of $Y" note and nothing else. The strike system (second night under quota = killed) is removed from `Systems.ManagerAudit`. `Story.QuotaStrikes` stays in the save layout, unused.

**Why:** Matches the 2026-12-09 design (Offering Questions doc, section 8). Dying for being a little short felt unfair; the manager is the punishment for doing nothing at all.

**Alternatives considered:** Keep warning-then-kill on repeat misses. Fired and replay the night.

**Owner:** yungpl4to

## 2026-12-10 - Night Shift: Night 1 questions prepare you for Night 2
- Night 1 tree questions: What is this place? / How do I stay safe? / Who is the man with the lamp? / What comes tomorrow?
- "How do I stay safe?" now tells the truth (feed the generator; hiding, not light, beats his visit). "What comes tomorrow?" warns about the 2:30 AM visit: watch the cameras, hide behind the counter, he won't look like himself.
- "Who are you?" cut. The "Stay in the light" lie (F_Light) has no source now.
- Why: Night 2 has no envelopes to find, so players need to learn on Night 1 that the Lamplighter comes to drop them and that they must hide. Picking those two questions = survive Night 2.
- Next: the Lamplighter visits in a shapeshift form (model from yungpl4to later). Night 2 code untouched for now.

## 2026-12-10 - Night Shift: Night 1 earnings tuned to envelope tiers
- Night 1: 4 shop customers (was 5), 1 fuel car (was 2). Nights 2-5 unchanged.
- Target: noob ~$20 (1 envelope), average ~$40 (2), pro ~$60 (3). Envelopes are $20.
- Why: how well you work decides how many questions you get, so how ready you are for Night 2.
- Backup: ServerStorage.Backup_NightPlan_2026-12-10.

## 2026-12-10 - Night Shift: envelopes are paid from tonight's sales
- Filling an envelope takes $20 from cash AND tonight's earnings, only during the shift. Spend everything and the manager comes at dawn ($0 rule).
- Night 1 tiers: noob ~$20, average ~$40, good ~$60, pro ~$80 (3 envelopes + $20 kept).
- Register bonuses raised for all nights: fast +50% (was 25%), perfect +$3 (was $1), receipt tip +$3 (was $1).
- Why: greed is a risk. You can ask everything, but you must keep something to survive the audit.
- Backups: ServerStorage.Backup_EnvTonight_2026-12-10_* and Backup_NightPlan_2026-12-10.

## 2026-12-10 - Night Shift: no quota
- The nightly quota is gone. The only money rule: $0 earned tonight at 5 AM = the manager kills you.
- HUD shows "TONIGHT: $X" (green above $0). No "Short tonight" warning.
- Backups: ServerStorage.Backup_NoQuota_2026-12-10_*.

## 2026-12-10 - Night Shift: Night 2 visit at midnight, new Night 2 questions
- Night 2: the Lamplighter comes at 12:00 AM sharp (was 2:30 AM). Night 1's "What comes tomorrow?" now says midnight.
- Night 2 questions: Why do the lights matter? / When does he come next? / Tell me one of your names. / Is the counter still safe? The two new ones are the Night 3 survival questions.
- Cut: "Will the manager help me?" (F_Manager) and "What do the symbols mean?".
- Why: same pattern as Night 1. Each night, 2 of the 4 questions teach you how to survive the next night.
- Backups: ServerStorage.Backup_N2Midnight_2026-12-10_*.

## 2026-12-10 - Night Shift: Night 2 questions point to the road and the basement
- Night 2: Why do the lights matter? / Is the offering safe in the dark? / Tell me one of your names. / How can I go below?
- "Is the offering safe in the dark?" -> keep your torch on crossing the road. "How can I go below?" -> a key in the tree's roots where the Lamplighter dances.
- Planned features these promise: road kill with torch off, the key at the tree, the basement ritual that frees the Lamplighter.
- Replaced the Night 3 timing / counter-memory questions.

## 2026-12-11 — Night 3 road rule and the four-legged Lamplighter
- **Decision:** Nights 3-5: stepping onto the road with the torch off brings the Lamplighter out of the north trees on all fours. Torch on before he reaches you = he stops and scrambles back. He reaches you = the brain's normal soul kill.
- **Also:** Night 3 rain starts heavy (0.8 at 11 PM, full storm by 1 AM, lightning from midnight).
- **Why:** the Night 2 tree answer ("Keep your torch on when you cross") now has teeth. The crawl gives Night 3 a new, readable threat without new AI.
- **How:** new `Story.RoadWatch` (server) borrows his body via `BorrowBody`; new `ReplicatedStorage.Lamplighter.CrawlGait` draws the crawl (IK hands/feet, head locked on you); `LamplighterLocomotion` got a small hook behind `Gait = "Crawl"` (approved, backup in ServerStorage). AI scripts not changed.

## 2026-12-11 — Road crawl v2: stalk, charge, vanish
- **Decision:** outside with the torch off on Nights 3-5, he crawls slowly out of the trees where you can't see him and creeps closer. Step toward the road with the torch off and he charges. Shine the torch ON him and he vanishes.
- **Why:** more dread before the attack, and the torch becomes an aimed weapon, not just a switch.
- **Change from v1:** a torch that is only switched on no longer stops a charge; it has to hit him.
- Stalk waits until the player has been inside once that night (spawn is on the forecourt).

## 2026-12-12 — Night 3 tree dance on CAM 01 (where the key is)
- **Decision:** once a player knows "How can I go below?" (K_Key), the next time they open the cameras on Night 3+ the Lamplighter is dancing in front of a lone pine on CAM 01. He stares into the lens now and then, then walks off. Seeing it saves K_KeyTree. The key at that tree comes later.
- **Where:** a new lone pine on a small dirt island at the forecourt's road edge (`04_Props.KeyTree`, between the in and out car lanes). yungpl4to picked this over the forest: the Night 3 storm fog hides anything past ~58 studs on CAM 01, so trees across the road (75-90 studs) were invisible.
- **How:** `Story.TreeDance` (server) decides who sees it. `TreeDanceClient` draws a local-only puppet. AI, CCTV and Lamplighter scripts not changed. If missed on Night 3 it carries on to later nights until seen. Dev key ' (Quote).

## 2026-12-12 - Night Shift: dev keys replaced by a click menu
- **Decision:** the letter/number dev keys are gone. Press 0 (or tap DEV) and click a named button. Every dev feature has one.
- **Why:** `,` (finale) and `'` (tree dance) got mixed up, and X (skip the tour) also blew a fuse.
- **Also new:** Night 1-5 buttons, Power back on, Revive me. Tree dance now always sets Night 3 and fixes the power.
- **Backup:** ServerStorage.Backup_DevMenu_2026-12-12. The other dev needs to know: their keys (H, Y, O, P, M) are buttons now.

## 2026-12-12 - Night Shift: asking the tree switches things on
- **Decision:** two new story questions (Night 2 "What happened here?", Night 4 "Does the manager know?"). Two Night 2 questions reworded: "Is it safe to cross in the dark?" and "How do I go down?".
- **Road:** asked = hunted near the road with the torch off right away. Not asked = safe until 1 AM, then hunted with no warning. From Night 2.
- **Dance:** plays on Night 2, the next camera check 30 s after asking. Cut from 33 s to about 16 s.
- **Why:** questions now change the game instead of only warning about it.
- **Later:** key can be picked up on Night 2, the basement opens on Night 3.
- **Backup:** ServerStorage.Backup_AskTriggers_2026-12-12. The other dev needs to know: `RoadWatch` now starts on Night 2.

## 2026-12-12 - Night Shift: one-button register, pump and envelope
- **Decision:** one button serves the whole customer: Scan once per item, then Take payment. Change and receipt happen by themselves. Same button on PC (E or Enter), phone (tap) and gamepad (X).
- **Also:** hold Fill Up at the car and the nozzle comes to you, then hangs itself up when full. One press fills and takes an envelope. The envelope pile can't be used while a customer is checking out.
- **Why:** a playtester found the register hectic. A 6-item cash customer took about 19 actions, now 7.
- **Trade-off:** no more wrong-change mistakes, so the perfect +$3 and receipt +$3 bonuses are gone. Fast +50% stays.
- **Dev menu:** new CUSTOMERS group (Till test, Customer now, Fuel car now).
- **Backup:** ServerStorage.Backup_SimpleCashier_2026-12-12.

## 2026-12-12 - Night Shift: one-tap interactions on phones
- **Decision:** touch players get a big USE button in a fixed spot left of the action buttons, for every prompt. One tap does it all: held actions (fill up, refuel, pull cord) finish by themselves. Walking away cancels.
- **Why:** the only touch button was a 40 px card that moved with the world, and slipping off it cancelled the hold.
- **How:** `PromptUI` (all prompts, so new ones get it for free). Two prompts at once = two stacked buttons. Hidden at the till, where the POS button is. PC and gamepad still hold the key.
- **Also:** the Note button moved out from behind the money box; fuel cans can be grabbed from 7 studs (was 5).
- **Backup:** ServerStorage.Backup_TouchPrompts_2026-12-12.

## 2026-12-12 - Night Shift: cellar beside the shed, and his key
- **Decision:** the basement entrance is now chained double doors outside, next to the generator shed. The trapdoor in the shop is gone. The rooms moved with it, unchanged.
- **Locks:** cellar doors are chained on Nights 1-2 and open to everyone from Night 3. The steel door to the ritual room needs his key.
- **Why two locks:** the fuse panel is in the cellar and fuses can blow from Night 3. If the cellar itself needed the key, a player who missed it would be stuck in the dark.
- **Key:** ask "How do I go down?", see the dance on CAM 01, pick it up at the lone pine (Night 2+). Per player, saved, wiped by START OVER.
- **Also:** the rusty wrench no longer opens the steel door (its note now says he keeps the key on him). New lamp over the doors. Dev menu group CELLAR + KEY.
- **Backup:** ServerStorage.Backup_CellarMove_2026-12-12 (floor parts, trapdoor, scripts; Move = how far the rooms shifted).

## 2026-12-12 - Night Shift: second playtest fixes (simpler actions, minimal phone UI)
- **Fuel:** no nozzle to pick up. Hold at the car: white circle, "Hold", done. The nozzle moves by itself. All hold actions use the circle.
- **Doors:** one button per door. Phones had the card on the door AND the USE button; now only the button. Fridge pair opens with one prompt.
- **Drawers:** shut themselves once the item is taken, or after 4 s with nobody near (`Systems.Drawers`).
- **Register:** works only standing up, at the scanner, facing the counter (`ReplicatedStorage.CashierSpot`). Not while crouched or hiding.
- **Tree answers:** all cut to about 60 characters or less, shown upper middle, clear of the UI. Text lives in `Story.QuestionBank`.
- **Hint board:** the red-string board shows a TONIGHT note with 3 hints per night (`Story.HintBoard`). The other board stays about envelopes.
- **Phone HUD:** icon + bar, cash only, night card for 6 s, stamina only while used, Light and Reload buttons only when useful.
- **Backup:** ServerStorage.Backup_Playtest2_2026-12-12.

## 2026-12-12 - Night Shift: creepier hints, plainer tree answers, small animated UI
- **Hint board:** new creepy lines, none repeat a tree answer (`Story.HintBoard`).
- **Tree answers:** plain words, all under 60 characters (`Story.QuestionBank`). Meanings and flags unchanged.
- **HUD:** one small layout on every device. Icon + bar and cash only. Night card drops in for 5 s. Stamina only while used. Low bars throb. Hotbar only while carrying. Dropped from the PC HUD: percent text, TONIGHT earnings, key labels until the battery is low.
- **Backup:** ServerStorage.Backup_SmallUI_2026-12-12.

## 2026-12-12 - Night Shift: he comes in disguise, and sleep paralysis instead of a kill

**Decision:** On Nights 2-5 the Lamplighter brings the envelopes disguised as a black, faceless, jittering customer (CCTV glitches while he's on camera). In the doorway he stops and looks at the register.
- Everyone hidden: he drops the envelopes and leaves.
- Someone in the shop not hidden: sleep paralysis. They can't move, the camera locks on him, he says "If you had made enough offerings, you would know how to survive." (asked players: "You knew I was coming."), then lights, lightning, black jump cuts and his real form, then dark and he's gone.
- After it: Night 2 and never asked = spared. Asked but not hidden, or Night 3+: 8 seconds to hide, then he hunts from the front door.
- Tree answer, Night 1 "What comes tomorrow?": "He comes tomorrow in disguise. Watch the CCTV, then hide."

**Why:** He came too fast and killed players who never knew he was coming. Now the first mistake scares and teaches.

**Alternatives considered:** Attack on sight (the old way). Cut: it felt unfair.

**Where:** `Story.Deliveries`, `LamplighterVisitClient` (empty `SOUNDS` table at the top), `ReplicatedStorage.Lamplighter.DisguiseRig`. His brain script was not changed. Dev menu: "Visit: never asked", "Visit: asked, not hidden". Version 629, backup `ServerStorage.Backup_DisguiseVisit_2026-12-12`.

**Owner:** yungpl4to

## 2026-12-12 - Night Shift: the tree gives a cassette, the old TV shows the failed ritual

**Decision:** Night 3 has three new questions. "Hand me the cassette." gives a tape for the old TV in the cellar. It plays a 23 second scene, filmed live on a hidden set made of parts.
- Seven in hooded robes, a chalk circle, seven lamps, a well. Something takes the rope, the lamps die, they vanish, the Lamplighter climbs out.
- Elias holds the camera, so watching it breaks the lie F_Elias and saves K_TapeSeen.
- Scare only. No kill. Can be watched again.
- Robes, circle and captions were added after the first version looked like workers at a well.

**Why:** Shows the story instead of telling it.

**Alternatives considered:** Uploaded pictures of the ritual. Cut: Roblox moderation gave a warning. Uploaded video costs 2,000 Robux.

**Where:** `Story.TapeTV`, `TapeSceneClient` (`SOUNDS` table at the top, `Voice` is empty), `ReplicatedStorage.Story.WellSet`, `Worker`, `Cassette`, `Basement.TapeTV`. Dev menu: "Cassette + old TV", "Take cassette away". Version 634, backup `ServerStorage.Backup_TapeTV_2026-12-12`.

**Owner:** yungpl4to

## 2026-12-13 - Night Shift: the tape gets real robes, chanting and humming

**Decision:** The seven are now a modelled hooded figure (made in Blender), not blocks. The tape runs about 32 seconds.
- New opening shot along the hoods. They sway, raise an arm, then kneel as the lamp goes into the well. Candles go out one by one.
- Banners and floor marks use our own sign: a lantern with a flame. No crosses or real religious signs.
- Sound: humming from the first picture, chanting over it that gets louder. All voices stop when the rope is taken. After the seven vanish, a voice hums alone.

**Why:** Players didn't read the first version as a ritual.

**Where:** `ReplicatedStorage.Story.Cultist` (replaces `Worker`), `WellSet`, `TapeSceneClient` (`Chant`, `Hum`, `LoneHum` in `SOUNDS`). Sounds are Epic Score "GREGORIAN 01 / 02 / 06" from the Creator Store (9043351479, 9043351784, 9043351958). Robe model asset 134946513754604, source `projects/roblox/assets/cultist/`. Version 640, backup `ServerStorage.Backup_TapeRobes_2026-12-13`.

**Owner:** yungpl4to

## 2026-12-13 - Night Shift: the seven souls become the Lamplighter

**Decision:** He no longer climbs out of the well. After the full ritual the robes are empty, the seven rise, are dragged together, and form him. The tape now runs about 54 seconds.
- Order: they wake (heads hanging, twitching), one hard pull, a black mass, then legs, torso, arms, head last. Smoke falls in, he stands still, his head turns.
- One of the seven presses out of his chest, opens its mouth and is gone: "Let us out." The red pulse is the only colour on the tape.
- He keeps his own model (teeth, bandages, hat). The brief also asked for a faceless head, but not redesigning him came first.
- The roof beams are hidden in this part. Behind him they made a cross.

**Why:** He is not a demon in a body. He is made of the people the ritual took (K_Seven).

**Where:** `TapeSceneClient.TapeFormation` (timings at the top: `WAKE, DRAG, FORM, REVEAL`). `Story.TapeTV` `MAX_SECONDS` is 70. Version 646, backup `ServerStorage.Backup_TapeSouls_2026-12-13`. Test: dev menu, "Cassette + old TV".

**Owner:** yungpl4to

## 2026-12-13 - Night Shift: the merge is rebuilt with real bodies

**Decision:** Replaces the v646 merge above. The seven are now human bodies with skeletons, animated in Blender. The tape runs 70 seconds.
- Robes sink to the floor while the souls rise out of them. No cut.
- They are pulled together and climb each other: two are his legs, two his body, two his arms, the last is his head. Then black smoke, then the real Lamplighter (not redesigned).
- Three small faces push out of him, then a big one opens its mouth: "Let us out." About 9.5 seconds in total. The camera eases out after it.
- Under the gowns they wear wraps, so no one is ever bare (taste, and Roblox rules).

**Why:** The code-moved version looked fake, the merge was unclear, and there was not enough smoke or mood.

**Where:** `TapeSceneClient.TapeFormation` (timings at the top: `START, MERGE, REVEAL`), movement data in `TapeFormation.TapeSouls`, models `Story.TapeSoul` and `Story.TapeFace`. `MAX_SECONDS` is 85. Version 651, backup `ServerStorage.Backup_TapeMergeV646_2026-12-13`. Blender source: `projects/roblox/assets/souls/` (`animate.py -- bake` writes the movement, `pack_rbxm.py` packs it for upload). The script in Studio is the real one. Uploaded models: Veiled Figure 106987362312832, Pressed Face 72998896698209, TapeMergeInstall 112208756842497 (installer only, can be archived).

**Owner:** yungpl4to

## 2026-12-14 - Night Shift: the Lamplighter gets a new body

**Decision:** The new burnt, skeletal, faceless model replaces the old one everywhere. Same rig, animations, AI, attack and timings.
- Crawl: low on all fours, long arms, head down. Hands and feet stay put on the ground.
- Lantern: his fingers close round the handle. It hangs upright and swings a little.
- Feet: every foot rests on the real floor, on the road and in the shop. The standing foot stays where it landed.
- Tape: refitted to the new body. It runs 76.6 seconds. `MAX_SECONDS` (85) still covers it.

**Why:** The old coat hid his legs and the sliding. The new legs are bare, so every foot mistake shows.

**Where:** `ReplicatedStorage.ConductorRig`, `Lamplighter.ConductorBones` (`groundFeet`), `Lamplighter.CrawlGait`, `LamplighterLocomotion`, new `LamplighterLantern`, `TapeSceneClient.TapeFormation`. Versions 666 and 669. Backup `ServerStorage.Backup_LamplighterModel_2026-12-14`. Blender source: `projects/roblox/assets/lamplighter/v2/`.

**Owner:** yungpl4to

## 2026-12-14 - Night Shift: last scenes fitted to the new body

**Decision:** Three leftovers from the old body are fixed. No timing, AI or rules changed.
- Death scene: your cap is 60% of its old size and your name tag sits on his chest.
- Shop visit: he stoops under the ceiling with his feet on the floor. `REAL_SINK` in `Story.Deliveries` went from 2.4 to 0.
- Standing still: he works out his pose again when he has been moved more than 1 stud. Before, he kept the pose from where he first appeared.

**Why:** In the visit he was pushed 2.4 studs into the floor to hide that he didn't stoop.

**Where:** `ReplicatedStorage.DeathSceneOutside` (`CAP_SCALE`), `ServerScriptService.Story.Deliveries`, `LamplighterLocomotion`. Saved 2026-12-14.

**Owner:** yungpl4to

## 2026-12-14 - Night Shift: the antique lantern is in his hand

**Decision:** The new oil lantern replaces the old, darkened one. Rusty iron, wire cage, glass, small flame. Same light, grip and swing.

**Why:** The old lantern was only a stand-in until the upload was approved.

**Where:** `ReplicatedStorage.ConductorRig` (`LanternFrame`, `LanternGlass`, `LanternFlame`). Asset 74849788007365 with its textures, uploaded with yungpl4to's OK. Old parts are in `ServerStorage.Backup_LamplighterModel_2026-12-14.OldLantern`. Source: `projects/roblox/assets/lamplighter/v2/` (`lantern.py`, `export_lantern.py`).

**Owner:** yungpl4to

## 2026-12-14 - Night Shift: the cellar goes dark after the tape

**Decision:** When the tape ends, the cellar lamps flicker for 2.6 s and die. They stay dead for everyone until the shift ends. Players find the way out with the torch.
- Down there in the dark: three knocks on the wall behind you, then someone runs past behind your back. They take turns, 9-20 s apart. Only sound, no kill.
- The red indicators and the candles in the ritual room stay lit.
- The torch does not drain while the tape plays (a battery is 90 s, the tape 77 s).

**Why:** yungpl4to found the cellar dark in a playtest (most likely a blown fuse) and liked it. It also fits "Don't turn around."

**Where:** `Story.TapeTV` sets the Basement attribute `Dark`. `BasementClient` does the flicker and sounds (`STUTTER_SECONDS`, `SCARE_GAP`). `Systems.Flashlight` drain. Dev menu, CELLAR + KEY: "Cellar blackout", "Cellar lights back". Backup `ServerStorage.Backup_CellarBlackout_2026-12-14`.

**Owner:** yungpl4to


## 2026-12-14 - Night Shift: full sweep, and the Night 5 ending gets its screen

**Decision:** Fix what was broken, leave the AI and the design alone (place v680).
- **Night 5 ending:** the server part was finished, but the screen part and the map markers were missing. Players got 94 s of nothing, then a silent "Dawn". Built from `FinaleConfig`: at 5 AM the lamps die, he stands behind the counter and your view turns to him. Then the doors open: his lantern, the front door, and seven candles on the floor (True ending only). Black, the ending's lines, THE END.
- **Tape:** the server cut the tape off after 85 s. It is 77 s plus loading, so a slow phone could miss the end. Now 110 s.
- **Paid continue:** after START OVER, a player who had already paid on that night number could not continue again. Now a new run resets it.

**Why:** the ending is the payoff of the whole game and nobody could reach it properly.

**Tested:** Nights 1-5 with every dev button, no script errors. All three endings and the time-out ran to the end. **Not tested:** the ending on a phone (Studio froze), two players, sound by ear. (The tape and paid continue fixes were played and work, same evening.)

**New draft lines to approve:** "Five o'clock. He came for his answer." and "Take his lantern. Or find another way out." (`FinaleConfig.OpeningLine`, `ChoiceLine`).

**Where:** `StarterPlayerScripts.FinaleClient`, `NightShift_Map.04_Props.Finale.Anchor` (move the attachments to move him, the doors and the gather spots), `Story.TapeTV`, `Systems.DeathScene`. Dev menu: "Finale (Night 5, 4:59)", "Unlock True ending". Backup `ServerStorage.Backup_Sweep_2026-12-14`.

**Owner:** yungpl4to


## 2026-12-14 - Night Shift: finish Nights 1-3 first, Nights 4-5 on hold

**Decision:** No more work on Nights 4 and 5 for now. Nights 1-3 are mostly done but not finished, so they come first. What 4 and 5 become gets decided later. The Night 5 ending built today stays in the place as it is.

**Owner:** yungpl4to


## 2026-12-15 - Night Shift: Night 3 leads to the manager (ritual key + holy light)

**Decision (yungpl4to):** After "Hand me the cassette." the tree's Night 3 questions change to: how do I get the ritual key (a sacrifice: the manager), who comes tomorrow (the manager, shine the holy light on him), how do I quit. The ritual room stays locked on Night 3. A holy light is hidden in the cellar.

**My calls, easy to change:**
- The fuse and name questions come back on Night 4, so the name Ida Wren (needed for the True ending) is not lost.
- His key from the lone pine no longer opens the ritual room. It opens the chained cellar doors one night early, on Night 2.
- The tree menu shows tonight's questions first. The new ones were buried at 10 to 12.

**Envelopes (yungpl4to):** the Lamplighter leaves 4 on Night 3 instead of 2 (`Story.Deliveries`, PER_NIGHT), so one night can pay for the cassette and all three new questions. 14 in the whole story.

**Not built:** Night 4 (manager, sacrifice, ritual key, ritual room). Blueprint is in the Offering Questions doc.

**Tested:** menu before and after the cassette, hidden question refused by the server, lamp taken and saved after a rejoin, both locks, no script errors. **Not tested:** phone, two players, sound.

**Where:** `Story.QuestionBank` (Needs / GoneBy / LastNight), `Story.Offerings`, `Story.HolyLight`, `Systems.Basement`, `04_Props.HolyLight`. Dev menu: NIGHT 3 STORY. Backup `ServerStorage.Backup_Night3Blueprint_2026-12-15`.

**Owner:** yungpl4to


## 2026-12-15 - Night Shift: the tree only offers tonight's questions

**Decision (yungpl4to):** Unasked questions from earlier nights no longer show. Asked ones disappear. Replaces "unasked questions carry over" and, from the entry above, "fuse and name come back on Night 4" and "tonight's questions first".

**Why:** by Night 3 the list had up to 12 questions. Now the longest is 5.

**What it costs the player:** the True ending needs the name on Nights 2, 3 and 4 plus "How do we free you?" on Night 4, each on its own night. On Night 3 the name must be asked before the cassette. "How do I go down?" (the dance and his key) is Night 2 only.

**Where:** `QuestionBank.open`, `Story.Offerings`. Place v694. Backup `ServerStorage.Backup_TonightOnly_2026-12-15`.

**Owner:** yungpl4to


## 2026-12-15 - Night Shift: Nights 1-3 played branch by branch, two fixes

**Fixed:**
- 5 AM now waits for the cassette to end. Before, the manager talked over the tape and the death screen opened on top of it. Where: `shiftclock`.
- The tree takes the envelope from your other hotbar slot. Before, a second question was refused while you still carried an envelope. Where: `Story.Offerings`.

**Tested:** every branch up to the TV, with dev buttons to skip waiting. No script errors. **Not tested:** phone, two players, sound, one full run at normal speed.

**Open:** surviving Night 3 still starts the old Night 4, which is on hold.

**Where:** place v695. Backup `ServerStorage.Backup_Playthrough_2026-12-15`.

**Owner:** yungpl4to


## 2026-12-15 - Night Shift: one wallet

**Decision (yungpl4to):** you serve, you earn, envelopes cut from it directly. Replaces "envelopes are paid from tonight's sales".

**How it works now:**
- Serving adds to your cash. An envelope takes $20 from it. Cash carries over between nights and START OVER.
- Spending everything is safe. The manager only comes if nobody was served that night.

**Why:** the game checked two numbers but showed one, so a player with $1,600 could be refused a $20 envelope.

**What it changes:** leftover money from one night helps the next. After START OVER a player can afford every envelope sooner.

**Where:** `Systems.Economy`, `Story.Envelopes`, `Systems.ManagerAudit` (comment). Dev menu: "Nobody served tonight", "Wallet to $0". Backup `ServerStorage.Backup_OneWallet_2026-12-15`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: Night 1 pays about $70, the Lamplighter tops you up to 3

**Decision (yungpl4to):**
- Night 1 gets more shoppers so it pays about $70: 5 shoppers, up to 5 items each (was 4 and 4). Simulated: $72 with fast service, $52 slow. 3 envelopes cost $60.
- He only brings what you're missing to have 3 unused envelopes. Used 1, he brings 1. Used 3, he brings 3. Used none, he visits but leaves nothing. Once per night, per player. Replaces the fixed 2 / 4 / 2 / 3.

**What it changes:** on Night 3 he brings 3 at most. The cassette plus its three questions needs 4, so the player must save one from Night 2.

**Where:** `Systems.NightPlan`, `Story.Envelopes` (topUp), `Story.Deliveries`, `Story.StoryState`. Dev menu: "Use 1 envelope". Backup `ServerStorage.Backup_TopUpThree_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: Night 3 tops you up to 4

**Decision (yungpl4to):** on Night 3 the Lamplighter brings enough to make 4 unused envelopes, not 3. Other nights stay at 3. Replaces "must save one from Night 2" in the entry above.

**Why:** the cassette plus its three questions needs 4 envelopes ($80).

**Where:** `Story.Envelopes` (KEEP per night), `Story.Deliveries`. Backup `ServerStorage.Backup_NightThreeFour_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: Nights 1 and 2 are shorter

**Decision (yungpl4to):** Night 1 lasts 6 real minutes, Night 2 lasts 7.5. Nights 3 to 5 stay at 9. The shift is still 11 PM to 5 AM, the clock just runs faster.

**What moved with it:**
- Night 1: 5 shoppers between about 0:30 and 4:05, the car around 2:15.
- Night 2: 6 shoppers between about 0:30 and 5:40, cars around 1:40 and 5:20.
- The generator burns the same fuel per game hour, so a night needs the same cans.

**Tested:** one full Night 1 and one full Night 2 at real speed with a scripted cashier. 360 s and 455 s. Every shopper and car was served before 5 AM. Night 1 paid $59, Night 2 $76.

**Where:** `Systems.NightPlan` (MinuteSeconds per night), `shiftclock`, `Systems.Generator`, `CCTVClient`. Backup `ServerStorage.Backup_ShorterNights_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: one fuel can, filled at a tap

**Decision (yungpl4to):** fuel was free and unlimited (three cans in the back room that never ran out). Now there is one can in the whole station, under a tap in the generator shed. All other cans are gone.

**How it works:** open the tap, the can fills in 8 seconds, take it, pour it in the generator (+50%), put the empty can back under the tap. It works in a blackout. The can can't be thrown away. If the holder dies, leaves or swaps it away, it goes back under the tap. Every night starts with it empty.

**Open:** the tank behind the tap never runs dry. The cost is the time and the trip.

**Where:** `Systems.FuelTap` (new), model `GeneratorShed.FuelTap`, `Systems.Carry` (EmptyCan), `Systems.Generator`, `Systems.Interactions`, `HotbarClient`. Dev menu: "Generator almost low", "Fill the can now". Backup `ServerStorage.Backup_FuelTap_2026-12-16` (old cans and rack included).

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: nozzle on a hose fills the can

**Decision (yungpl4to):** fix the filling animation. A nozzle on a hose goes into the can's opening, with no yellow beam.

**What changed:** the nozzle hangs on a hook, swings to the can, slides into the neck, stays there for 8 seconds, then goes back. The player's free hand holds it. The fuel is a thin dull stream, seen through the can's window. The can was turned around so the player can see its opening. Filling now takes about 10 seconds in total (8 of fuel, the rest is the nozzle moving). The tap's rules did not change.

**Tested:** first person in Studio, full loop (fill, take, pour, put back), walking away mid-fill, flashlight in the other hand. No script errors. Not tested: phone, two players, sound.

**Where:** model `GeneratorShed.FuelTap` (`Nozzle`, `Hose`), `Systems.FuelTap` (state and sound), `FuelTapClient` (new, the motion), `ViewmodelAnimator` (hand on the grip). Saved as v712. Backup `ServerStorage.Backup_Nozzle_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: first-person hands fixed

**Decision (yungpl4to):** the first-person hands felt broken when they moved. Fix them.

**What was wrong:**
- Reaching sent the hand up and outward, like a wave, instead of to the thing being used.
- Taking the flashlight made the left arm shoot up, because the script picked the hand again halfway.
- The walking bob had a sharp corner at every step, so the hands jerked.
- Standing still, the hand drifted more than it did while walking.
- The hands were glued to the view when turning.

**Now:** the hand goes forward to the middle of the view. The hand that starts a reach finishes it. The bob is smooth and grows when sprinting. Breathing is small. Hands trail slightly when you turn. With both hands full, neither waves. At the fuel tap the right hand puts the flashlight away and holds the nozzle.

**Tested:** Studio video and measurements: idle, walk, sprint, turn, drawer, flashlight, tap with and without the flashlight, can. No script errors. Not tested: phone, crouch.

**Open:** hands can still sink into a wall or desk when you stand right against it.

**Where:** `ViewmodelAnimator` only. Saved as v716. Backup `ServerStorage.Backup_Hands_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: hands stay out of walls, new idle hand

**Decision (yungpl4to):** stop the hands sinking into walls and desks, and fix the idle hand (it looked like a stiff claw).

**Walls:** the arms and held items are drawn at 0.3 size, closer to the eye. They look the same on screen but end about 0.6 studs away, so a wall can't cut into them. Legs keep their real size. At 0.2 the camera cut the sleeve, so don't go smaller.

**Idle hand:** the back of the glove faces the player, thumb on top, fingers relaxed and pointing away, a bit lower on screen. Reach and grab use the same hand angle.

**Tested:** Studio: against the shed wall, idle, fuel tap. Can, flashlight and drawer were checked on the builds just before the final size. No script errors. Not tested: phone, crouch, other carried items.

**Where:** `ViewmodelAnimator` only. Saved as v718. Backup `ServerStorage.Backup_HandsClip_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: no hand on the fuel nozzle

**Decision (yungpl4to):** the hands don't need to move for the fuel tap. Do it like the generator refuel, where the can pours by itself.

**Now:** hold "Open tap" and the nozzle does it all alone. The arm doesn't reach and the flashlight stays in hand. Taking the can and putting it back keep the normal reach. This replaces "the player's free hand holds it" from the earlier nozzle and hands entries.

**Tested:** Studio: fill, take, pour, put back, and a fill with the flashlight out. No script errors.

**Where:** `ViewmodelAnimator` (hand-on-nozzle code removed), `FuelTapClient`, `Systems.FuelTap` (prompt attribute `NoHand`). Saved as v719. Backup `ServerStorage.Backup_TapNoHand_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: hotbar put away, shoppers off the shelves

**Decision (yungpl4to):** fix hotbar equip and unequip, and the shopper standing on a shelf.

**Hotbar:** pressing the slot you hold (1 / 2, tap, d-pad) puts the item away. Same slot again takes it out. The arm lowers with the item and comes up with the next one. `ActiveSlot` = 0 means put away. The tree still finds an envelope that is put away, and the can can still go back under the tap.

**Shoppers:** the spot at the counter (x 14.3) was inside the ledge, so no path reached it. They walked straight into the shelves and climbed them, because the boards work as a ladder. The spot is now x 13.6, and shoppers can't climb.

**Tested:** Studio: all key presses, fast presses, tree, tap, two shoppers at the counter, routes from every aisle. No script errors. Not tested: tapping on a phone, mouse wheel, controller, two players.

**Open:** players can climb the shelves too. Not changed.

**Where:** `Systems.Carry`, `HotbarClient`, `ViewmodelAnimator`, `Systems.Customers`. Saved as v723. Backup `ServerStorage.Backup_Hotbar_2026-12-16`.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: players can't climb the shelves

**Decision (yungpl4to):** stop players climbing the store shelves. There is no ladder in the game, so climbing is off everywhere. If a ladder is ever added, remove the script.

**Tested:** Studio: walked into all three shelves and tried jumping, no climbing. Not tested: phone, two players.

**Open:** the candy pegboard side of the third shelf has no solid front. You can step onto its low base, through the bags. Not changed.

**Where:** new script `StarterCharacterScripts.NoClimb`. Saved as v727. To undo, delete the script.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: the candy rack is solid

**Decision (yungpl4to):** players can't step into the hanging candy on the third shelf. One invisible wall at the front of the rack. It only blocks bodies, not sight lines or clicks.

**Tested:** Studio: walked into it in three places, 22 shopper routes to and from the rack, a dummy walking rack to counter. No script errors. Not tested: phone, two players.

**Where:** `PinewoodMart.Shelves.CandyRackWall`. Saved as v728. To undo, delete the part. Closes the open point from the climbing entry.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: the cashier booth vanished, rebuilt

**What happened:** `PinewoodStation.Booth` was gone from the place itself, in the editor too. Who or what removed it is not confirmed. Another editor was in the place. The booth's build script deletes the booth first and then rebuilds it, so an interrupted run could do this.

**Fix:** rebuilt with `ServerStorage.StationRebuild.CashierCounterBuilder`, which includes today's glass and steel door. Hand edits made to the booth outside that script would be lost.

**Tested:** Studio: booth loads, steel door opens, a shopper reached the counter, one full sale ($4 + $2 tip). No script errors. Not tested: phone, two players.

**If it happens again:** Edit mode, command bar: `print(require(game.ServerStorage.StationRebuild.CashierCounterBuilder).build())`

**Where:** saved as v731.

**Owner:** yungpl4to


## 2026-12-16 - Night Shift: left hand grips, hands further apart

**Decision (yungpl4to):** fix the left hand, and move the hands apart because they were too close together. Check phone and laptop.

**Left hand:** the can hangs from its handle, thumb in front, label showing. The letter sits between thumb and fingers, facing the player, with its wax seal and writing. Before, the wrist was twisted and the items cut through or floated beside the hand.

**Spacing:** hands rest at about 21% and 78% of the screen width on every screen shape. Before: about 30% and 65%. One number controls it: `HAND_AT` (0.56; higher = further apart). No published numbers were found for other horror games, so this is our own choice.

**Tested:** Studio: laptop 1366x768, simulated iPhone 17 Pro and iPad, drawer, flashlight, switching items, against a wall. No script errors. Not tested: a real phone, crouch, two players.

**Where:** `ViewmodelAnimator` only. Saved as v732. Backup `ServerStorage.Backup_LeftHand_2026-12-16`.

**Owner:** yungpl4to

## 2026-12-16: Night Shift, new first-person hands and grip system

**Decision (yungpl4to):** suitcase carry for the can, new flashlight hold, slimmer arms, smoother hands, everything lower on screen. Upload of the hand model approved.

**What:** new gloves with finger bones and cuffs, slim sleeves (asset 73707160762916). One grip per kind of object in `ReplicatedStorage.HandGrips`: can, flashlight, letter, nozzle, relaxed. Each object has a `HandGrip` attachment. A new object needs that attachment and one entry.

**Tested:** Studio on PC: can, flashlight, letter, walking, looking down, switching and putting away, reaching and taking the can, refueling, against a wall, crouching. Simulated iPhone 17 Pro, Galaxy A06 and iPad: hands and items fit. No errors from the hand scripts. Not tested: a real phone, two players. Known: the movement stick sits over the left arm on touch screens.

**Fuel tap:** stays hands-free (yungpl4to, 2026-12-17). The nozzle grip stays in `HandGrips`, unused.

**Where:** `ViewmodelAnimator`, `HandGrips`, `FlashlightModel`, `ReplicatedStorage.Viewmodel`. Backups in ServerStorage: `Backup_Viewmodel_20261216`, `Backup_ViewmodelAnimator_20261216b`.

**Owner:** yungpl4to

## 2026-12-17: Night Shift, movement stick moved off the left arm

**Decision (yungpl4to):** the phone movement stick sat on top of the left arm and the held item. Move it.

**What:** Roblox's movement stick shows a resting ring in the bottom-left corner until the first touch. That ring now rests at half the screen height, clear of the arm. Touching anywhere on the left side still works, and the stick still appears under the thumb. After the first touch Roblox hides the ring, as before.

**Tested:** simulated iPhone 17 Pro, Galaxy A06 and iPad: ring clear of the arm on all three. A drag at the bottom-left moved the player. No errors. Not tested: a real phone, turning the phone to portrait.

**Where:** `StarterPlayerScripts.TouchLayout` (new `liftStick` block). Backup `ServerStorage.Backup_TouchLayout_20261217`. Saved as v739.

**Owner:** yungpl4to

## 2026-12-17: Night Shift, map shrunk to a circle, edge deaths, first optimization pass

**Decision (yungpl4to):** the playable map is a 115-stud circle around the station (shop, garage, shed, offering tree, the road in front). Cars appear and vanish in the mist. Past the road line, the Lamplighter comes and kills you. Backups kept until the new map is confirmed working.

**Edge (new `Systems.EdgeWatch` + `EdgeMistClient`):**
- Forest: past 115 studs, mist closes over the screen. At 137 studs you die: black, his face at your counter, CONTINUE or START OVER.
- Road: past |x| 100, he crawls out of the mist down the road and gets you in about 3 seconds. Every night, torch or not. Uses his own body and crawl (BorrowBody, like RoadWatch). His AI is not changed. If his body is busy, the mist kills you instead.
- Between nights nobody dies: at full mist you are walked back to the edge.
- Dev menu: MAP EDGE > Forest mist, Road line.

**Cars:** `CarSpawner.isHidden` counts anything more than 150 studs from every player as hidden (`BorderConfig.Occlusion.MistDistance`). Traffic still starts 330 studs out, with no tunnels.

**Cut (moved to `ServerStorage.Backup_MapOutsideCircle_20261217`, players never download it):** the old world border (tunnels, mountains, ring wall, funnel: 2,543 instances), 531 trees and bushes beyond 170 studs (1,063 parts), 139 roadside pieces beyond |x| 170. Road surface and shoulders stay: walk-in shoppers need ground.

**Settings:** StreamingTargetRadius 1024 → 320 (old value saved on the backup folder). CastShadow off on 574 parts smaller than 1 stud (tagged `ShadowOffTiny`).

**Result:** each player loads 9,752 parts instead of 12,973 (−25%). No errors. Forest and road look the same from inside the circle.

**Found:** the old drain kill (`DeathScene.play(..., false)`) fails with the current rig. Nothing in the game calls it now. `ConductorPeripheral` hides him unless his Behavior is a chase state: RoadWatch's own road chase may have the same problem (not checked, not changed).

**Not tested:** a real phone, two players, the FPS on a phone (Studio's FPS on this PC is limited by Studio itself).

**Where:** `Systems.EdgeWatch`, `EdgeMistClient`, `WorldBorder.CarSpawner`, `WorldBorder.BorderConfig`, `WorldBorder.BorderRuntime`, `Systems.DevTools`, `DevToolsClient`. Script backups: `ServerStorage.Backup_Edge_20261217`. Saved as v742.

**Owner:** yungpl4to

## 2026-12-17: Night Shift, optimization pass 2 (cars, rain, candles, basement lights)

**Decision (yungpl4to):** "Do the next pass". Measured with the Script Profiler first, then fixed only the measured hotspots.

**Cars (biggest win):** every car was 75-1,500 anchored parts moved one by one each frame, so the server sent every part's position to every player. New `Systems.CarRig` welds the body to `ChassisRoot` (root stays anchored, car is still anchored). ShopCars, FuelCustomers and Manager keep the wheels as separate parts so they still spin. TrafficManager welds the wheels too (they never spun).
- Client download during a shift: about 170 kbps → 0-10 kbps.
- Server script time: about 33 → 13 ms per second. `PivotTo`: 22 → 3.7.
- Checked: a traffic car drove 102 studs and a fuel car 45 studs with zero body or wheel drift on the client.

**Client loops:**
- `WeatherClient`: roof raycasts for the rain sheets now rerun only after you move a stud (was 10 raycasts every 0.05 s). The rain loop dropped out of the top list (was 8.3 ms/s).
- `CandleFlicker`: 30 updates a second, skipped past 90 studs.
- `BasementClient`: basement lights update 2 times a second while you're upstairs; glow material only written when it changes.

**Checked, left alone:** no loose physics parts awake. 166 MB textures across 181 images, mostly NPC and driver models (other dev) and the hand items. Roblox lowers texture quality on weak phones itself.

**Not done (bigger jobs, need a yes):** intro and menu sets stay loaded on every player (Persistent, about 2,250 instances). The basement is 1,799 plain parts. 25 shadow-casting lights.

**Backups:** `ServerStorage.Backup_Perf_20261217` (WeatherClient, CandleFlicker, BasementClient, ShopCars, FuelCustomers, Manager, TrafficManager). Saved as v744.

**Not tested:** a real phone, two players, the Manager's car at the end of a night (same weld, same code path as the shop cars).

**Owner:** yungpl4to

## 2026-12-17: Night Shift, YOU DIED buttons fit their frames

**Problem (yungpl4to, phone test):** "CONTINUE • already paid" ran past its frame, and the small lines sat on the bottom border. Cause: a UIPadding inside each button squeezed the frame art and the text into the same space.

**Fix (`DeathChoiceClient`, layout only):** each button has two labels, `Main` and `Note`, both shrinking to fit inside the border. CONTINUE is 580x112 and START OVER is 520x104. The timer bar moved down to match. "(keep your cash)" became "keep your cash". Callbacks, remotes and attributes are unchanged.

**Tested:** PC, Galaxy A06 and iPhone 17 Pro in the simulator. No console errors. Backup: `ServerStorage.Backup_DeathChoice_20261217`. Saved as v745 (not published).

**Owner:** yungpl4to

## 2026-12-17: Night Shift, shadow-casting lights 25 → 16

**Decision (yungpl4to):** "Next bigger job". Shadow-casting lights cost frame time every frame on mid-range devices, so they went first.

**Cut (Shadows off, light itself unchanged, tagged `ShadowOffPerf`):**
- 4 of the 6 canopy lights. Fixtures 5 and 6 in the middle still cast shadows over the pumps.
- 2 of the 4 shop ceiling panels. The two brighter ones keep theirs.
- 2 of the 3 basement tubes in a row. The middle one keeps its shadows.
- The back door spotlight, which overlaps the back room bulb.

**Tested:** before and after screenshots of the forecourt, the shop aisle and the basement in one Play session. They look the same; the only change is a slightly lighter top on one shelf. No script turns these shadows back on.

**Undo:** set `Shadows = true` on every light with the `ShadowOffPerf` attribute.

**Still open:** the intro and menu sets stay loaded (Persistent, about 2,250 instances). The basement is 1,799 plain parts. Saved as v746.

**Owner:** yungpl4to

## 2026-12-17: Night Shift, basement parts 1,799 → 731

**Decision (yungpl4to):** "Basement parts".

**Done:**
- Merged decorative, non-solid parts into unions (`GeometryService:UnionAsync`), grouped by parent, material, color and transparency so nothing changes shade.
- Ritual chamber: 871 parts became 20 unions (sigil strokes, marks, chain links, bones, wax).
- Main, Wear, Storage, Utility and Maintenance: 246 parts became 29 unions.
- Never merged: candle flames, anything with a light, tag, attribute or child, the trapdoor, stairs, TapeTV, secret door, release tool, fuses and fuse box, fault lamp, padlocks, documents and photo.
- Each union has a `MergedFrom` attribute (how many parts). The originals are in `ServerStorage.Backup_Basement_20261217`.

**Tested:**
- Before and after screenshots of the ritual chamber (2 angles) and the main room look the same.
- Every scripted piece is still found where its script looks.
- 23 BasementLight lights are still tagged. No console errors.
- Each player now loads 8,683 parts (was 9,752).

**Not tested:** the full Night 3 ritual and fuse puzzle run start to end. Saved as v747.

**Flag for yungpl4to:** the ritual chamber shows inverted pentagrams, a ram skull centrepiece and red drips on the walls. That's close to the "no real religious symbols, no blood" rule, and Roblox moderation may flag it. Not changed: it's a design call.

**Owner:** yungpl4to

## 2026-12-18: Night Shift, ritual chamber symbols kept for now

**Decision (yungpl4to):** "Keep them for now". The inverted pentagrams, ram skull and red drips stay in the ritual chamber. If moderation flags the place, swap them for original symbols first.

**Owner:** yungpl4to

## 2026-12-18 — Forest trees always loaded (mobile)
- iPhone 12 showed trees as flat jagged cutouts. Cause: low phone memory shrinks the streaming radius toward 64 studs, and streamed-out trees draw as crude StreamingMesh stand-ins.
- Fix: all 652 ForestTree models set to ModelStreamingMode = Persistent. One shared 1,494-tri mesh, so memory cost is small. Verified in Studio at radius 64: real trees all the way out.
- Not chosen: SLIM (beta, needs user to enable). Revisit if join time or phone memory becomes a problem.

## 2026-12-18 — Moon shadows off (phone performance)
- iPhone 12 felt choppy. SceneAnalysis in a rainy Night 1: shadows were 60-95% of all triangles at every spot.
- The moon's shadow re-renders every frame and was invisible at night (before/after screenshots at the counter and pumps matched).
- Fix: LightingConfig GlobalShadows = false. Lamp shadows kept (they stop light leaking through walls and carry the mood).
- Triangles before -> after: counter 1.47M -> 0.36M, pumps 1.90M -> 0.19M, forest 0.92M -> 0.07M, aisle 0.48M -> 0.09M, store front 0.59M -> 0.18M.
- Left: draw calls 590-870 inside the store (signs/labels + lamp shadows). Next lever if the phone still stutters.
- Backup: ServerStorage.Backup_Perf_20261218.LightingConfig.

## 2026-12-18 — Objective box + mouse arrow (UX)
- Manager objective moved from 27% to 14% down the screen (was covering interaction prompts) and lost its "[E]" (read as "E does this" next to the door prompt). ManagerClient.
- PC mouse arrow no longer shows in first person: FirstPersonLock hides it while the mouse is locked to the centre and gives it back to any screen that frees the mouse (dev menu verified; YOU DIED / note / offering use the same path).
- Backups: ServerStorage.Backup_Perf_20261218.

## 2026-12-18 — Empty right hand hidden (idle)
- The empty right hand idled in the corner and read as a stiff claw (3rd attempt at the pose). Fix: the right arm now works like the left one already did. Empty = lowered out of view and hidden. It comes up to reach for a prompt or to hold something (flashlight, items).
- The other arm no longer rises into a "Support" pose while one hand reaches.
- Tested in Studio: idle shows no hand; door (E) shows the hand for ~0.9 s then hides; flashlight held in the right hand as before. Not tested: phone, carrying the can and the letter at once.
- Where: ViewmodelAnimator only. Saved as v754. Backup ServerStorage.Backup_Perf_20261218.ViewmodelAnimator.

## 2026-12-18 — Register works along the whole counter
- The till only worked inside a 7-stud box at the scanner. A step to the side: no till screen, no reason given (found in the Nights 1-3 playtest).
- CashierSpot (shared by Systems.Checkout.Register and POSClient): SIDE 3.5 -> 7 studs either side of the scanner (covers drop spots to bag spots), REACH_X 4.5 -> 6.8 (full depth of the cashier zone), FACING 0.35 -> 0.15.
- Kept: you must stand up, so crouching / hiding still can't ring up (the 2026-12-12 rule).
- Tested: real sale from the old failing spot (+$11). Bag end and back wall pass; crouched and the far end of the zone fail as intended.
- Saved as v755. Backup ServerStorage.Backup_Perf_20261218.CashierSpot.

## 2026-12-18 - Manager welcome is now a skippable first-person cutscene
- Chose "stand and show": he stays by the front door and the camera looks at the counter, pump 1 and the generator (inside the shed, behind one short dip to black). The walking tour took 90+ s and waited on the player.
- "Check generator" and the "Take" press happen on their own in the cutscene. The rules card opens at the end, like skipping did before.
- Every line, its wording and order are unchanged (same Config.Lines / Stops / Handover). Each shot starts when the server starts its line (player attribute ManagerShot), never on a timer.
- Full run is about 52 s. Skip = the existing hold button (tap on phones) or hold X / Space. Skip runs the existing finish(): note given, manager and car gone, ManagerDone set.
- New: StarterPlayerScripts.ManagerCinematic (camera, only bound per frame while the scene runs). Changed: ManagerConfig (Cinematic block + shot per stop), Systems.Manager (cinematicWelcome, ManagerTalkNow), ManagerClient (Space + bigger skip button), DevTools "Manager talk now (Night 1)".
- Rollback: set Config.Cinematic = nil to get the walking tour back. Backups in ServerStorage.Backup_Cinematic_20261218.
- Tested in Studio: full run, skip mid-glide, skip mid-fade, movement locked during and restored after. Not tested on a real phone. Saved as v757.

## 2026-12-18 - Manager cutscene: closer counter shot, new counter line, HUD-style subtitles
- Counter shot now glides through the front door right up to the cashier window (was: stopped just inside the door). It leaves by a short dip to black, because the straight line back to the pump shot crosses the glass and the manager.
- Counter line is now "This is the counter. Earn good." (yungpl4to's wording). The "knocks from underneath" warning is no longer spoken; it stays as rule 2 on the rules note.
- Subtitles use the HUD's worn card and typewriter font, his name in red, typed out as he talks. Was plain white on black.
- Tested in Studio by feeding the real shots and lines by hand in a Night 2 session, to avoid overwriting the Night 2 save. Not yet run from the Talk prompt in a NEW GAME, and not on a phone.
- Saved as v758. Backups in ServerStorage.Backup_CinematicV2_20261218.

## 2026-12-18 - Manager's exit is part of the cutscene; white circle on fuel tanks
- After his last line you watch him walk off, then a shot across the car: he opens the door (cabin light comes on), ducks in and drives out. Last shot is the car leaving up the road from your own eyes, then control returns. Scene is about 68 s (was 52).
- Getting in uses Roblox's R15 sit plus a short move into the seat, seen over the roof so the car hides his legs. The car door itself does not swing open (the model has no separate door).
- The rules card now opens after he has driven off, not over his last line.
- Fixed on the way: the car model's built-in driver figure sat in the parked car while the manager was talking to you. It is hidden until he is in. His old exit path also ran through the player's cutscene spot.
- New StarterPlayerScripts.FuelCapGlow: a pulsing white circle and soft light on a customer car's fuel tank while it waits (45 studs, shows through the car). Within 7 studs the normal Hold circle takes over. Removed when the car is filled or leaves.
- Tested in Studio: full scene from NEW GAME, skip while he gets in, real fill (+$15). Night 2 test save kept. Not tested on a phone.
- Saved as v760. Backups in ServerStorage.Backup_ManagerExit_20261218.

## 2026-12-18 - Manager cutscene shortened to about 44 s (was 68 s)
- Every line kept, same words and order. Cut: long holds after each line, his turns while he is out of frame, the tie fiddle before the rules, and the middle of the walk to the car (hidden by the dip to black).
- Line lengths are now per line in ManagerConfig (Config.Lines, Config.Stops seconds, Cinematic.BeforeSeconds / AfterSeconds).
- Timed in a NEW GAME run in Studio: 43.6 s. Skip was not re-run after the trim (same cancel code as the v760 test).
- Saved as v761. Backups in ServerStorage.Backup_ManagerShorter_20261218.

## 2026-12-18 - Conveyor checkout and first-person cashier hands
- New counter Booth.CheckoutLane: belt, red scanner, monitor, receipt printer, card terminal, cash drawer, bagging area. One collision part, nothing uses physics.
- Each press carries one product: reach, grab, scan (red flash, beep, total), into a paper bag. About 1.4 s each. Then the hand taps the terminal (card) or pulls the drawer (cash), the receipt prints the real products, and the customer carries the bag out.
- Same as before: customers, queue, product picks, prices, card/cash odds, fast bonus rule, lost sales.
- The free hand does the work (right first, left if the torch is in the right). Both full: the product slides over by itself. Early presses: one is remembered, hands never overlap.
- The on-screen panel is now the small total + button card on every screen, not only phones. The monitor lists the items.
- Code: ReplicatedStorage.CashierTiming (all timings), CashierHands, HandWork, HandGrips (till grips), Systems.Checkout.Register, Systems.Customers, ViewmodelAnimator. Dev menu: "Till test (6 items)".
- Tested in Studio: real customer by card, 6-item test sales by card and cash, mashing the button (paid once), walking off mid-scan, customer gone mid-scan, torch in hand and away. Not tested: phone, sound by ear, both hands full, a live envelope delivery over the new counter (only checked that nothing blocks the slot).
- Do not run ServerStorage.StationRebuild.CashierCounterBuilder again: it rebuilds the OLD counter.
- Saved as v765. Old counter and scripts in ServerStorage.Backup_Checkout_20261218.

## 2026-12-18 - Cashier grab redone: the hand leads, the arm follows
- Why: the hand reached palm up and tipped bottles sideways. The old code swung the whole arm as one stiff piece, so the hand's angle was whatever the arm gave it.
- Now each step says which way the fingers and thumb point, and the wrist, forearm and elbow follow (HandGrips.turn / HandGrips.reach).
- Bottles and cans: from the side, thumb in front, fingers behind, kept upright. Bags and flat packs: palm down from above, fingers on top, thumb under the edge. Card: finger on the green key. Cash: fingers over the drawer handle.
- A product keeps its angle in the hand from the moment the fingers close. One product takes about 1.7 s (was 1.4). Timings in ReplicatedStorage.CashierTiming, poses in ReplicatedStorage.HandGrips (HandGrips.till).
- Tested in Studio: bags with the right hand, a bottle with the left, 6-item sales by card and cash, walking off mid-carry. Not tested: phone, both hands full.
- Saved as v772. Backup in ServerStorage.Backup_CashierGrab_20261218.

## 2026-12-18 - Garage removed, shop extended toward the parking lot
- **Decision (yungpl4to):** remove the garage and make the station bigger, growing on the parking side. The garage side was out because the cashier booth stands between the shop and the garage.
- The shop is 21.4 studs longer (6 floor tiles): 51 to 73. Five shelf rows instead of three, 750 products on sale instead of 522. New row 1 = candy and home, row 2 = jerky and puffs. Signs now read 1 to 5 from the coffee end.
- The coffee counter (with its envelope drawer), CCTV models 04 and 07 and the west wall moved to the new end. New front window, ceiling lights and one emergency light. Three trees removed where the new roof is.
- The shop's size is written by hand in these scripts, so any future resize must change them all: Lamplighter (box + corner points), ScareDirector (box, corners, window panes), ScarePresentation (window bang start), Deliveries, StoryBeatClient, WeatherConfig, Catalog (shelf rows). Also the ShopInterior light zone.
- WeatherClient: rain on glass now picks the pane's face by its thin side, because the shop is no longer centred on the door.
- **Tested in Studio:** two shoppers using only the new shelves (first one at the till 27 s after appearing), coffee drawer, window bang at the new window, no gaps in walls or floor, light zone, his route code on 462 routes (none stuck; he still clips the back corners by about a quarter stud, as before). Cost of the new stock: +20 draw calls from the counter, about +50 at worst.
- **Not tested:** phone, a live Lamplighter chase around the new end, a full night's earnings.
- Saved as v777. Backup: ServerStorage.Backup_ShopExtension_20261218 (garage, old shell, trees, old scripts).

## 2026-12-18 - Shop made deeper at the back, and a wider counter aisle
- **Decision (yungpl4to):** extend the shop a little at the back too, then widen the counter aisle because it felt cramped.
- Back wall moved 7.1 studs (2 floor tiles) toward the shed, with the back door, drinks fridge, notice board, camera 03 and dumpster. Shelf rows are 7.1 studs longer. 980 products on sale instead of 750.
- Shelf rows moved west in steps (3, 2.25, 1.5, 0.75, 0 studs). The counter aisle went from 5 to 8 studs. The other aisles are about 7. The front door now looks straight down an aisle.
- The player spawn pad showed as a see-through box in the counter aisle. Now invisible and not solid.
- Scripts with shop numbers changed: Lamplighter, ScareDirector, Deliveries, StoryBeatClient, WeatherConfig, ShopAmbience, ManagerConfig (walk route), Catalog (row positions), AutoDoors.
- **Tested in Studio:** shoppers on the new row ends and the moved fridge, back door, player walking past a shopper in the counter aisle area, paths to both sides of the rows, manager route clear (checked before the rows moved; his leg was then shifted 1.5 studs to stay centred). New stock adds about 20 draw calls at most.
- **Trade-off:** shoppers walk about 8 s longer each on average (13 s to 21 s, estimated). Only 2 can be inside at once, so this may lower a night's earnings. Picking the far shelf first would win back about 3 s. Not done yet.
- **Not tested:** phone, a live Lamplighter chase around the new back wall, a full night's earnings, sound.
- Saved as v781. Backup: ServerStorage.Backup_ShopDeeper_20261218.

## 2026-12-18 - Green bunker door closes off the booth hallway
- **Decision (yungpl4to):** replace the EMPLOYEES ONLY booth door with a Cold War bunker door (from a photo), placed across the hallway entrance. The old doorway stays as an open gap into the booth.
- New: Booth.BunkerWall (wall, frame, pipes, sign, yellow cage lamp) and a new Booth.BoothDoor_Leaf. The red wheel turns while the door swings (BunkerDoorClient, looks only). It swings in 0.9 s (SwingSeconds attribute, read by Systems.Doors).
- Deliveries: the Lamplighter's counter check now goes through the new doorway. BoothDoorSensor: customers no longer open the door, because they walk out right beside it.
- Fixed an older bug: the hallway's hanging lamp stayed lit in a power cut.
- **Tested in Studio:** closed door blocks the player, prompt opens it, walk through to the counter, auto-close after 7 s, cage lamp goes out with the power, a stand-in walked the Lamplighter's path at his real speed without touching the door.
- **Not tested:** a real E key press (the test tool's keys never reached the game), a real Lamplighter counter check, the hanging lamp fix in a power cut, phone. No door sound added.
- Saved as v784. Backup: ServerStorage.Backup_BoothDoor_20261218.

## 2026-12-19 - Wall between the booth and its hallway removed
- **Decision (yungpl4to):** take out the wall beside the old door gap, so the hallway and the cashier booth are one room behind the bunker door.
- Removed the wall, the old door frame and threshold. A 2.4 stud piece stays behind the clock, because it closes the booth off from the shop. The clock moved 0.4 studs. The DO NOT SERVE poster moved to the end wall.
- **Checked in Studio (not in Play):** no new openings to the shop (sight lines out only cross the customer window), and the Lamplighter's counter check path is clear.
- **Open:** wall colour. Suggested two-tone bunker green for everything behind the door, with the shop left as it is. Previewed, not applied.
- Saved as v786. Backup: ServerStorage.Backup_BoothWall_20261219.

## 2026-12-19 - Booth walls painted bunker green
- **Decision (yungpl4to):** two-tone green for everything behind the bunker door (upper 82,116,88; lower 50,74,58). The shop side stays grey, so green means your shelter.
- Done with thin panels on the inside only (Booth.BunkerPaint, 10 panels with rust streaks and chipped paint). Delete that folder to undo it. The two older lower strips (Booth.Walls.Paint) were recoloured and keep their old colour in the OldColor attribute.
- **Tested in Play:** in through the bunker door and straight to the counter where the wall was. The paint costs about 20 to 40 draw calls and under 1 ms per frame.
- **Not tested:** phone.
- Saved as v787.

## 2026-12-19 - Shed, cellar and basement moved back 7 studs
- **Decision (yungpl4to):** the yard behind the deeper shop was too tight and the ground didn't match, so the shed and basement move back.
- **Moved together, z +7.144:** GeneratorShed, whole Basement, ShedDoor_Leaf, yard lamp and shed light zones, HolyLight, Camera_08. One tree by the cellar moved 6 studs east. The stairwell hole in the forest floor moved too.
- **Scripts with new positions:** Basement, BasementClient, ManagerConfig, DevTools.
- **Ground:** the shed yard is real grass instead of flat green plastic. One straight concrete path from the back door to the shed door. Asphalt reaches the yard.
- **Flicker:** the yard lamp had Flicker on and dipped 1.10 to 0.15, lighting the whole back wall. Now steady (put the Flicker attribute back on LampLens to undo). Also separated surfaces that shared a plane: roof deck and shop walls, shed ribs, back door frame.
- **Tested in Play:** manager tour and generator shot, back door to shed walk, generator prompts in reach, cellar down and back up, lamp steady for 12 s. Basement rooms reachable (checked in Edit).
- **Not tested:** phone, Lamplighter in the new yard, the shed CCTV picture.
- Backup: ServerStorage.Backup_Yard_20261219. Saved as v790.

## 2026-12-19 - Cashier counter restyled to the reference picture
- **Decision (yungpl4to):** the counter from the cashier's side should match the reference: dark steel, red scanner light spilling onto the counter, dim warm light.
- **Look:** dark steel top, frames and rails. Bigger navy screen with white text. Order left to right: red card holder, belt, scanner, screen, card reader, printer, paper bag. Speaker moved to the left pane. Signs facing the booth (NEXT CUSTOMER PLEASE WAIT, NO BILLS OVER $50, two notes). The customer-side sticker now says $50 too.
- **Red light:** CheckoutLane.ScanWindow.Spill (real light), ScanWindow.RedGlow and RedPool (glow). All tagged Powered, so they die in a power cut. The red X on the scan glass is hidden.
- **Light:** LightingConfig.RegisterLight went from cold white at 5 to warm at 3.4.
- **Script:** CashierHands aims at the green key on the reader's own face.
- **Tested in Play:** scan, cash and card checkouts, screen text, red off in a power cut. The last 19-pixel correction of the card press was calculated, not watched again.
- **Not tested:** phone.
- Backup: ServerStorage.Backup_CounterLook_20261219. Saved after v793.

## 2026-12-19 - Cash total removed from the HUD
- **Decision (yungpl4to):** no running cash total on screen. Only what the player just earned, in green, top right (+$11), then it fades.
- StarterGui.HUD.HUDController: the Money frame is hidden, not deleted, because TouchLayout places the phone's corner button beside it. Loading the save no longer counts as earning. "Money Earned!" line dropped. Cash still saves and counts.
- **Tested in Play:** a sale showed +$11 (7 plus 4 fast bonus), the popup faded, no total on screen.
- **Known downside:** players can't see their cash before buying (the $20 fuel can). Option: show the total only near something to buy.
- **Not tested:** phone.
- Backup: ServerStorage.Backup_HUDController_20261219. Stored by Team Create (no unsaved changes after the edit).

## 2026-12-19 - Night 2: the Lamplighter really comes at midnight
- **Bug:** he waits until no customer or car is at the station, and on Night 2 they overlap nearly all night.
- **Fix (yungpl4to approved holding customers):** Story.Deliveries sets Shift.VisitHold; ChaseQuiet.visitPending stops new arrivals until he has been. Held 60 game minutes on Night 2 (quiet first hour), 20 on Nights 3-5. Held shoppers still count down, so they come closer together after.
- **Tested in Play, Night 2:** came at 12:00 AM, left 4 envelopes, gone 12:36 AM. With a 20 minute hold he came at 1:07 AM.
- **Open:** Night 2 earned only $24 and $36 in two automatic runs (no fuel sales, power ran out once each because nobody refuelled). Check against a real playthrough.
- **Not tested:** Night 3 timing, phone.
- Backup: ServerStorage.Backup_VisitHold_20261219.

## 2026-12-19 - Counter notes removed from the booth glass
- **Why:** yungpl4to said the three paper notes on the booth glass were wrong.
- **Removed:** Note_A ("CALL MIKE / RE: PUMP 2"), Note_B ("CHANGE / COUNT x2"), Sign_Bills50 ("NO BILLS OVER $50 / Thank you for your cooperation"). No scripts used them.
- **Kept:** Sticker_Bills (smaller "NO BILLS OVER $50 / after 10 PM" sticker lower on the counter). Not in the screenshot, so left alone.
- Backup: ServerStorage.Backup_CounterNotes_20261219.

## 2026-12-19 - Shed and back doors swing away from the player
- **Why:** yungpl4to wants the generator shed door and the back door to open from both sides, swinging away instead of into the player. A door that swings toward you hits you, blocks the doorway and clips through the camera.
- **How:** new door attribute `SwingAway = true` (set on ShedDoor and BackDoor). `Doors.set(door, open, from)` takes the opener's position; on open it picks the side away from them and keeps it in `SwingNow` until the door closes. The player's E prompt in Interactions passes the character's position. Other doors and other callers (Lamplighter, customers, Manager) are unchanged.
- **Tested in Play (server):** both doors, both sides, open away from the opener. Back door is clear both ways. Shed door opening outward brushes the outside frame trim at the hinge corner (~0.3 studs), accepted.
- **Not tested:** by hand from the player's view, phone.
- Backup: ServerStorage.Backup_SwingAway_20261219.

## 2026-12-19 - Digital wall clock above the HANG IN THERE poster
- **Why:** yungpl4to wanted a better clock on the booth's north wall, the old one removed, digital, and the ticking audible.
- **What:** old DeskClock (two-sided block on the south wall) replaced by a wall-mounted red LED clock above the poster (x 18.7, y 9.75, z 36.4): dark body, bezel, smoked red screen, faint "88:88" ghost segments, small red glow (SurfaceLight, no shadows). Kept the name `04_Props.DeskClock` so shiftclock still finds it; shiftclock now writes only ScreenFront.
- **Tick:** ShopAmbience moved the tick to the new spot. Volume 0.05 → 0.14, roll-off 2-16 → 5-24 studs, so it carries across the booth.
- **Tested:** Edit screenshot (reads clearly), Play: no script errors, tick playing at the new spot on the client. Time advancing not watched (night had not started); shiftclock code path unchanged apart from the label list.
- Backup: ServerStorage.Backup_WallClock_20261219 (old clock, shiftclock, ShopAmbience).

## 2026-12-19 - Fuel indicator only up close; fuel drivers just honk
- **Why:** yungpl4to could see the white fuel-cap circle from the counter, and doesn't want the drivers talking.
- **Indicator:** FuelCapGlow RANGE 45 → 18 studs. Counter to the cap is ~40 studs, front door ~22, so it now appears once you are out under the canopy; at 7 studs the "Hold" prompt takes over as before.
- **Driver:** FuelCustomers no longer shows the speech bubble ("Fill it up" / "Thanks!" / "Forget it." + patience bar). The driver always honks on arrival (was 40%), plus the existing honks at patience 38 and 14. Bubble still built hidden, because the patience loop writes to it.
- **Tested in Play:** both scripts load with no errors; a stand-in car showed the glow with MaxDistance 18. A real car arrival and its honk not watched (night had not started).
- **Trade-off:** no patience bar now. The two later honks are the only "hurry up" warning.
- Backup: ServerStorage.Backup_FuelQuiet_20261219.

## 2026-12-19 - Design: the generator dying always brings the Lamplighter
- **Problem found:** Night 1 blackouts never brought him (code rule: blackout trigger is Night 2+ only). On Night 2, a live test with the power out from 11 PM and no customers: he never came before midnight (blocker not found yet). After the midnight visit he came, but spawned behind the player and vanished on being glimpsed (18-40 s cooldown), so a blackout never felt dangerous.
- **Decision (yungpl4to):**
  - He arrives 10-20 s after the power dies, every night.
  - Night 1: shows up close, stares, takes a few steps, can't kill, leaves when power is back.
  - Night 2+: hunts until power is back. Seen does not make him vanish during a blackout. Flashlight pushes him back. Refuel = he leaves.
- **Why:** the generator is the core chore. A dead generator has to mean "he's coming", from the first night.
- **Not built yet.** Design doc updated (The threat → Blackout rule). Needs changes in Systems.Lamplighter (his brain), which has been left alone so far.

## 2026-12-19 - Built: the generator dying always brings the Lamplighter
- **Root cause of "he never comes before midnight":** the blackout trigger fired, but SpawnLogic.pick found no spot. It only allows spots where he has cover of his own and you could peek him; a wall between you is rejected. With the player inside the shop, every outside spot is behind a wall, so he retried every 1.5 s forever. (After the visit the player was in the booth, where a few spots passed, which is why he showed up then.)
- **Second cause (Night 2+):** once out, his AI only hunts after line of sight, so from 30-50 studs behind walls he stood still. Both hunt() and ConductorAI keep their own "last saw you".
- **Built in Systems.Lamplighter:** power off → due in 10-20 s (any night, any time, no sighting cooldown or dawn cap). Being seen doesn't send him away while blackoutOn. Night 1: stares, creeps 4-7 studs while unseen, stops at 12, no kill. Night 2+: in the dark he always knows where you are (refreshes ai.lastSeen / lastKnown / seenAt): beyond 45 studs he walks to you (Search), closer the soul hunt takes over. Flashlight push-back unchanged. Power back on → he's hidden, cooldown 15-30 s. Hidden mid-blackout → he comes back after at least 10 s.
- **SpawnLogic:** new `hidden` option (blackout only): any spot nobody can see counts, walls included. Glimpse sightings unchanged.
- **Tested in Play:** N1 blackout: in at 14.5 s, crept 37 → 12 studs, no kill. N2 blackout at 11 PM: in at 20 s, hunted around the shop, caught a standing player 16 s later. Power back on: gone in 0.1 s, not back 25 s later. No console errors.
- **Not tested:** flashlight push-back during a blackout hunt, Nights 3-5, co-op, phone.
- Backup: ServerStorage.Backup_BlackoutRule_20261219 (Lamplighter brain + SpawnLogic).

## 2026-12-19 - Dev menu "Generator dies" explains itself
- **Bug:** the button did nothing before the shift was running (intro, Night 1 before the manager talk) or with the power already off, but still printed "generator outage". NightEvents.outage only acts during a running shift with power on.
- **Fix:** DevTools shows an on-screen toast: "the shift hasn't started...", "the power is already off", or "generator dying (lights stutter ~4 s, then out)". No change to NightEvents (a blackout outside a shift can't do anything: the Lamplighter and generator only run during a shift).
- **Tested in Play:** press during a shift → power off after the 4 s sputter; press again → "already off"; Power back on works. "Shift hasn't started" path not triggered in the test (this save starts mid-shift).
- Backup: ServerStorage.Backup_DevOutage_20261219.

## 2026-12-19 - Lamplighter mind powers: the quick three built
From [[projects/roblox/design-docs/Night Shift - Lamplighter Mind Prompt|Lamplighter Mind Prompt]] (powers 1, 2, 8).
- **Second Footsteps:** upgraded the existing ScareDirector "FalseSteps" kind (ScarePresentation K.FalseSteps) instead of adding a new system. Now each of your footfalls (StepClock) is echoed 0.25 s later, 3.5-5.5 studs behind you, on the wrong floor (wood answers tile, tile answers wood). When you stop it takes one extra quieter step. Starts Night 2 (was Night 3). Tested: echoes about 0.27 s after each step at 3.6-4.9 studs, extra step after stopping.
- **Wrong Room:** new `ServerScriptService.Systems.WrongRoom`, started by Systems.Lamplighter. Night 2+, everyone out of the shop 40+ s, no customer inside: he changes one thing nobody can see (fridge door, booth door, back door pushed open from outside, or a row of products turned to the wall). 1 per trip out, max 3 per night, no repeats in a night. Doors stay open (StayOpen) until you walk within 8 studs. Tested: fridge opened at 41 s out, released when walked up to, auto-closed 8 s after leaving; dev button did all four.
- **Name Tag:** new `StarterPlayerScripts.NameTagClient` (only you see it). After midnight: Night 2+ receipt ends "THANK YOU, <NAME> / SEE YOU TOMORROW"; Night 3+ the booth MISSING poster asks "Have you seen <NAME>?"; Night 4+ the till header reads "CASHIER: <NAME>". Resets when the night ends. Fixed during the test: deferred Text-changed signals made it treat its own writes as server writes (receipt line repeated); it now compares against the text it wrote. Tested: off before midnight, N3 after midnight shows receipt + poster only, survives a sale rewriting the receipt, dev toggle on/off restores cleanly.
- **Dev menu (LAMPLIGHTER):** "Wrong room (change 1 thing)" and "Name tag: all on / off".
- Not tested: co-op, phone, real customer sale end-to-end, Night 4 POS header by the natural rule (only via dev toggle).
- Backup: ServerStorage.Backup_MindPowers_20261219 (ScarePresentation, ScareDirector, Systems.Lamplighter, DevTools, DevToolsClient).

## 2026-12-20 - Lamplighter mind power: Learned Route built
From [[projects/roblox/design-docs/Night Shift - Lamplighter Mind Prompt|Lamplighter Mind Prompt]] (power 3).
- **What:** new `ServerScriptService.Systems.LearnedRoute`, started by Systems.Lamplighter. Every walk from the shop to the generator shed is remembered as 6 points. The 3rd time you go the same way (avg < 7 studs apart from 2 earlier trips), Night 3+: you reach the shed, the forest goes quiet (crickets fade, player attribute ForestHush), and ~5 s later he stands on your way back, in a dark spot out of everyone's view. Then his normal brain runs (Watch, and on Night 3+ Hunt if you walk the dark without a torch).
- **Rules:** once per night; he forgets that route after it fires; memory lasts the session across nights. If he can't come (customers or cars at the station, his delivery visit, chasing), nothing is used up: the next trip tries again.
- **Hook in the brain:** `ServerScriptService.Lamplighter.AmbushAt` (BindableFunction) stands him on a given spot with the normal checks.
- **Light rule:** route spots use `Light.isLit` (the real safe-light zones), not `SpawnLogic.lit`, which counts every lamp's full range (even basement tubes) and marks the whole back yard lit. Same check in `relocateIfNeeded` for a Route spawn, otherwise the brain moved him away instantly.
- **Spot rule:** never inside any player's view cone, walls or not (the slatted shed door let the client see through gaps the server's rays missed).
- **Dev menu (LAMPLIGHTER):** "Learned route: next trip" (any night).
- **Tested in Play (Night 3, customers cleared):** 3 identical trips counted 0/1/2 then fired; forest hush on arrival; he appeared 21 studs away on the path by the back door and stayed ~26 s (then the normal unseen-relocate timer); stepping out into the dark yard without a torch: Watch -> Hunt -> Sprint -> Kill.
- **Not tested:** routes via the front door / around the building, co-op, phone, a real player's hands-on run. Shared customer rule means he often waits until the forecourt is empty.
- Backup: ServerStorage.Backup_LearnedRoute_20261219. ConductorConfig.AI.Debug was switched on for the test and is back off.

## 2026-12-20 - Scare ladder (Nights 1-3) + The First Face
From [[projects/roblox/design-docs/Night Shift - Lamplighter Mind Prompt|Lamplighter Mind Prompt]] Part 4. Problem: every scare tier was allowed from Night 1 at the same tension speed, so nothing built across nights (a Night 1 face could fire after ~2 min alone in the dark).
- **Pacing (ConductorConfig.Director.Pace, used by ScareDirector):** tension gain x0.6 on Night 1, x0.8 Night 2, x1.0 Night 3+. Random tier-4 jumpscares capped per night: 0 / 1 / 2 (no cap after Night 3). Dev menu forcing ignores the cap.
- **Director.report:** a reported tier 3-4 scare now also starts the 90 s mercy window (same as the director's own big scares). Affects NightEvents' reports at those tiers too.
- **The First Face:** at the end of the Night 1 4:40 AM Seven beat, 0.35 s after the lights come back, his face lunges in front of you for under a second (the existing Night 1 face presentation, nothing touches you). It's Night 1's only jumpscare. Plumbing: ScarePresentation exposes a client BindableEvent `LocalScare`; StoryBeatClient fires it; StoryDirector reports the Seven as tier 4 so the director gives breathing room after.
- **Tested in Play:** dev "7 knocks + dark" on Night 1: lights back at +12.6 s, face at +13.0 s, gone at +13.8 s, no errors. Tension speed alone in the dark (power on): Night 1 0.20/s (expected 0.23), Night 2 0.32/s (expected 0.33).
- **Not tested:** the tier-4 caps by actual dice rolls (checked by reading the code only); the face when there's no room in front of you (it skips); Night 3 tension speed (he hunted me during the measurement, the expected rule).
- Backup: ServerStorage.Backup_ScareLadder_20261220.

## 2026-12-20 - Wrong Room: products change removed
- **Why:** turned products never turned back. They stayed facing the wall for the whole session and piled up night after night.
- **Now:** Wrong Room only leaves a door open (fridge, booth, or back door pushed from outside). Doors close normally after you walk up to them. Max 3 per night is unchanged, so on a full night all three doors get used.
- Dev menu toast updated ("all 3 used"). Not retested in Play: the Play session running at the time still has the old copy; the change applies from the next Play.

## 2026-12-20 - Intro cutscene trimmed + bedroom music
- **Why:** the opening felt too long. Goal: same story, less fat.
- **Cut:**
  - Scene 1: the clock + inbox refresh beat ("Come on. Just one.") repeated the rejection beat. Typing faster (16 -> 26 chars/s). Phone read 2.8 -> 2.2 s.
  - Scene 3: "Two days. Nothing." + the clock shot. Email read 5 -> 4.2 s. Time card 2.4 -> 1.6 s.
  - Scene 4 (taxi): cut "What kind of work?", "Is something wrong with it?", "A job's a job", "I suppose". Shorter holds. Taxi ~72 s -> ~46 s. Time card 2.4 -> 1.6 s.
- **Added:** soft lo-fi from his PC speakers (Config.Sounds.BedroomMusic, DistroKid "sad lost", id 75909318547355, vol 0.16). Plays Scenes 1-3, stalls with the fan when the PC freezes in Scene 2, fades out when the taxi starts. Swap the Id in IntroConfig to try another track.
- **Result:** full run tested, no errors. Without the form, about 35 s shorter (~3:10 -> ~2:35).
- Backup: ServerStorage.Backup_IntroTrim_20261220. Place saved.

## 2026-12-20 - Intro cutscene: second trim, clearer job, review applied
- **Why:** an AI review (Intro Cutscene Review Prompt) said target 1:40-1:55, add a clock mismatch and the cursor going back to APPLY NOW, kill the music after submit. Player ask: short, clean, players must understand what they sign up for.
- **Clearer job:** NIGHTWORK perks now read "Work alone. No experience required" / "Run the till, pump fuel, keep the lights on" / "Start this Friday", bigger and brighter. Email closing: "Please arrive on time. Whatever happens, keep the lights on." Taxi line: "New job. Night shift at a gas station, out on the highway."
- **Creepy, cheap:** after he pulls back from APPLY NOW and takes his hand off the mouse, the cursor slides back onto the button by itself. Desk clock reads 3:17, the email is stamped 3:19 (arrives early). The lo-fi music dies like a tape when the PC freezes and never comes back. Station sound creeps back slower at the drop-off (2 -> 4 s).
- **Cut:** hand close-up, one phone buzz, the dead-end hovers, "No way" + "I got it" -> one line "...Wait. Seriously?", wide end shot of Scene 3. Taxi: "You know it?" and "Probably nothing" gone; ~33 s.
- **Kept:** Mom's text (only moment that makes him a person).
- **Result:** tested full run, no errors. ~2:13 without the form (was ~3:10 this morning). Didn't reach 1:55: the rest is the 6 s light warmup and the drop-off drive, both needed.
- Backup: ServerStorage.Backup_IntroTrim2_20261220. Place saved.

## 2026-12-20 - Death: "he takes your place at the counter" scene removed
- **What:** after a Lamplighter kill, the window scene (lights back on, he stands behind the counter in your cap, scans, stares) is gone. Now: his kill -> black -> YOU DIED about 1.2 s later.
- **Changed:** StarterPlayerScripts.DeathSceneClient (stays black, no DeathSceneOutside), Systems.DeathScene SCENE_SECONDS = DrainKill.DURATION + 1.2 (was + 1.6 + 6.5). The DeathSceneOutside module and LamplighterCounter model are left in ReplicatedStorage, unused.
- **Dev "Kill me" fixed:** it sent a Vector3 (the client ignored it) and used the old DrainKill path, which crashes (ConductorRig has no HumanoidRootPart). It now calls DeathScene.play exactly like every real kill (CFrame, afterRitual = true).
- **Not fixed (no real kill uses it):** DrainKill itself still crashes if anything calls it.
- **Death line:** "Someone else is working your shift." -> "The lights went out." (yungpl4to picked it; the old line pointed at the cut scene). Fog deaths keep "You were consumed by the fog."
- Backup: ServerStorage.Backup_DeathCounterScene_20261220 (DeathSceneClient, DeathScene, DevTools). Place saved.

## 2026-12-20 - Station expansion, Milestone 1: ground + clearing
- **Why:** the station felt cramped (trees ~57 studs away, one in front of the canopy). Goal: a lonely, spacious station with room to be chased and to hide. Plan: [[Night Shift - Station Expansion Audit]].
- **Trees:** 159 forest trees inside x -100..100, z -50..112 moved out to the 104-155 ring (not deleted). Each keeps attribute M1_OrigPivot: PivotTo it to undo. 04_Props trees (KeyTree, OfferingTree) untouched.
- **New ground:** NightShift_Map.08_Expansion.M1_Ground. Dark asphalt slabs reach x -90..90, z -48..100 (top y 0.125, same as the old lot, around the shed and basement hatch, not over them). Low concrete curbs on the outer edges and along the road.
- **IN / OUT:** a grass island with curbs at x -4..12, z -50..-42 (the key tree already stood there) splits the mouth into an entrance (west) and exit (east). Painted arrows. Every car route stays clear of it.
- **Playable circle:** EdgeWatch RADIUS 115 -> 150, ROAD_LINE 100 -> 135. Dev "Map edge" buttons moved to match.
- **Dev menu:** new STATION (expansion) section: Go entrance / west lot / east lot / back lot.
- **Tested:** highway traffic, fuel cars, both shop-car stalls (park at z -6, leave past the island). No errors.
- **Seen once, not reproduced:** a shop car stood inside the store at (-39, 22). Two traced parks were correct. Watch for it.
- **Next:** M2, the canopy (4 islands, cold white light).
- Backup: ServerStorage.Backup_ExpansionM1_20261220 (EdgeWatch, DevTools, DevToolsClient + README). Place saved v846.

## 2026-12-20 - Station expansion, M1 fix + Milestone 2: east canopy
- **M1 bug fixed:** M1 moved the tree models but not their loose parts. Left on the lot were 160 invisible TrunkColliders (invisible walls for players and cars), 26 WatcherSpots (the forest silhouette spots, now out on open asphalt) and 131 Ferns/Deadwood (through the asphalt). Colliders now follow their trees. Spots and plants were pushed out to the new treeline. Undo: attributes M1_OrigCF / M1_OrigWorld. The silhouette shows 54-78 studs away, so the spots still work from the lot.
- **Why a second canopy, not a wider one:** the main utility pole (Powerlines.ServicePole, x 31) would go through a stretched roof. A separate, slightly lower canopy beside it reads as a diesel bay and leaves the main canopy, its CCTV columns and both real pumps untouched.
- **Built:** NightShift_Map.08_Expansion.M2_Canopy, x 31..59, z -31..-9, deck bottom y 15.35. 2 islands (x 38, 52) with columns, bollards and dead pumps (copies of VintagePump_1, no nozzle: not usable). Forecourt now ~84 studs wide.
- **Lights:** 4 copies of CanopyFixture_1, Tint White, 1 spot each, no shadows (+4 lights). They keep the Powered/CanopyLight tags, so the generator, LightFlicker and LightingConfig treat them like the main canopy.
- **Lamplighter rules:** new LightZone 06_LightZones.DieselCanopy (RequiresPower, DarkWhen = CanopyDark). Tested: lit under it, dark with CanopyDark, nothing outside it counts.
- **Tested:** fuel cars, shop cars and traffic for ~6 min: none entered the new canopy, no shop car past the stalls. No errors.
- Backup: ServerStorage.Backup_ExpansionM2_20261220 (README; M2 is additive). Place saved v850.

## 2026-12-20 - Station expansion reverted (M1 + M2)
- **Decision (yungpl4to):** didn't like any of the expansion. Everything from Milestones 1 and 2 is undone.
- **Undone:** 08_Expansion (lot slabs, curbs, IN/OUT island, arrows, east canopy) deleted. 06_LightZones.DieselCanopy deleted. 159 trees, 291 colliders/ferns/deadwood and 26 WatcherSpots back at their original positions. EdgeWatch (RADIUS 115, ROAD_LINE 100), DevTools and DevToolsClient restored from Backup_ExpansionM1_20261220 (STATION menu and moved Map edge spots gone).
- **Kept:** the audit doc, as a record. Backups stay in ServerStorage. Versions v846 / v850 still have the expanded station if it is ever wanted back.
- **Next:** ask what the station should look like before building again (a reference screenshot of what's liked would help).
- Place saved v851 (the reverted station).

## 2026-12-20 - Night Shift: new story canon (the missing friend)
- **Decision (yungpl4to):** the master story bible is canon: [[Night Shift - Story Bible]]. The protagonist takes the job to find a friend who vanished a year ago. The friend was sacrificed; his body is the Lamplighter's vessel, his soul is trapped. The ritual was a wish ritual that broke and merged seven people into the Lamplighter. Two endings at the ritual chair: free the vessel (you become the next vessel) or sacrifice it (the seven break free, grant a wish, the friend calls you in your bedroom).
- **Replaces:** "The Failed Ritual" (2026-12-03), moved to `archives/`. Links in 9 design docs now point to the new bible.
- **Conflicts settled the same day:**
  - Manager sacrifice for the ritual key (Night 3 tree): cut.
  - Holy light lamp in the cellar: removed (with the sacrifice).
  - Elias: kept, as the man who filmed the ritual (minor witness).
  - Why the ritual: wish ritual, not the old "preserve consciousness" cult.
  - Endings: 2 at the chair. The built 3-ending finale (Escape / New Keeper / Seventh Sin) gets removed now.
  - Seven names (Ruth Calder ... Nell Ashby): kept as a draft.
  - Offering tree: kept, questions and answers to be rewritten for the new story.
  - Vessel: the friend's body is already the vessel; the sacrifice completes it, and that lets the seven take control.
- **Fix order:** intro cutscene first (today it's a job hunt, no friend), then the Night 1 manager, then Night 3 (friend clues, tree rewrite, cut sacrifice + holy light). Nights 4-5 stay on hold; only the old finale is removed now.
- **Not done yet in Studio:** nothing changed in the game for this decision.

## 2026-12-20 - Night Shift: old 3-ending finale removed, Night 5 is not the end
- **Decision (yungpl4to):** remove the old finale now (Escape / New Keeper / Seventh Sin, "take his lantern", seven candles). Night 5 is not the finale: the game runs for as many nights as the story needs, until it feels complete.
- **Removed (moved, not deleted):** `ServerScriptService.Story.Finale`, `StarterPlayerScripts.FinaleClient`, `ReplicatedStorage.Story.FinaleConfig`, `NightShift_Map.04_Props.Finale`, all into `ServerStorage.Backup_OldFinale_20261220`, with the original shiftclock, NightTransition, DevTools and DevToolsClient beside them.
- **Changed:**
  - `shiftclock`: no finale at 5 AM on Night 5. It ends like any night (the manager's count, then dawn). `MAX_NIGHT = 5` now only means "the last night that has content", so surviving Night 5 plays Night 5 again. Raise it when Night 6 is built.
  - Why a cap at all: envelopes, the chase, deliveries and NightPlan only have values for Nights 2-5. Night 6 with no values would crash.
  - `NightTransition`: the THE END / "endings found" card is gone. The next-night card is capped by the new Shift attribute `LastNight`, so it says NIGHT 5 (not NIGHT 6) when Night 5 repeats.
  - Dev menu: "Finale (Night 5, 4:59)" and "Unlock True ending" removed.
- **Kept on purpose:** `PlayerData.Endings` and `RunsCompleted` (saved data; removing fields can break saves). Two unused text entries in NightTransitionConfig (THE END card).
- **Tested:** Night 5 at 4:59 -> Survived at 5 AM -> back to Night 5, no finale, no errors. Not tested: phone.
- Story Bible section 9 updated. Place saved v854.

## 2026-12-20 - Night Shift: six-night offering plan (decisions)
- **What:** yungpl4to's six-night spec (every tree question and answer, Nights 1-6, the manager, the Holy Light, Dan, two endings). Plan and mapping onto existing systems: [[Night Shift - Six-Night Offering Plan]]. Nothing built yet.
- **Decisions:**
  - The manager sacrifice and the Holy Light are back (reverses this morning's cut).
  - Night 1: one envelope, on the counter. Nights 2-5: he brings 2 at 12:00 AM. Unused envelopes carry over.
  - Important questions carry over until asked; bait questions are tonight-only.
  - The manager comes on Night 6 at 3 AM.
  - Leaving the basement without the light on: the Lamplighter kills you.
  - Nights 4-5 hold lifted: build in stages, Nights 1-3 first.
  - The friend is Dan. Night 6 is the final night.
  - Unwritten and kept hidden: "Sacrifice?" (Night 2) answer, Night 3 question C.

## 2026-12-20 - Night Shift: six-night Stage 1 (question data)
- **What:** `Story.QuestionBank` replaced with the six-night question table. Important questions carry over until asked; bait is tonight only; unwritten ones are hidden. Old questions backed up in ServerStorage. Place saved v869.
- **Why:** Stage 1 of [[Night Shift - Six-Night Offering Plan]].

## 2026-12-20 - Night Shift: six-night Stage 2 (tree menu order)
- **What:** the tree menu shows tonight's questions first, then important ones carried over. Menu UI unchanged (already scrolls, thumb-sized buttons). Place saved v870.
- **Why:** with carry-over, Night 5 can list 9 questions; tonight's were at the bottom, below the fold on a phone.

## 2026-12-20 - Night Shift: "Who comes tomorrow?" ends after Night 2
- **What:** the question carries over to Night 2 only (field `LastNight = 2` in `Story.QuestionBank`). Other important questions still carry over to Night 6. Place saved v871.
- **Why:** yungpl4to: after Night 2 he has already come, so the warning is out of date.

## 2026-12-20 - Night Shift: six-night Stage 3 (envelopes)
- **What:** Night 1 has only the counter envelope (shed and coffee-drawer ones backed up). Nights 2-5: he comes at 12:00 AM and brings 2 new envelopes; unused ones carry over. Place saved v872.
- **Why:** yungpl4to's six-night table (1 / 2 / 2 / 2 / 2 envelopes) and decisions earlier today.

## 2026-12-20 - Night Shift: six-night Stage 4 (key timer, cellar lock)
- **What:** his key appears one game hour after asking "How do I go below?" (past 5 AM: 12:00 AM next night), saved per player. The cellar is chained every night until his key is used; a blown fuse still opens it. Place saved v873.
- **Why:** yungpl4to's spec (the 1-hour key rule) and "don't grant progression just for reaching a night".

## 2026-12-20 - Night Shift: cellar is key only
- **What:** a blown fuse no longer opens the cellar. Outages only blow a fuse once his key has opened the cellar that shift; before that they stall the generator instead.
- **Why:** yungpl4to chose "key only" so no one reaches the basement without the key; the stall swap stops a player without the key being stuck in the dark.

## 2026-12-20 - Night Shift: basement light rule (Stage 5, part 1)
- **What:** wall switch at the cellar stairs lights the stairwell. Climb out with it off and the Lamplighter kills you at the hatch. The light turns itself off when the cellar is empty. Clue scratched on the wall: "he waits where it's dark". The old exit hint only shows after the Night 3 answer. Place saved v876.
- **Why:** yungpl4to's spec + choices: a switch (not the flashlight), hint after Night 3, the vague scratch.

## 2026-12-21 - Night Shift: exit hint text
- **What:** the basement exit hint now reads "Turn the stair light on before you climb out." (was "Keep your light on while exiting the basement."). Place saved v883.
- **Why:** the old line sounded like the flashlight; the rule is the stair switch.

## 2026-12-21 - Night Shift: Holy Light (Stage 5, part 2)
- **What:** the tree's candle (shown after "Where is the Holy Light?") lights the empty lamp in the cellar; the lit lamp is the Holy Light (K_HolyLight, saved). Place saved v889.
- **Why:** yungpl4to's six-night spec, Night 5. Also fixed: story pickups could show to everyone when their parts streamed in late.

## 2026-12-21 - Night Shift: Dan's tape (Stage 5, part 3)
- **What:** Dan's cassette plays a 77 s tape of him tied in the real ritual chamber, built like the first tape (parts filmed live, nothing uploaded). Dan's moves are code keyframes in a reusable rig. The real chamber now has the centred chair and hanging bulb the tape shows. Place saved v893.
- **Why:** yungpl4to's spec. Code keyframes avoid uploads (the ritual footage got a violation). Matching the real room means the player recognises it on Night 6.

## 2026-12-21 - Night Shift: Night 6 and the manager (Stage 6)
- **What:** Night 6 is playable. 12 AM: the Lamplighter leaves a note (text to write). 3 AM: the manager walks in; shining the Holy Light burns him away and drops the ritual key (the clock stops); without it he says his line and the Lamplighter kills you. Place saved v895.
- **Why:** yungpl4to's six-night spec. Prompt use (works on all devices); option A burn with a stand-in until the real animation; the Lamplighter kills so the threat stays one monster.

## 2026-12-21 - Night Shift: the Night 6 note and three story answers
- **What:** the seven wished to never die; the manager was the first clerk and stays alive by bringing them bodies; the manager took Dan. The Lamplighter's Night 6 note tells it in two handwritings (Dan's diary, then the seven), ending "Sacrifice me." Place saved v896.
- **Why:** yungpl4to wanted the note to reveal the whole story, creepy not cheesy: plain diary details and a handwriting change instead of a villain explaining.

## 2026-12-21 - Night Shift: the chair and the two endings (Stage 7)
- **What:** at the chair, "Untie him and leave" (Ending A: you become the next vessel) or "Sacrifice him and leave" (Ending B: the seven break free, one wish, Dan calls). First choice decides for the server. Ending saved, then a fresh run on Night 1. Place saved v907.
- **Why:** canon endings (Story Bible 10). Both buttons promise "leave" so the choice stays a gamble, like the tape's lie. Built on the intro's director and Dan's rig, no new uploads.

## 2026-12-21 - Night Shift: Ending A rebuilt from the reference board
- **What:** Ending A is now yungpl4to's 75 s board: hold to untie, Dan's six lines, candles out then red, CCTV turns, merge, the door slams, you in the chair, the CCTV from above, "You were never supposed to save him." Place saved v911.
- **Why:** the first version was a stand-in. One shared server clock keeps it in sync for every player; the door is real (server), the rest plays on each screen.

## 2026-12-21 - Night Shift: Ending A v3 (he becomes the Lamplighter)
- **What:** Ending A is now 95 s: Dan turns into the Lamplighter after the candles go out, tells you you made a mistake, you wake tied in the chair, the ritual ("One body. One soul. One more night."), the lantern fades, CCTV, black. Place v919.
- **Why:** yungpl4to's v3 board. The kill is shown through the lantern going out and the CCTV, no gore.

## 2026-12-21 - Night Shift: Ending A is played, not watched
- **What:** Ending A becomes gameplay: untie Dan rope by rope, his lines, the trap (candles out, door slams), then he turns into the Lamplighter, hunts and catches you, the chair, the ritual, death. Death is certain; other players only watch. Part 1 (untie + trap) built, place v921.
- **Why:** yungpl4to found the cutscene version weak. Doing it in the game makes it the player's own mistake.

## 2026-12-21 - Night Shift: Ending A part 2, the hunt and the ritual
- **What:** After the trap Dan changes into the real Lamplighter, who hunts the chooser (caught for sure by 25 s), ties them in Dan's chair with Dan's ropes and does the ritual around them; the lantern goes out, end card. Place v926.
- **Why:** yungpl4to: "after all dialogues he transforms, we try to run, he catches us, puts us in the chair, does the ritual and we are gone". The real body (borrowed from the brain) means everyone sees the same thing.

## 2026-12-22 - Night Shift: Ending A "The Next Vessel"
- **What:** Ending A rebuilt from yungpl4to's board, all in game with no camera cuts or black screens: "You shouldn't have come back." / "Don't turn around." (a shadow stands behind you, gone when you look) / "Please." Dan stands up and changes live in 10 s into the Lamplighter, the door slams, he comes on all fours (the rigged chase kept), grabs you by the neck, drags you to the chair, throws you in, the ropes wrap you, the ritual, the lantern grows, flickers and goes out, "Someone will find you here." Place v932.
- **Why:** yungpl4to: the danger should be the person you just freed, not what is behind you. The transformation is code-driven (no uploaded animations); the ritual figures from the board are left out.
- **Follow-up (v934):** end card is now "ENDING A / THE NEXT VESSEL / You thought you were saving him." Fixed the Lamplighter being invisible in Ending A: the peripheral despawn (ConductorPeripheral) hid him the moment you looked at him; it now lets him be seen while the finale runs.
- **Follow-up (v935):** when he catches you the view goes third person (a side shot following the grab and the drag, then a wide shot of the chair while the ropes go on), then back into your own eyes for the ritual and the kill. From the trap to the end card the chase music, the night drone and the crickets are muted; the chase scream, heartbeat and the chamber sounds stay. yungpl4to: "change to 3rd person and show what he will do", "the bg music is bad".

## 2026-12-22 - Night Shift: Ending A capture, phases 1-4 (the forehead touch)
- **What:** yungpl4to's "capture, possession & final ritual" board, first four phases: he holds you up by the throat and stoops his faceless head to your face (third person, slowly closer); the same hand rises, one finger out, and touches your forehead (a small cold light); your eyes close in first person (head tilt, blur, eyelids, no black screen) while he carries you to the chair and ties you; you wake with blinks and can turn your head. Code-driven poses on his own bones (CapturePose, SoulPose IK). Card line back to "You were never supposed to save him." Place v940.
- **Why:** "terrifyingly gentle" beats being thrown in the chair. Phases 5-12 (ceiling, wall descent, seven candles, chanting, soul transfer, second face) come after these four are approved.
- **Fixed on the way:** camera inside his body / against the ceiling, the run animation playing while held, a wait on a missing PlayerModule that froze the capture camera, the FOV zoom in the chair.

## 2026-12-22 - Night Shift: Ending A lighting pass (v942)
- **What:** yungpl4to's Ending A lighting board, stages A-H. Torch dies on "Untie him" (flicker, sag, last flash, off) for every player and only clicks after; normal-night torch + teleport untouched. New client module FinaleClient.EndingLighting tweens ambient, its own grade, and a thin dark fog per phase (warm candles, black shadow, red rising, lantern as focal light with shadows, warm glow from below at the capture, red ritual, dark when the lantern dies), then restores everything. Candles relight one by one while you wake; every other ritual candle casts red light (cheap). Spectators get slightly more ambient.
- **Why:** the torch broke the mood and does nothing to him in the ending. Three grey-green colour grades drained the orange and red, and the sky-lit night fog laid a grey veil over a dark room, so both are neutralised locally during the ending.
- **Not yet seen by eye:** Studio's viewport stopped rendering during the test; values and restore were verified by logs only.

## 2026-12-22 - Night Shift: Ending A lighting, visibility fixes (v946)
- **What:** after yungpl4to's playtest ("nothing is visible"): more fill light in every dark stage, the hanging bulb at 85% (was 40%) in warm amber with a wider reach, a light in front of the Lamplighter so his body reads, lantern glass glows. In the ritual he stands 5.8 studs off (was about 3) and your view rests on him, so you see him and not just his legs. Shoulder, face and front accessories are hidden on the chooser's screen from the capture on (they covered the forehead touch).
- **Why:** dark only works if he, the chair and the ritual stay readable.
- **Checked by screenshots:** shadow, transformation, capture, falling asleep, waking, ritual. Torch dies on Untie and stays dead. Lighting restores with nothing left over (v942 left two lights on him after the ending; fixed).
- **Not checked:** the chase and kill by eye, two players, phone, frame rate.

## 2026-12-22 - Night Shift: Ending A stays in the ritual chamber, no more clipping (v950)
- **What:** the steel door slams and seals (the ritual key can't open it) the moment the last rope comes off, not when the chase starts. In the chase he keeps his feet about 7 studs from the walls; hide in the passage or a corner and he pulls you out after 0.6 s. He only lifts you where his whole body and yours fit. The capture camera picks its side from where he stands and prefers the side the bulb lights.
- **Why:** yungpl4to's screenshot: caught on the basement stairs, his arm went through the steps and your body was stuck in the staircase. He is 10.7 studs tall and only fits standing up in the chamber. The door was open for about 16 s before the chase, so you could walk out.
- **Checked:** a log of all his bones against walls and furniture, caught in the passage and in front of the chair, through to Night 1. No contact from the lift on. Screenshots of the grab, the touch and your own view. The door works again on the new night.
- **Not checked:** running yourself to the corners, two players, phone.

## 2026-12-22 - Night Shift: Ending A, you can run out, caught just before the stairs (v952)
- **What:** the steel door seals when the last rope comes off and swings open when the chase starts. Outside the chamber his speed follows from the route both of you have left, so he reaches you about 7 studs before the stairs door (cap 46 studs/s). Hide or stop and he takes you sooner. He then drags you back face down along the path you ran, the door slams, and the capture plays in the chamber. Starting the ending also calls off the 3 AM manager (with the dev button he could kill you mid-ending).
- **Why:** yungpl4to: let players escape the ritual room, but he must catch them before the stairs.
- **Checked with a bot sprinting at 22 studs/s:** from the chair and from the door (best head start). Caught at z 67 and z 65; the stairs door is at z 73.
- **Known:** his fingers still brush walls for moments while he runs the narrow passage. Not checked: hiding in side rooms, a real player, two players, phone.
- **Next:** the grab itself. The "hook" through the head is ceiling decoration (Dressing.Pipe_Merged), not part of the scene.

## 2026-12-22 - Night Shift: Ending A throat grab fixed, no hook (v956)
- **Decision (yungpl4to):** keep the throat grab. No hook scene.
- **Causes found:** the hook was ceiling decoration with no collision, so the spot check missed it. No script posed the player's body, and Roblox turned it to match the camera. He stood 7.7 studs away, so his arm locked straight.
- **Changed:** you face him, claw and kick, then go limp with your feet about 1.9 studs off the floor. He stands 6.2 studs away, stoops less, grips the side of your neck, and his lantern arm hangs down. The camera starts wide enough to show your feet. Ceiling chains rebuilt with interlocking links; the four near the grab are short, and he never lifts you under one. The steel door also slams when he catches you inside.
- **Checked:** caught in front of the chair, and after a full escape. Big hair plus hat passes. Control, camera and animations come back after the ending. No Output errors.
- **Not needed:** short and tall avatars. Systems.PlayerHeight gives everyone the same height and shape.
- **Not checked:** two players, phone, the door slam after an inside catch.
- **Backups:** `*_beforeLimp` in ServerStorage.Backup_EndingAPlayable_20261221.

## 2026-12-22 - Night Shift: Ending A, he hunts you in the chair (v959)
- **What:** new phase "Stalk" (about 29 s) between waking and the ritual, phases 5-7 of the board. While your eyes are shut he drops to all fours and goes up onto the ceiling. Then: a fast crawl over the ceiling and down over the door, silence, he crosses above your head, "I'm up here." and his light comes on, two bursts toward you upside down, he drops, darts left and right, rushes you, rears up to your face and smells you, circles behind the chair, circles back, and stands up.
- **Why:** yungpl4to: his movement after the chair was too normal. Wants fast, crawling, uncanny. The pattern is speed, then dead stillness.
- **Reused:** the wall and ceiling crawl (Gait "Climb"), the pounce arc, crawl sounds. No new animation, model or audio. No camera cuts.
- **Light:** his lantern is hidden on all fours by design, so the stalk has its own light stage (EndingLighting "S"): dim while he skitters, bright from the line on (model attribute StalkLit).
- **Checked:** four runs in Play. Screenshots from your eyes at each beat, through to Night 1, control back, no Output errors.
- **Not checked:** sound by ear, two players, phone, leaving mid-stalk.
- **Backups:** `*_beforeStalk` in ServerStorage.Backup_EndingAPlayable_20261221.

## 2026-12-22 - Night Shift: Ending A gets its own music and sound (v964)
- **Decision (yungpl4to):** the new background music stays. No screaming, no pulsing sting at the transformation, and the crawl must not feel crowded.
- **Music (new client module FinaleClient.EndingScore):** two dark drones (Dark Drone 10 and 12, Epic Score), then slowed monk chanting (Monks F, Dave Hewson) for the ritual. All Roblox licensed. The whole mix is one table (MIX) per moment. The night's own music stays muted through the end card.
- **Silence:** everything stops before "I'm up here." and while he smells you, rain and machines included. The music stops with his lantern.
- **Effects:** real bone cracks (it was a wood creak), real sniffs (the old one measured about 1% loudness), throat clicks, a breath behind each ear, nails and falling grit under his hands.
- **Removed after yungpl4to listened:** "Beautiful Horror - Stinger 1" (transformation and chase start), the looping chase scream, two spider screeches, the screeching drone, and in the crawl the insect loops and most of the thuds. Only in Ending A: normal nights still use the stinger and the chase scream.
- **Checked:** full runs with every sound logged, music and drone restored on the new night. Not checked: final mix by ear, two players, phone speakers.
- **Backups:** `*_beforeSound` and `*_beforeCalm` in ServerStorage.Backup_EndingAPlayable_20261221.
- v964 also holds untested edits from the parallel "Game fixes" session.

## 2026-12-22 - Night Shift: small fixes round (shed, doors, touch, hotbar, money, skip flow, station tour)
- **Decision (yungpl4to):** no complicated can handling, 5 slots like Minecraft, money always on screen, skipping the opening never skips the reason you are here.
- **Shed:** 4.4 studs wider to the west, wooden double doors that always swing away from you, a lamp over the doors (runs on the generator).
- **Counter door:** the bunker door is now a dark red metal staff door with a wire-glass window. Draft design, waiting for yungpl4to's OK or a reference.
- **Fuel can:** back under the tap by itself about a second after the pour. Never stays in your hand.
- **Hotbar:** 5 slots, keys 1 to 5, wheel, d-pad, tap. Same slot again puts the item away. Hidden in the intro, at the cameras, in death scenes and in the ending.
- **Money:** always top right, green +$ when you earn, red -$ when an envelope takes it.
- **Touch:** a round button sits on the door knob, fuel cap, tap and so on. You touch the thing itself. yungpl4to called the first version raw, so it was redone: an icon for what it does, a soft label, opens from a dot, flips colour when pressed, ring fills on holds. Icons are drawn in the engine (ReplicatedStorage.PromptIcons), nothing uploaded. PC keeps its [E] card.
- **Counter room (yungpl4to asked):** 3.6 studs wider (6.4 to about 10). The notice board wall moved out, the counter and register did not.
- **Flashlight (yungpl4to asked):** has its own hotbar slot. The slot puts it away or takes it out, F takes it out and switches it on. It keeps its own hand, so the can and the light work together.
- **Opening:** three chapters: opening, manager, station tour. SKIP only skips the one you are in. Skip the opening and two lines on black say who Dan is, then the manager. New tour: counter, shed, generator, fuel tap. CONTINUE goes straight to the game.
- **Why:** a player who skipped had no idea why they were there or where the work was.
- **Drafts to approve:** the two recap lines and the four tour lines (PrologueConfig.RecapLines, PrologueConfig.Dialogue T_*).
- **Checked in playtests:** skip flow, tour and its SKIP, refuel and can return, hotbar, flashlight slot, money up and down, shed and counter doors, and the touch buttons at iPhone 17 Pro size (this found and fixed the buttons sitting off the knob on phones with a notch).
- **Not checked:** a real phone, two players, the hotbar being hidden in the ending, customers and the monster around the wider room.
- **Saved:** place v971. Backups in ServerStorage.Backup_SmallFixes_20261222.

## 2026-12-22 - Night Shift: Ending A sound glitch, the "ding ding" and the late sounds fixed (v979)
- **Decision (yungpl4to):** the "ding ding" stinger does not fit the game. "Beautiful Horror - Stinger 1" (9047014318) is out of the whole game, not only Ending A. The two normal-night scares and the other ending that used it now play one low hit (9120769331). Replaces the v964 note that normal nights keep it.
- **The glitch:** the hush wrote the rain, roof and lamp volumes to 0 every frame while their own scripts turned them back up, so they switched on and off (about 40 times in the first silence, over 170 after the lantern dies). Now every loop moves into one silent SoundGroup, the way IntroDirector does it. Rule: never mute by writing another script's volume.
- **The delay:** a sound nothing holds is loaded only when first played. His landing came 0.5 s late, some steps up to 0.5 s. EndingScore and LamplighterLocomotion now hold a copy of each sound, and silence at the start of files is skipped. Landing now about 0.07 s, steps under 0.04 s.
- **Clutter removed in Ending A:** nail ticks, joint and grit bits, both crawl loops from the catch on, basement metal popping, the chase's own heart, breathing and sub-bass (EndingScore has them), whispers over themselves, candle squeaks. His steps are capped at about one per 0.42 s. The heart uses two Sounds, so a beat is never cut off.
- **All his crawls:** the scrape and insect loops follow a smoothed speed, so volume and pitch no longer shake.
- **Checked:** full runs with every sound logged: no on/off flutter, no cut sounds, every group given back, no errors. yungpl4to listened before the delay fix: good apart from the delay.
- **Not checked:** the delay fix by ear, the replaced scare hits on normal nights, two players, phone. One run logged a burst of player footsteps in the transformation; it did not come back when walking on purpose.
- **Backups:** `*_beforeGlitch`, `*_beforeHushFix`, `*_beforeSmooth`, `*_beforeDelayFix` in ServerStorage.Backup_EndingAPlayable_20261221.
- v979 also holds newer untested edits from the "Game fixes" session (money, envelopes, HUD).

## 2026-12-22 - Night Shift: first night starts at $0, plain envelope, two hint boards
- **Decision (yungpl4to):** the first night always starts at $0. Replaces the old rule that NEW GAME and START OVER keep your cash.
- **Money:** $0 on NEW GAME, START OVER, after an ending, on CONTINUE with a Night 1 save, and on every new try at Night 1. A friend with a later save who joins your Night 1 keeps their money. One owner: Economy.newWallet. The START OVER button and the NEW GAME hint say so.
- **Envelope:** paper, folds and seal only. No writing, no "Read", and its letter is gone.
- **Paid only:** the tree refuses an envelope with no $20 in it ("This envelope is empty. It wants money."). Before, it only checked that you held one.
- **Big board (yungpl4to picked 5 papers and gave the hints):** 14 papers down to 5. TONIGHT changes every night. Around it: watch the CCTV for the imposter customer, crouch behind the counter, a MISSING night clerk, $20 per envelope.
- **Red paper (yungpl4to picked one creepy line):** "$20. One envelope. One question. The old tree waits."
- **TONIGHT lines rewritten:** two old ones were wrong (fuses in the cellar, the tree's names) and Night 6 had none. Rule: the board never uses the wording of a tree answer, those cost $20.
- **Why:** players should know what to do, and most of the old papers told them nothing.
- **Drafts to approve:** the TONIGHT lines for Nights 1 to 6 (Story.HintBoard) and the "IF HE COMES IN" paper.
- **Open:** the MISSING clerk is "a few years back" but Dan went missing one year ago, so for now it reads as an older clerk. The DO NOT SERVE poster says "after 1 AM", he comes at 12 AM.
- **Checked in a playtest:** $0 on CONTINUE and on the reset NEW GAME and START OVER use, no red popup on a reset, envelope refused with $0, $25 to $5 when paid, tree refuses an empty one and opens for a paid one, all six TONIGHT pages, hotbar hidden in Ending A. No Output errors.
- **Not checked:** two players, a phone, pressing NEW GAME and START OVER in the menus by hand.
- **Saved:** money and envelopes in v979, boards in the next save after it. Backups in ServerStorage.Backup_EnvelopeMoney_20261222 and Backup_Boards_20261222.

## 2026-12-22 - Night Shift: the MISSING paper on the hint board is Dan
- **Decision (yungpl4to):** the MISSING clerk on the big board is Dan, not an older clerk.
- **Text:** "MISSING / DAN / Night clerk. / Missing one year. / BODY FOUND: UNKNOWN". One year, not "a few years back", because the opening says he vanished a year ago.
- **Photo:** Dan's own in-game face in black and white, built from his model. Nothing uploaded. StarterPlayerScripts.BoardPhotoClient puts a copy of the whole page plus the photo in PlayerGui and sticks it on the paper. A 3D picture inside the map stays empty, and a separate photo layer on top of the page was sometimes drawn behind it. Seen in Play in v996.
- **Danny stays (yungpl4to):** the posts on the opening's computer keep "Danny". Dan is his nickname, used everywhere else.

## 2026-12-22 - Night Shift: his steps and landings sound when you see them (v985)
- **Problem (yungpl4to):** still delayed after v979. That fix was measured from the moment the script played the sound, not from the moment his hand hits the floor.
- **Crawling:** a step sounds when the hand is down, not at the end of its swing. A hand caught in the air when he stops now sounds at the stop. In Ending A only his hands are heard, at most one per 0.2 s, plus one push-off the moment he starts to move. Replaces the v979 cap of 0.42 s.
- **Dropping onto all fours:** the thud comes when the body is down (fold weight 0.55), not when the pose finishes.
- **Landing from the ceiling:** each player's own screen plays it when the jump it draws ends (model attribute ArcLand, OmniPredatorClient). The server no longer sends it afterwards.
- **Rule:** time a sound against what is seen on screen, never against the line that plays it.
- **Measured in playtests:** ending, 86 steps, 1 more than 50 ms late, most of them slightly early. Two landings, thud 17 to 23 ms before the jump ends, hands down about 50 ms after it ends. Normal night floor crawl, 71 steps seen and 71 heard, worst 24 ms off. No errors.
- **Not checked:** by ear, the ceiling grab and the tree attacks on normal nights, the road charge played for real (he did not come in the test, so the crawl was driven by a test script), two players, phone.
- **Backups:** `*_beforeSync` in ServerStorage.Backup_EndingAPlayable_20261221.
- v985 also holds the "Game fixes" session's boards and Dan's photo. The photo was not tested in Play when it was saved.

## 2026-12-22 - Night Shift: late sounds fixed at the source, orchestra jumpscare hit removed (v990)
- **Decision (yungpl4to):** the jumpscare sound is bad. "Brute Force Sting 3" (1837950656) is out of the whole game: the grab in Ending A, the jumpscares on normal nights, the manager audit scare and the other ending. One short deep boom (Deep Hits, 9125484526) plays instead. Not approved by ear yet.
- **Still late after v985, why:** many library files open with 0.1 to 0.8 s of silence. The scripts started them on time, but they were heard late: the chair and the drag along the floor about 0.5 s, sniffs, throat clicks and breath 0.4 to 0.6 s, whispers 0.4 s, the door lock 0.6 s. v979 and v985 had only fixed the steps, the bone cracks and the landing.
- **Fix:** ReplicatedStorage.SoundStart lists where each file really begins. Used by Finale, FinaleChamber, ScarePresentation, LamplighterVisitClient, Basement and Doors. New one-shot in the game: measure its opening and add it there.
- **Also:** the ending's sounds are loaded from the choice on (the first rope and the lock were 0.5 s late), and each normal-night scare sound is kept loaded.
- **Steps and landings** now start about 0.05 s ahead of the picture, for the time the sound card needs.
- **Checked in playtests:** full ending, 237 sounds logged, no errors. The slowest one is a quiet breath at 0.2 s. The old hit never plays. One normal-night jumpscare fired by hand plays the new boom at once.
- **After the last run:** the lock and the door slam were trimmed by up to 0.07 s more. Not run again.
- **Not checked:** by ear, the glass rattle and the shop doors on normal nights, two players, phone. The PC used wired or built-in Realtek audio, not Bluetooth.
- **Backups:** `*_beforeStarts` in ServerStorage.Backup_EndingAPlayable_20261221.

## 2026-12-22 - Night Shift: tree deeper in the woods, candle path, steel cellar doors, better shed (v996)
- **Decision (yungpl4to):** move the offering tree a little back into the forest with a candle path to it, change the cellar doors, better quality shed.
- **Tree:** 14 studs back. 18 candles lead from the gap in the guardrail to it (04_Props.CandlePath). His midnight route, the camera looks and the dev teleports moved with it.
- **Cellar doors:** two rusted steel doors in a sloped concrete frame against the shed, KEEP OUT on them, chain and padlock over the handles. Same key, same prompt. The hinge lines in Systems.Basement follow the slope.
- **Shed:** grey and rusted metal sheets instead of flat brown, corner trim, rust strip at the foot, a stronger door lamp, wooden framing, tool board and crates inside. The yellow lid and stick on the floor are gone.
- **Checked in playtests:** chained shut, open with his key, walk down and up, close. A customer being taken down there. Shed door, take the can, refuel, the can goes back. Walk the path, the tree answers. His delivery walk to the counter and back.
- **Not checked:** phone, two players, frame rate on a weak device.
- **Backups:** ServerStorage.Backup_TreeCellarShed_20261222.

## 2026-12-22 - Night Shift: unlimited revives, the price doubles each time (v996)
- **Decision (yungpl4to):** no limit on paid revives. Every revive doubles the next price. Replaces "once per night" (2026-11-27). Start prices taken from other games, he will set the final ones.
- **Other games:** DOORS sold 5 for 120 Robux (2022), Pressure's second revive cost 30 (2024), 99 Nights in the Forest 45 (one guide). Ours starts at R$ 25.
- **Ladder:** 25, 50, 100, 200, 400, then it stays at 400. My cap: without one the 10th revive would cost 12,800.
- **Reset:** back to R$ 25 with a new run (NEW GAME, START OVER, an ending). The count is saved, so leaving and rejoining does not lower it.
- **Death screen:** shows the price and "Next time: R$ ..." so the doubling is not a surprise.
- **Open:** a Roblox product has one fixed price, so each step needs its own product. Only R$ 25 exists. Until the other four are created and their IDs are in DeathScene.REVIVE_PRODUCTS, every revive costs R$ 25.
- **Checked in a playtest:** 4 revives in one night, the screen came every time, START OVER sets the count to 0. The ladder was checked with test numbers only.
- **Not checked:** a real purchase, the higher prices on screen, co-op.
- **Dev menu:** "Reset revive price". **Backups:** ServerStorage.Backup_Revives_20261222.

## 2026-12-22 - Night Shift: revive prices are live, tree deeper again (v1001)
- **Decision (yungpl4to):** "how much do you think would be reasonable, just put that". Prices: R$ 25, 50, 100, 200, 400, then it stays at 400.
- **Products:** four new ones made, "Continue Your Shift 2" to "5" (3750070133, 3750070319, 3750070345, 3750070371). They can't be deleted, only taken off sale. Prices can change any time in Creator Dashboard > Monetization > Developer Products, and the death screen shows the new price by itself. They have Roblox's default icon.
- **First product:** "Once per night." removed from its description, because it is no longer true.
- **Reset (my pick, replaces "only a new run"):** every night starts at R$ 25 again. Over a whole run, one death per night would already cost R$ 400 on Night 5. The count is saved with its night, so rejoining does not make it cheaper. START OVER, NEW GAME and an ending reset it too.
- **Tree (yungpl4to):** 18 more studs into the forest, 32 from where it first stood. 33 candles lead there. This is about as deep as it can go: the killer mist starts 4 studs further from the station than where you stand to make an offering.
- **Checked in playtests:** the full ladder on the death screen, R$ 400 again after a rejoin on the same night, R$ 25 on a new night and after START OVER. The walk to the tree takes about 8 seconds from the road with no mist, the tree answers. His delivery walk in and back out. No script errors.
- **Not checked:** a real Robux purchase (the test button gives the revive without paying), phone, two players.
- **Backups:** ServerStorage.Backup_TreeDeeper_20261222 and Backup_Revives_20261222.

## 2026-12-22 - Night Shift: Robux icon instead of "R$" (v1002)
- **Decision (yungpl4to):** the revive button and the "Next time" line show Roblox's own Robux icon, not "R$". "$" stays for the in-game cash, so the two can't be mixed up.
- **How:** the icon is a letter in the text (utf8.char(0xE002)) in DeathChoiceClient. No image upload. Seen on the death screen in Play.

## 2026-12-22 - Night Shift: "Save me!" behind the ritual door is a subtitle, no voice
- **Decision (yungpl4to):** when you reach the shut steel door on Night 6, someone begs "Save me!" as a subtitle only. No recorded or store voice.
- **Why it works:** nothing to record, and it keeps the no screaming rule. It repeats the lie on Dan's cassette ("come and save me").
- **Idea, not decided:** two fist hits on the steel per line stand in for the voice.
- **Status:** requirements only, nothing built. Spec: [[Night Shift - Ending A Requirements Prompt]]. Waiting for yungpl4to's master prompt.

## 2026-12-23 - Night Shift: graphics choice, own cars, bigger tree, no lamp, he notices you outside (v1022)
- **Graphics (yungpl4to):** new row GRAPHICS in the main menu: Low, Medium, High. High is the default. Saved per player. Line at the bottom: "For the best experience, play with HEADPHONES and on HIGH graphics."
  - Low: no shadows, no glow, little rain, less detail. Medium: only the flashlight casts shadows, lighter rain. High: everything on.
  - It does not touch Roblox's own quality slider. That one belongs to the player and counts for every game.
- **Cars (yungpl4to: copyright free):** the four road cars and the player's car in the opening were store models of real cars (Chevelle, Oldsmobile Vista Cruiser, Jeep Cherokee, a delivery van, KIA K4). All five are replaced by our own: Coupe, Wagon, OffRoader, Van, OwnCar. Built from code in projects/roblox/assets/vehicles/build_vehicle.py. No badges, no maker's face.
  - Uploaded as private models, shapes only, no pictures: 104237125446864, 115435877249282, 74647622223101, 133518068264248, 106933094963974.
- **Offering tree (yungpl4to: creepy, big, a bit satanic):** about 40 studs tall, goat skull with horns, seven-point star of sticks, the same sign on the ground, a burning crack in the trunk. The star is our own sign, no real religious symbol. Private model 134015596358163. Six forest trees moved out of its way.
- **Candles:** 33 down to 13, warmer light, soft flicker.
- **The lamp (yungpl4to):** gone from the Lamplighter's hand. A faint ember in his chest is left so he can still be seen in the dark. Replaces 2026-12-14, when the lamp was put in his hand.
- **Envelope visit:** he no longer ignores you outside. He stops, turns to you, says a line and walks at you. Run in and hide, or he gets you. New lines are drafts.
- **Manager's death:** nothing built. Prompt: [[Night Shift - Manager Holy Light Death Prompt]].
- **Checked in playtests (by numbers, Studio was minimised; only the menu was seen on screen):** cars drive in, park, take fuel and brake, the opening from the bedroom to the pumps, the visit at the pumps, the first customer, the kill scene without the lamp, the menu row by keys and mouse, the choice after a restart.
- **Not checked:** how the tree, the candles and the cars look in the game at night (only seen in Blender), phone, two players.
- **Backups:** ServerStorage.Backup_BigList_20261222. The five old store cars are in its folder StoreCars.

## 2026-12-23 - Night Shift: old store cars deleted for good (v1032)
- **Decision (yungpl4to):** delete every copy of the old store cars, also from the backup folders.
- **Deleted:** 31 car models in ServerStorage (Chevelle, Vista Cruiser, Jeep Cherokee, delivery van, KIA K4 with its badges, and an older set with a car from the game Metro Exodus). About 15,400 objects less in the place. The StoreCars backup from earlier today is gone too.
- **Kept:** our own Sedan and Pickup (ServerStorage.CarTemplates and two old backups), the old scripts in those folders, the cutscene characters in AssetStaging.
- **Checked:** no script outside the backups reads from these folders, and no store car is left by name anywhere in the place.
- **If one is ever needed again:** place version v1022 still has them all.

## 2026-12-23 - Night Shift: Ending A now ends in hell (v1032)
- **Decision (yungpl4to):** the long crawling around the chair is out. After he catches you it is short: tied, one foreign line in your face, he sits down and chants, every candle lights, the floor breaks, hell.
- **Replaces:** the ceiling stalk, the drop and the second-face ritual (v990, earlier this month).
- **Hell:** the seven say you did not offer enough to the tree. They do not say you chose wrong. Then burned Dan with a black skull: "You are also with me. Let's play together for eternity in this hell."
- **Ropes:** new rope model, one left and one right, no middle one. They loosen in your hand and drop into a pile.
- **Dan's split personality:** "Run." "Run. Run." "RUN! RUN!" between the lines of the thing inside him. The steel door bursts open and you can run right then.
- **Draft lines, not approved yet:** "You thought you were saving me." / "Now someone has to take your place." / the four foreign lines (Don't move. You take his place. One body, one soul, one night. The lantern must not go out.)
- **HUD:** bars and money are hidden while an ending runs.
- **Dev menu:** two new buttons, "A: he ties you, the candles" and "A: the floor goes, hell".
- **Uploaded (shapes only, private):** Rope 83115202794794, Cave props 87452313450670. No pictures, no audio.
- **Checked in playtests:** untying by hand, Dan's fight, running, the catch, the chair scene, hell, the end card, everything back to normal after. The good ending runs through without errors. Hell runs at about 50 to 60 fps on this PC.
- **Not checked:** how it sounds, the last half second of Dan's rush after its fix, two players, phone, Reduced Motion.
- **Hands (yungpl4to):** keep the plain block hands in first person. No fingers.
- **Backup:** ServerStorage.Backup_HellEnding_20261223.

## 2026-12-23 - Night Shift: the manager leaves as bats, crows in the offering tree (v1040)
- **Decision (yungpl4to):** shine the Holy Light at the manager and he turns into many bats. They fly out of the automatic front doors. He drops the ritual key. Crows live in the offering tree and call. Dev menu sorted, useless buttons out.
- **Replaces:** the ash burn from Stage 6 and the plan in Night Shift - Manager Holy Light Death Prompt.
- **My choices, change if you want:** hold E is 1.6 s now (was 0.6), let go early and he recovers. The bats fly to the offering tree. Seven crows, one per soul.
- **How you get the lamp:** already built on Night 5 (ask the tree, take its candle, light the empty lamp in the cellar). Not changed.
- **Dev menu:** 8 tabs in story order. Removed: road charge, after cassette, +$25, use envelope, the second visit-info button.
- **Uploaded (shapes only, private):** Bats crows key 113111771066519. No pictures, no audio.
- **Checked in playtests:** holding E by hand, letting go early, no light, power off, outside the shop, the night ending in the middle, taking the key, Low graphics, Reduced flashing, phone-size screen. No errors.
- **Not checked:** how it sounds, two players, a real phone, a full Night 5 to 6 run by hand.
- **Backup:** ServerStorage.Backup_HolyLightBats_20261224.

## 2026-12-23 - Night Shift: the Holy Light candle is there for everyone (v1044)
- **Decision (yungpl4to):** from Night 5 the candle stands by the offering tree even if you never asked "Where is the Holy Light?". The question is a hint now, not a lock.
- **Why:** skipping one question on Night 5 meant certain death on Night 6.
- **Not changed (yungpl4to chose only the candle):** the lamp still goes away after you light it and comes back on Night 6. The empty lamp's text is the same.
- **Checked in Play, nothing asked:** no candle on Night 4, there on Nights 5 and 6. Took it with E, lit the lamp in the cellar, Holy Light in the hotbar on Night 6. No errors.
- **Backup:** ServerStorage.Backup_CandleNight5_20261223.

## 2026-12-23 - Night Shift: no more cars in the shop, every item in the hotbar (v1050)
- **The bug (yungpl4to's screenshot):** a customer's car stood in the shop aisle. The game counted how far the car had driven instead of measuring where it really was. If something held the car up, the count was wrong, it missed its parking spot and kept rolling through the front window.
- **Fix:** shop cars and fuel cars now measure their real place on the route and stop at the end of it. A leaving fuel car honks and waits up to 12 seconds if you stand behind it, then drives out forward.
- **Decision (yungpl4to):** every item you pick up shows in the hotbar: fuse, cellar key, candle, Holy Light, ritual key, tape, envelope, fuel can, flashlight.
- **Decision (yungpl4to):** no long hotbar. It stays 5 boxes. It only grows when you have more than 5 things, mostly on Night 6.
- **Hotbar rules:**
  - Key items use the empty boxes and never cost you carrying room. You can always pick up 5 normal things.
  - Key items can't be thrown away and you keep them when you die.
  - The candle's box becomes the Holy Light when the lamp is lit.
  - Spare batteries are a small number on the flashlight. The note has no box, it has its own key.
- **Replaces:** the v1044 line "the lamp still goes away after you light it and comes back on Night 6". Candle and lamp now stay in the hotbar from Night 5, and they give light in the hand without a battery.
- **Dev menu:** ITEMS, "Every key item (3 clicks)". The third click puts your own story back.
- **Code:** ReplicatedStorage.HotbarItems (names, icon angles), Systems.KeyItems (which key items you own), Systems.Carry (the boxes).
- **Checked in Play:** taking the ritual key after the manager turns into bats, the cellar key, the candle, lighting the lamp, the fuse out of the crate and into the breaker, 7 boxes at once, dying and coming back. Shop cars parked outside. A fuel car with a player behind it honked, waited and drove out. No errors in the console.
- **Checked without Play:** 317 made-up drives with cars being pushed or blocked, none ended in the shop. The old code failed 13 of 60.
- **Not checked:** picking up the tape by hand, opening the cellar chain and the steel door with the keys (that code was not changed), the number keys by hand, phone, two players.
- **Backup:** ServerStorage.Backup_CarsHotbar_20261223.

## 2026-12-23 - Night Shift: new scare sounds, the manager jumps in your face (v1050)
- **Asked by yungpl4to:** the jumpscare sounds are bad in every horror scene, the manager glitches when he comes for the money, and the $0 kill should be a sudden jump to the face with him talking.
- **The sounds, why:** the old hits were 95 to 98 % deep bass, so small speakers barely play them. Some took 0.7 to 0.95 s to get loud, so they came after the scare. One file was used in about 9 places. The chase loop was a scream.
- **The sounds, now:** hits from APM's "Horror Tools", loud within about 0.1 s. Growls are a bear, slowed down. The chase loop is a low rumble. All Roblox-licensed, nothing uploaded.
- **Silent kill:** the Lamplighter's own kills had no sound at all (the chase music stops as they begin). Now: a hit as he reaches your face, a rumble that rises while he pulls you in, a deep impact on the flash. Owner: SoulSceneClient, for all kill styles.
- **The glitch:** the manager could stand inside the register counter, because his code did not know the booth (it is in PinewoodStation, not NightShift_Map). He now looks for a free spot in both. He also no longer pops in: the screen goes black for a moment and opens on him.
- **The $0 kill:** he counts, stares, jumps the gap in 0.1 s, bares his teeth, then grins and says "Nothing. Not one dollar." in your face. Black. The death screen shows the same line (it used to say "The lights went out."). No new lines written.
- **Checked in Play:** the $0 kill at the register, the Lamplighter's kill from the ground and from the ceiling, the counter scare, the false scare, the hell scene, Ending B. No script errors. All new hits, growls and swells load. Free-spot check without Play: 527 of 530 (the other 3 are at the counter).
- **Not checked:** Dan's tape hit, the manager's bats hit, the real jumpscare, Ending A before hell, phone, two players.
- **Approved by ear (yungpl4to):** "Sounds good". New scenes use this same set.
- **Backup:** ServerStorage.Backup_ScareSounds_20261223 (old sources, with their paths).

## 2026-12-23 - Night Shift: the manager talks on Night 6, the Holy Light has its own box (v1055)
- **Decision (yungpl4to):** the Holy Light sits in a small premium box next to the hotbar and can't be held in the hand. You can only shine it when you are close to the manager. He talks before that.
- **Why he was silent:** his only Night 6 line was for players without the light. With it he just stood there. No words were ever written for that.
- **His lines (written by Claude from the Story Bible, yungpl4to can change them):**
  - "Three o'clock. And you're still standing."
  - "Your friend asked too many questions. So I asked him to help me carry something."
  - "I was the first one behind that counter. I'm still here because there's always a new clerk."
  - Only if you have the Holy Light: "Wait. What did you bring with you?"
  - Where: ServerScriptService > Story > ManagerNight6, LINES at the top.
- **The scene now:** he stops in front of you and says his lines. Walk away and he finishes the line, follows you and goes on. Then you have 20 seconds to use the light. No light, or too late: the old offering line and the Lamplighter.
- **The box:** gold, right of the hotbar, no number key. It glows when you are within 10 studs of him and he is done talking.
- **The lamp:** comes up in your hand only while you hold E, then goes back. What you held comes back into your hand.
- **Replaces:** "candle and lamp stay in the hotbar from Night 5 and give light in the hand" (v1050). The candle still does until the lamp is lit. The lamp doesn't.
- **Dev menu:** STORY 5-6, "He talks, then hold E" and "Bats now (no talk)".
- **Checked in Play:** the whole scene with and without the light, walking away while he talks, letting go early, 14 studs is too far, the fuse back in the hand after, taking the ritual key, waiting too long, lighting the real lamp in the cellar, the night ending while the light is on him. No script errors.
- **Not checked:** phone, two players, a full Night 6 by hand.
- **Backup:** ServerStorage.Backup_HolyLightBox_20261223.

## 2026-12-23 - Night Shift: new basement hints, and a photo of you at the pumps (v1055)
- **Why:** four of the seven basement papers still told the old story (four men and "a fifth"). Canon is the seven, the wish, the manager and Dan.
- **Decision (yungpl4to):** creepier and less clear. The papers hint, they never explain.
- **New texts:** torn letter (Dan, to you), photograph ("still here", the manager, never said), ledger (a wish, a vessel, granted), stained page (a fair warning about untying him, right before the choice), pinned photographs. Kept: wall scratch, maintenance log, scribbled note signed D.
- **Decision (yungpl4to):** the last pinned photo is the player, refueling a car, shot from behind. Each player sees their own avatar, on the wall and in the note. Drawn in the game, nothing uploaded.
- **Changed (yungpl4to, v1056):** big flat pictures an avatar wears (like "meme2") are left out of that photo. The avatar still wears them in the game.
- **Code:** texts in ReplicatedStorage.Story.Notes. The picture: Story.PumpPhoto + Story.PumpPhotoSet. On the wall: PumpPhotoClient (tag "PumpPhoto"). In the note: NoteReader (Photo = true).
- **Checked in Play:** all five notes open and the text fits, the photo on the wall and in the note, two of the notes at phone size. No errors.
- **Not checked:** a real phone, two players, reading them during a real night.
- **Backup:** ServerStorage.Backup_BasementHints_20261223.

## 2026-12-23 - Night Shift: what the new opening is about (nothing built yet)
- **Why:** the opening never says Dan is your friend, never shows the friendship, and the rain stops when the car is seen from outside.
- **Decisions (yungpl4to):**
  - Three memories of you and Dan growing up together: two boys playing in the woods, teenagers gaming, Dan leaving for his first night shift.
  - **New story fact:** Dan called you the night he vanished and you didn't pick up. The good ending's phone call answers it.
  - The memories play during the rainy drive, cut by the wiper.
  - The opening gets shorter: about 1:30 before the station tour (about 2 minutes now, by the script timings).
  - You didn't pick up because you were gaming: "I told myself: one more game."
  - Subtitles only. The first two memories from outside, the last one through your own eyes.
  - Dan wears a rust orange hoodie everywhere, also on the tape and on the chair on Night 6 (dirty and faded there). He is dark grey today.
  - Kept from the old opening: his profile page, the look at the missing poster. With those it is about 1:35.
  - All new lines are chosen.
- **Master prompt is in:** [[Night Shift - Opening Master Prompt]]. Rule from yungpl4to: inspect, plan, OK for each milestone, backup before every big change. Plan: [[Night Shift - Opening Build Plan]].
- **Correction:** the station is dry because the storm follows the night's clock, and that starts after the opening.

## 2026-12-23 - Night Shift: new opening, M1 built (storm, road, forest, station, v1064)
- **Decision (yungpl4to):** "Build M1", then OK to save it. Last version known from before M1: v1056.
- **Built:** new wet road with rails and poles, forest that gets denser, rain from the drive until into Night 1, reflections of the lamps on the wet ground, two dev buttons. Full report and pictures: [[Night Shift - Opening Build Plan]].
- **Side effects outside the opening:** Night 1 starts with rain already falling. The station lamps mirror on the wet ground all night.
- **Frame rate:** drive mostly 55 to 60 (was 58 to 60), outside shot 45 to 49 (was mostly 40 to 48).
- **Not checked:** a real phone, two players, a brand new save.
- **Open:** station lamps as they are, or all amber.
- **Backup:** ServerStorage.Backup_OpeningM1_20261223.

## 2026-12-23 - Night Shift: new opening, M2 built (bedroom, not saved yet)
- **Decision (yungpl4to):** "Build M2".
- **Built:** window with rain and forest next to the monitor, missed call from Dan at 11:42 PM, framed photo of you two, new lines, shorter scene (27 seconds). Full report and pictures: [[Night Shift - Opening Build Plan]].
- **Side effects outside the opening:** the good ending uses the same phone script and the phone's new place. Played after the change, it works.
- **Correction:** `storyboard.png` in the project was the wrong picture (a game screenshot). It is `storyboard.jpg` now, with the real four panels.
- **Open:** "Last active: 11 months ago" on Dan's profile does not fit "a year ago".
- **Backup:** ServerStorage.Backup_OpeningM2_20261223.

## 2026-12-23 - Night Shift: one photo in the bedroom, M2 saved, M3 built
- **Decision (yungpl4to):** keep the photo on the table, take the one on the wall down. M2 is fine, go ahead with M3.
- **Built:** memory 1. Two boys run through a golden evening wood, Dan laughs back at you and is gone behind a tree. Saved with M2 as v1077. Full report and pictures: [[Night Shift - Opening Build Plan]].
- **For now:** memory 1 plays from the dev menu only. It gets cut into the drive in M5, with the song.
- **Backup:** ServerStorage.Backup_OpeningM3_20261223. The wall photo is in Backup_OpeningM2_20261223.

## 2026-12-23 - Night Shift: sharper Lamplighter eyes, taller counter, tree deeper in the forest (v1080)
- **Decision (yungpl4to):** tree further into the forest, counter taller so crouching hides you, and he has to see you when you stand there or follow him home.
- **Why he missed you:** the counter glass blocked his sight. On the way home the code never let him catch anyone.
- **Eyes and ears:** he sees through glass, tree trunks block him. He hears walking within 16 studs and running within 30. Crouching is silent. Follow him home and he turns round, then takes you if you keep coming. Closer than 7 studs: at once.
- **Counter:** 0.55 studs taller, with everything on it. Crouching lowers the view 2.2 studs instead of 1.8, everywhere in the game.
- **Tree:** 25 studs deeper, with six new candles on the path. The deadly edge fog now leaves 24 studs around the tree alone.
- **Checked in Play:** seen standing at the register (forced and normal visit), hidden while crouched, found by his "remembers your hiding place" check, followed home running and walking, tree walk without fog, the old man's talk and sale, card and cash, cash drawer, both deliveries land on the counter. No errors.
- **Not checked:** making an offering, the Night 5 candle and the Night 6 scene at the new tree spot, standing still beside his path, phone, two players.
- **Backup:** ServerStorage.Backup_TreeCounterSight_20261223 (old scripts, and OldPlaces with every old position). v1077 to v1079 may hold half-finished parts of this. Last version before it: v1064.

## 2026-12-23 - Night Shift: he chokes you at the envelope visit (v1084)
- **Decision (yungpl4to):** when he catches you at the envelope drop, he chokes you and you die right there. No walking out and coming back crawling.
- **Why he came back:** the old scene let you go on purpose. He vanished, you had 8 seconds to hide, then he was sent back in to hunt. That part is gone.
- **Built:** one hand on the throat, lift, second hand, four squeezes, neck snap, black. Your eyes, then a side shot, then your eyes again. Death screen says "He found you. Next time, hide."
- **Changes the rules:** getting caught on Night 2 kills now too (it was only a warning). Confirmed by yungpl4to: keep it. With more players, only the one he found dies.
- **Checked in Play:** caught in the booth (Nights 2 and 3), caught at the pumps, revive after each (walking, hotbar, camera fine), no return within about 20 seconds, hiding on Night 4 still saves you. No new errors.
- **Not checked:** two players, phone, reduced motion setting, the sounds by ear.
- **Dev menu:** HIS VISIT, "Visit: only the choke".
- **Backup:** ServerStorage.Backup_ChokeKill_20261223.

## 2026-12-23 - Night Shift: the blackout hunt, he warns, chases and bangs (v1095)
- **Decision (yungpl4to):** he always warns you, then chases you. Two safe spots: the counter and the generator shed. Caught = you die, on Night 1 too. First grab hurts, second one kills. Start the generator while he is outside and he breaks in. Basement: a warning and a chase, no instant kill.
- **Built:** the full loop from lights out to lights on. Rules, numbers and lines: [[Night Shift - Blackout Hunt]].
- **Gone:** the real jumpscare kill from behind (the fake one stays) and the instant kill at the top of the cellar stairs. Ceiling runs, tentacle and lunge start on Night 4 now (was Night 2).
- **Found and fixed while testing:** on Nights 5 and 6 he ran so fast he circled the counter and never arrived. The midnight envelope visit could start in the middle of a blackout.
- **Checked in Play:** warning and chase (Nights 1 to 6), death in the open, counter (miss, first grab, second grab), door opened = he breaks in, generator started = he breaks in, gives up, comes back if you stay, head start on Nights 4 to 6, refuel after he leaves, lights on = he goes, basement, a customer in the shop when the lights die, revive. yungpl4to ran counter to shed on Night 3 by hand. No script errors.
- **Not checked:** two players, phone, the sounds by ear, a whole night played by hand on Nights 4 to 6, the Night 6 ending right after a hunt.
- **Dev menu:** BLACKOUT HUNT (fuel runs out, he grabs now, he gives up, basement stairs).
- **Backup:** ServerStorage.Backup_BlackoutHunt_20261223 (15 old scripts). Last version before it: v1084. v1090 is a half-finished state.

## 2026-12-23 - Night Shift: offering tree 15 studs further back (v1096)
- **Decision (yungpl4to):** push the offering tree back a little further. Memory 1 (M3) is OK, M4 may start.
- **Moved with it:** candle star, crows, his walking route on the envelope visit, the leaves and lantern effects, the manager's bats. Four new candles on the path.
- **Forest:** six trees stood in the way and went behind it. Nine new ones fill the gap, because the forest ended right there.
- **Fog:** the deadly edge fog now leaves the whole candle path alone, not only a circle around the tree.
- **Checked in Play:** no fog on the path or around the tree, prompt is on, crows sit on branches, his visit works from the new spot and hiding still saves you.
- **Not checked:** making an offering, the Night 5 candle, the Night 6 scene, phone, two players.
- **Backup:** ServerStorage.Backup_TreeBack_20261223 (old scripts, OldPlaces).
