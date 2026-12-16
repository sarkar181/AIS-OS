---
type: design-doc
status: in progress (2026-12-10). M1 CCTV re-applied (2 feeds, motion warning; CCTV Stare moved to feed 1), M2 envelopes done, M3 delivery done, M4 hiding done, M5 memory + investigation + teasing done, M6 Nights 3-5 difficulty done. All six milestones built and tested in Studio.
created: 2026-12-10
---
# Night Shift - CCTV, Envelopes and Lamplighter Visits: Audit

Spec: "CCTV, Lamplighter Intelligence and Offering System" (pasted 2026-12-10).
Related: [[projects/roblox/design-docs/Night Shift - CCTV|CCTV]], [[projects/roblox/design-docs/Night Shift - Offering Questions|Offering Questions]], [[projects/roblox/design-docs/Night Shift - Story (The Failed Ritual)|Story]].
Read only. Nothing in Studio was changed for this audit.

> **Changed 2026-12-12:** he now comes disguised, and being seen starts a sleep paralysis scene instead of an attack. See `decisions/log.md`.

## 1. CCTV (exists, built 2026-12-09)
- `ServerScriptService.Systems.CCTV`: owns `OnCCTV`, prompt, exit remote, watchdog, event rolls.
- `StarterPlayerScripts.CCTVClient`: feeds, CRT screen, REC, clock, night, power %, usage bars, map, PC + touch + gamepad controls, clean exit.
- `CCTVClient.CCTVEvents`: the 4 camera-only scares (Milestone 3, not finished testing).
- `ReplicatedStorage.CCTV.CCTVConfig`: all settings.
- `Systems.Generator`: extra fuel drain while watching. `FlashlightClient`: aim fix while watching.
- Monitor: `CCTVSystem.CCTVMonitor` on the back counter, next to the cashier area.
- **Gap vs new spec:** 6 feeds instead of 2. No movement-detection warning. Map instead of a 2-button panel.
- **Reuse:** almost everything. Going to 2 feeds is mostly config: remove the `Feed` attribute from 4 cameras, re-aim 2.
  - CAM 01 FRONT / PUMPS = Camera_05 (already on the pumps) re-aimed to also take in the road approach.
  - CAM 02 BACK ENTRANCE = Camera_08 (back door) re-aimed to take in the shed path.

## 2. Lamplighter AI (exists, large)
- `Systems.Lamplighter` (48 KB, the brain): sightings, night rules, flashlight push-back, doors (`Doors.set`), pathfinding, `inShop`, kill rules.
  - Night rules: N1 watch only. N2 kills only with the generator dead. N3+ kills anywhere dark.
- `Lamplighter.ConductorAI`: states PATROL, STALK, FREEZE, SLOWLOOK, SEARCH (walks to `LastKnownPosition`), HUNT, SPRINT, KILL.
- `Lamplighter.ScareDirector`: every random scare, tension, gap rules. `SoulExtraction` / `LamplighterKill`: the catch.
- Clients: `LamplighterLocomotion` (uncanny walk), `ConductorPeripheral`, `ScarePresentation`.

| Spec state | What exists |
|---|---|
| OBSERVE | PATROL + FREEZE at the tree line (68-78 studs) |
| APPROACH | partial: STALK / HUNT walk in, doors open. No "pick front or back entrance" visit |
| INVESTIGATE | SEARCH to last-known position. No sound input |
| SEARCH (hiding spots) | missing |
| REPOSITION | hide/show when unseen exists |
| WITHDRAW | missing as a visit ending |
| Memory (hiding, routes, noise, generator) | missing. Only last-known position |

## 3. Envelopes and offering (exists, different design)
- `Story.Offerings`: ONE counter envelope. [Q] puts in $5 of tonight's earnings (counts against the quota). Tree [E] opens the menu. Price ladder $10, $15, $20, $30 per night. Leftover lost at 5 AM.
- `Story.QuestionBank` (18 questions), `Story.StoryState` (K_ / F_ flags, names, asked), `OfferingClient` (menu + whisper).
- `Systems.Carry`: one held item, server-owned. Only `FuelCan` today.
- **Gap:** no physical pickup envelopes, no fixed amounts, no consumed-state tracking, no shed or coffee envelope.
- **No coffee drawer exists.** The coffee station is counter + machine only. The only drawer is `FlashlightDrawer` at the counter. A drawer has to be added (or use that one).

## 4. Hiding (missing)
- No hiding system anywhere. New: a counter hide spot (prompt, crouched camera, controls off, exit), built like the CCTV lock (same control and prompt pattern).

## 5. Economy and saving (exists, solid)
- `Systems.Economy`: cash, tonight's earnings, quota. `Systems.ManagerAudit`: $0 earned at 5 AM = death.
- `Systems.PlayerData`: session lock, schema 1, additive reconcile, fenced saves. Saves Cash, Night, Story, ReviveTokens, Purchases.
- New saved fields (envelopes found/used, deliveries done, offering history, AI memory) are additive. `reconcile` adds them without a migration.
- START OVER wipes the story. Envelope and delivery state must be wiped with it, or deliveries will be skipped on the replay.

## 6. Files

**Change**
- `Systems.CCTV`, `CCTVClient`, `CCTVEvents`, `CCTVConfig`: 2 feeds, detection warning, 2-button panel, events re-targeted.
- `Story.Offerings`, `OfferingClient`: envelopes as the only money source; one envelope = one offering.
- `Systems.Carry`: an `Envelope` item type.
- `Systems.Lamplighter` + `ConductorAI`: the visit mode (approach, deliver, search, withdraw) and memory.
- `Systems.PlayerData` template: the new fields. `StoryState.reset`: wipe them too.
- `Systems.DevTools` + `DevToolsClient`: a dev key per feature.

**New**
- `Story.Envelopes` (server): the 7 envelopes, spawn points, pickup, consumed state, dedupe.
- `Systems.Hiding` + `HidingClient`: the counter hide.
- `Lamplighter.Visit` (module): the Night 2-5 delivery run, plugged into the brain.
- `Lamplighter.Memory` (module): hiding counts, entrance use, noise and generator events, sightings.
- A `Noise` signal (generator refuel, doors, running). Nothing makes noise for the AI today.

## 7. Risks
1. **Your other dev.** They're on world scares: StoryDirector, NightEvents, ScareDirector, maybe the Lamplighter. Milestones 3-6 live inside `Systems.Lamplighter` and `ConductorAI`. Two people editing that 48 KB script at once will overwrite each other. Agree who owns it before Milestone 3.
2. **Offering design change.** The decided design (2026-12-09) pays from tonight's earnings, and the $0 manager death depends on that. The new spec separates them. The manager rule stays (it only checks earnings), but "spending it all on the envelope" stops being a way to hit $0.
3. **Question count.** 7 envelopes = 7 questions in the whole game if 1 envelope = 1 question. The ending design needs about 12 (Seventh Sin needs 3 tree names + K_Reverse + K_Cage + K_Breaker). Envelopes need amounts that buy more than one question, or the ending table has to change.
4. **CCTV Milestone 3 events.** 2 of the 4 (behind you, delayed feed) need the store camera, which the 2-camera spec removes. Either keep them on the remaining feeds or drop them.
5. **Night 1 silhouette overlap.** StoryDirector already has a Night 1 silhouette beat at 12:30 AM and the brain's 2-3 sightings. Adding a CCTV one makes 3 similar scares in one night.
6. **Kill rules.** N2 currently can't kill unless the generator is dead. A failed hide on N2 needs a non-lethal outcome (chase and escape) or the rule changes.
7. **Monitor placement.** Spec says "at the cashier area". It's on the back counter behind the till now. Fine unless the hide spot and the monitor should be one place.

## 8. Milestone order (as asked)
1. Two CCTV cameras + movement warning.
2. Three starting envelopes + offering from envelopes.
3. First controlled delivery on Night 2.
4. Hiding behind the counter + safe detection (escape chance).
5. Memory + investigation.
6. Nights 3-5 difficulty + saving everything.

Test after each, report, wait for approval.

## 9. Decisions needed before Milestone 1
- Drop to 2 feeds and remove the 4 others from the monitor? (spec says yes)
- Keep the "behind you" and "delayed feed" scares on the 2 remaining feeds, or drop them?
- Before Milestone 2: envelope amounts, and whether one envelope buys one question or a dollar amount on the ladder.
- Before Milestone 3: who owns `Systems.Lamplighter` while your other dev works on scares.
