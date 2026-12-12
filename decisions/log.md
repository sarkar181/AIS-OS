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
