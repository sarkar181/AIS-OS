# Night Shift - Night 3 Tree Dance

Status: **built and tested 2026-12-12** (Studio version 609). The key itself is not built yet.

## The rule
- Night 2 tree question "How can I go below?" gives **K_Key** ("Watch the cameras. The key is where he dances. Take it when he leaves.").
- On Night 3 or later, the next time that player opens the CCTV, the Lamplighter is dancing in front of the **key tree** on **CAM 01**.
- Only that player sees it. It only plays while CAM 01 is on screen and the power is on. Switch away and it pauses.
- After about 26 s of dancing he stops, stares into the lens, turns and walks off toward the road, fading out.
- That saves **K_KeyTree** (the player saw where the key is). It never plays again for them.
- Leave the cameras before he is done: next time you look he dances again from the start.
- Missed Night 3 entirely? It carries on to the next night until seen, so the key is never unreachable.

## The dance
- Slow sway, hips dipping on each beat, upper body leaning against them.
- Left arm up with a limp, flapping hand. Lantern arm swings in a loop.
- Head rolls too far, and snaps hard to one side every few seconds.
- Every 6-9 s he stops dead and looks straight into the camera for 1-2 s.
- Body turns slowly on the spot, never fully away.

## Where
- `Workspace.NightShift_Map.04_Props.KeyTree`: a lone pine (a scaled copy of a forest tree) on a 6x5 dirt island with a concrete curb, at the road edge of the forecourt (4, 0, -46.5).
- It sits between the customer car lanes (in at x -15, out at x +24). Test: a customer car parked and left fine.
- `04_Props.KeyTreeSpot`: invisible part, his feet, facing CAM 01. Move both to move the dance.
- Why not the forest: on Night 3 the storm (Atmosphere density 0.74) blinds CAM 01 past ~58 studs. Forest trees across the road are 75-90 studs. Tested: invisible there, clear at 37-58.
- The offering tree is visible behind it on the feed, which ties the two together.

## Code
- `ServerScriptService.Story.TreeDance`: who sees it (player attribute `TreeDance` = seed), checks the end report, gives K_KeyTree. Remote `Remotes.TreeDanceDone` (refused under 12 s).
- `StarterPlayerScripts.TreeDanceClient`: the local puppet (ConductorPuppet) and the dance. Finds CAM 01 by where the camera is, so CCTVClient is unchanged.
- Not touched: the Lamplighter AI, CCTV scripts, LamplighterLocomotion.

## Dev menu
- Press **0**, click **Tree dance (CAM 01)**. (Was the ' key until 2026-12-12.)
- Always sets Night 3 (also down from Night 5), turns the power back on if it is out, gives K_Key, clears K_KeyTree, opens the cameras. Click again to replay.
- The shift must be running.

## Tested (2026-12-12)
- Quote: cameras open, he dances on CAM 01, clearly visible in the full Night 3 storm: pass.
- Full run: dance, stares, walk-off, server log "saw him dance at the key tree (K_KeyTree)": pass.
- Reopening the cameras after: no dance: pass.

## Open
- The key at the tree (and "Take it when he leaves": only after he walks off).
- A sound (music box / humming on the feed?).
- CCTV scares (silhouette) can still roll on CAM 01 during the dance.

## Changed 2026-12-12 (replaces the timing above)
- Plays from Night 2, the same night the player asks "How do I go down?". 30 s wait after asking, then the next time they open the cameras.
- About 16 s instead of 33: 10 s dance, 2 s stare, 3 s walk-off.
- Never during his visit, a hunt, or while his real body is within 70 studs of the key tree. A running dance is cut short.
- Dev menu: "Tree dance (CAM 01)" now sets Night 2. Backup: `ServerStorage.Backup_AskTriggers_2026-12-12`.
