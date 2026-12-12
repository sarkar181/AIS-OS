# Night Shift - Playtest Nights 1-5 (2026-12-10)

Links: [[Night Shift - Design Doc]] · [[Night Shift - Story (The Failed Ritual)]]

How: Night 1 played at real speed in Studio (tour, checkout, refuel, blackout, dawn). Nights 2-5 with dev skips: one chase death + Continue, one hide test, one Start Over, dawn skips. Server and client logs recorded every attribute change.

## Ranked fix list

### Must fix before publish
1. **No ending after Night 5.** Dawn on Night 5 goes straight into Night 6 (quota $90). The story doc plans 5 nights + 3 endings; the game is still endless. Decide: endless or ending. If ending: at least a simple "you survived 5 nights" screen + Ending B (the New Keeper) as a v1.
2. **CORRECTION 2026-12-10: wrong, the quota already has consequences (Systems.ManagerAudit): first miss = written warning, second miss = the manager kills you, $0 = he comes straight away. Night 1 on $2 was a first miss, so only the warning. Open question: is a warning on Night 1 enough?** Was: **Missing the quota does nothing.** Night 1 ended "Survived" on $2 of $30. The audit only fires when Earned is exactly 0. The quota is shown, but it has no consequence, so it isn't a goal. Pick one: fired / audit below quota, or a smaller reward.
3. **FIXED 2026-12-10: Night 1 starts at 100%, plus a "Generator low" toast below 25% every night.** Was: **Generator runs out too fast for a new player.** Drain is about 0.27%/s. The 60% start lasts about 3.7 min, so the station went dark at about 1:20 AM on Night 1, before the player understood refuelling. Nothing told me to refuel. Fix: start Night 1 at 100%, or halve the Night 1 drain, and give a "Generator low, get a fuel can from the back room" hint at 30%.
4. **FIXED 2026-12-10: "Talk to the manager at the front door [E]" objective until the talk starts.** Was: **No objective after the intro.** You spawn about 22 studs from the manager and only "Hold [X] to skip" shows. Add "Talk to the manager" (a marker or a hint line).

### Should fix
5. **FIXED 2026-12-10: on smaller screens the cash/quota box slides left of the POS panel while it's open.** Was: **POS panel covers the quota line** ("Tonight: $ / $30") at top right during checkout. Move one of them.
6. **FIXED 2026-12-10: warm hanging bulb over the rack (PinewoodMart.Lights.BackRoomBulb, tagged Powered so it dies in blackouts).** Was: **Back room by the fuel cans is pitch black** with power on. Players won't find the cans. Add a dim bulb or an emissive sign at the rack.
7. **Customers are default blocky avatars** with the stock face. They break the mood more than anything else on screen. Give them clothes, varied faces and skin tones (preset HumanoidDescriptions).
8. **Night 1 quota is barely reachable.** At most about $30 from 2 fuel customers × $15, plus 5 shop customers. One blackout and you miss it. Once #2 gives the quota teeth, lower Night 1 to about $20 or add a customer.

### Check again (could not confirm)
9. **FIXED 2026-12-10: confirmed. The open shed door's "Close" prompt sat 10.1 studs from the stop, outside the 9-stud mute radius. Now 14 studs, re-muted every tick, and each prompt is restored to its own state. Full tour tested.** Was: **Generator stop on the tour may stall.** There was a 45 s gap until the tour timeout; E may have hit the shed door's "Close" prompt. Retest by hand.
10. **NOT A BUG (2026-12-10): with both in range, the game shows "Take" when you look at the rack.** Was: **Prompt clash: BackDoor vs fuel can rack.** Seen once while the viewport wasn't rendering. Not seen again with rendering on. Retest by hand.
11. **Input after Continue.** After the second revive, the camera stayed Scriptable and my simulated keys did nothing. Raw input events didn't fire either, so this looks like a test harness problem. Retest by hand: die, Continue, then try to walk.

## Found while fixing (FIXED 2026-12-10)
- **New Game from a later save lost the manager.** The server decided at startup, before the save loaded, so he was removed for good. The shift then waited up to 600 s for him. Now the decision waits until the first player is through the menu and cutscene.

## What worked
- Tour, rules note, checkout (scan → FINISH → receipt), the perfect-sale bonus.
- Refuel loop: power returns about 3 s after refuelling and the Lamplighter leaves.
- Night 1 story beats: Silhouette, FloorKnock, Seven.
- Night 2 visit at 2:30 AM: spotted in the open, chased, caught. Death screen is clear.
- Continue (fake purchase): gets you up, generator to 60%, he leaves. "Used tonight" shows after.
- Start Over: back to Night 1, cash kept, no repeat tour.
- Night 3 hide test: he searched about a minute, left, and LampMemory went up.
- Night 4 visit came early (1:19 AM): difficulty ramps.
- Saving: Night, cash, asked questions and envelope state all persist.
- Quota rises 30 / 42 / 54 / 66 / 78 / 90.

## Not covered
- A full real-speed run of Nights 2-5 (skipped with dev keys).
- Phone. That test is yours.

## Regression pass (2026-12-10, after the fixes)
- CONTINUE on a Night 2 save: no manager, no leftover skip button or objective, shift starts on 60% fuel.
- New Game from a Night 3 save: manager back, objective shows, hides on Talk, Night 1 starts on 100% fuel.
- Full tour with the follow loop: generator stop only shows "Check generator"; all nearby prompts restored after.
- Blackout: back-room bulb goes dark, comes back after refuel.
- $0 at dawn on Night 2: audit, 30 s death screen, START OVER back to Night 1 (twice).
- Seen once, dev-key only: dying to the Lamplighter while forcing dawn with the dev key counted the night as survived. In real play the clock pauses during a death, so not a player bug.
- Console: no script errors.


## Night 2 playtest (2026-12-10, after the midnight visit + new questions)
Two rounds in Studio on a Night 2 save. Keyboard input often did not reach the game, so prompts were pressed with `InputHoldBegin` and crouch through the Crouch remote. Money from customers was stood in with `Economy.pay`.

### Fix list
1. **FIXED 2026-12-10: no flashlight after Night 1.** (FlashlightDrawer now follows Shift.Night: on any night past 1 everyone has it. Tested: Night 2 save = HUD row + F works; Night 1 = still in the drawer. Backup: ServerStorage.Backup_FlashlightDrawer_2026-12-10.) `Systems.FlashlightDrawer` checks `Shift.Night ~= 1` once at server start, before the save sets the night, so it always thinks it is Night 1. Anyone who CONTINUEs on Night 2+ has no flashlight (no HUD row) until they find the drawer again. Confirmed on Night 2 and Night 3. Night 3's survival answer says "carry light".
2. **Should fix: Night 2 questions are below the fold.** The tree menu shows 4 buttons; unasked Night 1 questions come first, so Night 2's (and its survival questions) need a scroll. Newest night first would fix it.
3. **Should fix: stale survival questions.** "What comes tomorrow?" still shows on Night 2 with "He comes at midnight", which is now past. Old survival questions could drop off after their night.
4. **Small: Customers script error.** `Systems.Customers` line 472 (`dropAll`, when a customer panics) parents an item that was already destroyed: "The Parent property of Item is locked". Skip items with no Parent.
5. **Check: asset 83631349304267 "not approved for the requester"** (6x during the visit). Not found in the place's properties or scripts, so it is built at runtime. Probably the other dev's upload. Ask them.
6. **Design note:** a wall note by the counter says "SURVIVOR? STAY IN THE LIGHT". Fine outside a visit, but it contradicts "the light won't save you" during one. Keep or reword.

### What worked
- Night 2 start: generator 57%, no manager, HUD "TONIGHT: $0".
- Visit at 12:00 AM sharp. CAM 01 motion at 12:03 (3 game minutes of warning). Visit over by ~12:38.
- Crouched behind the counter: Hidden for the whole visit, not found.
- Standing in the open: found as he came in, lunge, grab, dead in ~10 s.
- Generator ignored: ran dry ~1:20 AM, then he killed me in the dark (the Night 2 rule).
- Delivered envelopes: Put in $20 (from tonight's sales), Take, the next one in the pile unlocks.
- Tree on Night 2: menu lists Night 1 + Night 2 questions; the N2_Counter answer shows.
- Death screen: timeout = START OVER (Night 1, story wiped, cash kept). Dev fake revive continues the night.
- Dawn with $20 earned: Survived, Night 3 starts.

### Not covered
- Being found and escaping by breaking line of sight.
- Real customer earnings over a full Night 2.
- Save advancing to Night 3: the Studio save lock was lost (Team Create quick stop/start), so the save stayed on Night 2. Studio quirk, not a game bug.
