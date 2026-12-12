# Night Shift - Night 3 Road Crawl (2026-12-11)

## Rule (v2, 2026-12-11: stalk -> charge -> vanish)
- Nights 3-5. You are outside (not in the shop, shed or basement) with the torch off for 1.5 s, and you have been inside at least once tonight (everyone spawns on the forecourt; DevTools K counts as inside).
- **Stalk:** he crawls out of the trees where you are not looking (SpawnLogic.pick: dark, off screen or behind cover). Creeps toward you at 3.5 studs/s with random pauses. Holds at 16 studs. Freezes when anyone looks at him. Never steps into light: goes round it; stuck 4 s, he re-emerges somewhere else unseen. Max 90 s, or you go back inside: he slips away when nobody is looking.
- **Charge:** torch off and you step onto the road (or within 5 studs of it): he comes at 24 studs/s.
- **Vanish:** any torch beam on him, stalking or charging: he flinches (0.25 s) and is gone. 25 s cooldown. A torch that is only ON does not save you in a charge: you have to shine it at him. Crossing with the torch already on never starts a charge.
- **Kill:** he reaches 6 studs: body back to the brain hunting you; its soul kill finishes it. He stays on all fours until the kill.
- Refused while the brain is busy (chase, kill, delivery visit).
- v1 (charge on the road only, torch on = retreat) backed up as ServerStorage.Backup_RoadWatch_v1_2026-12-11.

## Weather
- `WeatherConfig.Nights[3]`: rain 0.8 at 11 PM, 0.9 at midnight, 1.0 at 1 AM. Distant thunder from the start, lightning from midnight. Starts full, no ramp.

## Crawl (CrawlGait)
- Fold in 0.45 s: spine first, then legs, then arms. Stand up in 0.7 s.
- Hips higher than shoulders, long arms reaching, elbows bent the wrong way, head cocked and locked on the target.
- Shapeshift: arms and spine stretched a little longer than a man's.
- Slow (5 studs/s): lateral crawl, limbs one by one. Fast (20+): gallop, hind pair then front pair, spine compress/stretch.
- Hands and feet placed by two-bone IK on a ground raycast. Limbs freeze mid-step when he stops.
- Lantern swings against the forearm.

## Files
- `ServerScriptService.Story.RoadWatch` (new)
- `ReplicatedStorage.Lamplighter.CrawlGait` (new)
- `StarterPlayerScripts.LamplighterLocomotion` (other dev's: crawl hook + Watch/Freeze override while crawling)
- `Systems.WeatherSystem` + `WeatherConfig` (per-night weather)
- Backups: `ServerStorage.Backup_*_2026-12-11*`

## Tested (Play, Night 3 save)
- Spawn on the forecourt, torch off 6 s: no stalk. Inside, then out: stalk after 1.9 s: pass.
- v2: stalk came out unseen, re-emerged when stuck at the light, crept in with pauses: pass.
- v2: beam on him while stalking at 26 studs: gone in 0.28 s: pass.
- v2: K key, charge on the road, beam at 13 studs: vanished, player alive: pass.
- Rain 0.81 at minute 8: pass.
- Torch off on road: he charges, kill runs: pass.
- Torch on at 9-12 studs: he retreats, player alive: pass.
- Crawl drawn from the first frame of the charge, hands plant at 0.2-0.5 studs: pass.

## Not done / open
- (done) Dev key: K = Night 3 road charge (replaced the old "Night 3 + blackout" key).
- From the animation brief: no crawl-specific lunge or grab. The brain's ritual kill stands him up for the grab. Changing that touches the AI (needs approval).
- After he reaches you the brain idles ~2.5 s before the kill starts (brain latency).
- Sharp turns: he turns at 8 rad/s, no special animation.

## Changed 2026-12-12: who he hunts
- Starts on Night 2 (was 3). Asked "Is it safe to cross in the dark?" = hunted from then on, every night. Not asked = safe until 1 AM each night, then hunted.
- Only the "when" changed in `Story.RoadWatch` (`FIRST_NIGHT`, `LATE_MINUTE`, `ANSWER_GRACE`). Movement, chase and kill are the same.
- Dev menu: "Road chase (asked)" and "Road at 1 AM (not asked)". Backup: `ServerStorage.Backup_AskTriggers_2026-12-12`.
