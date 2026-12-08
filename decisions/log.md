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
