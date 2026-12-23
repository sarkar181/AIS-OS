---
type: design-doc
status: draft
created: 2026-11-27
target-ship: 2027-01-15
---
# Night Shift - Design Doc

**Idea note:** [[projects/roblox/ideas/Night Shift|Night Shift]]
**Studio place:** Untitled Experience (placeId 112959320129329), to be renamed.
**Servers:** single-player (decided 2026-12-03, replaces the 1-4 co-op decision of 2026-11-30). Co-op parts already built (teammate revive, shared quota, spectate) still need cutting down to one player.
**Story:** [[projects/roblox/design-docs/Night Shift - Story Bible|Story Bible]] is canon (2026-12-20: the missing friend, the wish ritual, 2 endings). Older stories (The Failed Ritual, the Lamplighter Legend) are in `archives/`. Opening cutscene: [[projects/roblox/design-docs/Night Shift - Opening Cutscene Plan|Opening Cutscene Plan]]. Camera: first person; the protagonist is a fixed character.

## Core loop
1. Shift runs 11:00 PM to 5:00 AM. One shift = ~9 real minutes (1 game hour = 90 s).
2. Random tasks: serve customers (shop items or fuel), restock, refuel generator.
3. Generator burns fuel. No fuel = station goes dark = threat gets bolder.
4. Random night events, harder each night.
5. Survive to 5:00 AM: cash + XP.
6. Buy upgrades between shifts. Next night.

## The threat: the Lamplighter (designed 2026-11-27)
Full spec + reasoning: [[brainstorms/2026-11-27-lamplighter-design|Lamplighter design capture]]
Story and endings: [[projects/roblox/design-docs/Night Shift - Story Bible|Story Bible]] (2026-12-20). The current model (faceless, thin, empty hands, crawls) fits it.
- Who: the station's old night worker, caught in the dark decades ago. Wants the light and your place behind the counter. Light burns it.
- Look: ~10 studs, too thin, stooped, old station uniform + cap, name tag shows YOUR username, no face. No lamp in his hand (removed 2026-12-23), only a faint ember in his chest.
- Movement: Watching (head tracks you, never approaches while lit) / Creeping (moves when unseen, freezes when seen, new pose each time) / Darkness (stutter-step every 0.5s, never runs).
- Signature: Imperfect Mimicry. Rarely copies you (stop, turn, crouch, strafe), delayed and slightly wrong. Paranoia, not patterns.
- Light: flashlight on batteries pushes it back slowly, never defeats it. Signature visual: reaches a long arm toward the beam, fingers twitch, recoils, electrical crackle. Can intimidate in light, can only hurt in darkness. "Light is safety, not walls."
- Sound: no monster sounds. Forest goes quiet, switch clicks on stutter steps, rare false footsteps, rare slow jingle hum, reaching hum. All 3D. No distance meter.
- Catch: darkness only, 1.5s grab window (flashlight or light interrupts). Death: "Taking your place" scene, it stands where you serve, wearing your name tag. No scream.
- Escalation: N1 watch, N2 creep, N3 hunt + mimicry, N4+ bolder. Quiet 12-1 AM, peak 3-5 AM.
- Blackout rule (2026-12-19): the generator dying always brings him, 10-20 s after the lights go.
  - Night 1: he shows up close in the dark, stares, takes a few steps toward you. Can't kill. Leaves when the power comes back. Teaches "keep the generator fed" before it matters.
  - Night 2+: he hunts until the power is back. Spawns out of sight, walks toward you. Being seen does NOT make him vanish during a blackout. Only the flashlight pushes him back. Refueling the generator sends him away.
  - Replaces: N1 ignoring blackouts, and the glimpse-and-vanish rule applying during blackouts.
  - Built and tested 2026-12-19 (Systems.Lamplighter + SpawnLogic `hidden` option). See decisions log.

**Mind powers (2026-12-19):** see [[projects/roblox/design-docs/Night Shift - Lamplighter Mind Prompt|Lamplighter Mind Prompt]]. Built: Second Footsteps (N2+), Wrong Room (N2+), Name Tag (N2+, grows each night), Learned Route (N3+, 2026-12-20). Scare ladder (2026-12-20): tension x0.6/0.8/1.0 and random jumpscares 0/1/2 on Nights 1-3; Night 1's only face is the First Face after the 4:40 AM knocks. Next: Footsteps Catch Up, Receipt Prints Itself.

## Systems
| System | Who builds it | Milestone | Status |
|---|---|---|---|
| Map + lighting | Claude (with me reviewing) | M1 | todo |
| Interaction framework (prompts, doors, lights) | Claude | M2 | done 2026-11-27 |
| Shift clock + win/lose | **me** | M2 | done 2026-11-27 |
| Generator + power | Claude | M2 | done 2026-11-27 (tune drain after real-speed playtest) |
| Customers + orders | Claude | M3 | done 2026-11-27 (walk-in + fuel cars) |
| Inventory (server-validated) | Claude | M3 | done 2026-11-27; 2-slot hotbar 2026-12-10 (see below) |
| Night events | Claude | M4 | in progress: flicker done, knocking done 2026-11-30, silhouette = Peripheral Watcher done; random outage done 2026-11-30 |
| Lamplighter AI | Claude | M4 | mostly done 2026-11-29 (watch, hunt, mimicry, peripheral, death scene, sound; rig not yet the in-game hunter) |
| Economy + upgrades | Claude | M5 | todo |
| DataStore saving | Claude (I review every line) | M5 | todo |
| UI (menu, HUD, shop, end screens) | Claude | M6 | todo |
| Audio | Claude | M6 | todo |

### Hotbar (built 2026-12-10, rules changed 2026-12-23)
- 5 boxes at the bottom of the screen, Minecraft style. The selected box is what's in your hand.
- Every item you pick up shows there. The bar only grows when you have more than 5 things (mostly Night 6).
- Things you carry (at most 5): fuel can, envelope, flashlight, snack.
- Key items: spare fuse, cellar key, candle, ritual key, tape. They use empty boxes, never cost carrying room, can't be thrown away and stay when you die.
- The Holy Light has its own gold box right of the bar. It is never in your hand: it only comes up while you shine it on the manager, close to him. Spare batteries are a number on the flashlight. The note has its own key, no box.
- Switch: number keys, mouse wheel, tap a box (phone), d-pad left / right (gamepad).
- 5 carried things and you pick something up: it replaces the item in your hand. That item goes back where it came from.
- The generator needs the fuel can selected. The tree takes the envelope selected.
- Die: fuel can and envelopes go back where they came from. Flashlight and key items stay with you.
- Hidden during the intro, on the cameras and in the death scene.
- Code: `Systems.Carry` (boxes, server only), `Systems.KeyItems` (which key items you own), `ReplicatedStorage.HotbarItems` (names, icon angles), `StarterPlayerScripts.HotbarClient` (UI and input), icons in `ReplicatedStorage.HotbarIcons`. Dev menu (0), ITEMS: "Every key item (3 clicks)".

## Milestones
- [x] M1 (Nov 28 - Dec 4): Map. Status 2026-11-27: blockout, storefront, signs, lighting, 420-tree forest (user's pine, tall trunk) done; props in progress. Station, shop interior, pumps, parking, generator room, storage, forest edge, road. Lighting + fog.
- [x] M2 (Dec 5 - 11): Interactions, shift clock, generator. Play a full empty night.
- [x] M3 (Dec 12 - 18): Customers, orders, inventory. Earn cash.
- [ ] M4 (Dec 19 - 25): 4 events + Lamplighter. Can lose.
- [ ] M5 (Dec 26 - Jan 1): Upgrades, scaling difficulty, saving.
- [ ] M6 (Jan 2 - 8): UI polish, audio, mobile.
- [ ] M7 (Jan 9 - 15): Playtests, fixes, thumbnail, publish.

## Art pass (after M4, once layout is locked)
Decision 2026-11-27: go ahead with gameplay now, remodel later, so art isn't redone when the layout changes.
Keep as is: forest (user's pine), night lighting, layout, neon details.
Remodel in Blender:
- [ ] Shop building: real roof, window frames, door, wall trim
- [ ] Pumps + canopy as proper models
- [ ] Shelves, counter, cooler, register, coffee machine
- [ ] Generator shed + generator (player stares at it every night)
- [ ] Dead trees (same style as the pine)
- [ ] The Lamplighter
- [ ] Product items (chips, soda, coffee, batteries, fuel can)
- [ ] Flashlight in hand + arm "hold up" pose animation
- [ ] Player crouch pose animation (crouch currently = slower walk + lower camera)
- [ ] Fuel customer cars (several models)
- [ ] Customer NPC looks (clothing, faces) beyond the 3 color variants
- [ ] Desk clock

## v1 cut (honest scope)
In: 4 shop items + fuel, 3 customer types, 4 events (outage, knocking, flicker, silhouette), 6 upgrades.
Out for v1.1: security cameras, "unusual customer" + "forest movement" events, more customer behaviors.

## Upgrades (v1)
Better generator (slower burn), bigger fuel can, faster movement, stronger flashlight (range + push), stronger doors (hold longer), more storage slots.

## Out of scope (v1)
Multiplayer, multiple maps, pets, trading.

## Decisions
Log big ones in [[decisions/log]].
