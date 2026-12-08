---
type: checklist
status: backlog
created: 2026-11-30
---
# Night Shift - Roblox Standards Gaps

What the game still needs to meet what players expect from a Roblox game today. Backlog only: we do these after the M4 leftovers and the story line. Parent: [[projects/roblox/design-docs/Night Shift - Design Doc|Night Shift Design Doc]]

Ranked by how much it hurts if missing.

## Must have before publish (Jan 15)
- [ ] **Mobile controls.** Most Roblox players are on phones. Needs on-screen buttons for flashlight (F), crouch, battery swap (R), and Finish Checkout (Enter). The POS panel must be tappable and fit small screens. Test in the Device Simulator.
- [ ] **First-time tutorial.** The first 60 seconds decide if a new player stays. Guide the first customer step by step (pick up, scan, finish, change, receipt), then the generator refuel. No wall of text.
- [ ] **Saving (M5).** Cash, upgrades, nights reached, envelope answers, revive purchases. Session-locked DataStore, autosave, save on leave.
- [ ] **Settings menu.** Volume (music/SFX), camera sensitivity, graphics quality / low-detail mode, maybe a "reduce flashing lights" toggle (the new flicker + death scene).
- [ ] **Main menu.** Play, Settings, Credits. Cutscene skip lives here later.
- [ ] **Maturity questionnaire.** Horror = fear content. Fill in the Experience Questionnaire in Creator Dashboard before publish, or the game can be restricted.
- [ ] **Thumbnail, icon, description.** A strong thumbnail drives clicks more than anything else. Show the Lamplighter at the tree line with the lit station.
- [ ] **Performance on a low-end phone.** 1,600-part mart + 420 trees + many lights. Check memory and FPS with StreamingEnabled on a phone profile.
- [ ] **Exploit check on every remote.** Run an audit on Checkout, DevCommand gating, Monetization.

## Should have (v1 or first update)
- [ ] **Badges.** Survive Night 1, survive Night 3, first perfect checkout, caught by the Lamplighter, spot the disguised Lamplighter. Cheap, and players like collecting them.
- [ ] **Analytics funnel.** Track where players quit: tutorial step, night reached, cause of death. Tells you what to fix after launch.
- [ ] **Subtitles for sound cues.** Knocking, footsteps, the hum. Helps accessibility and phone players with sound off.
- [ ] **Leaderboard.** Most nights survived / most cash.
- [ ] **Clear end goal.** Set the final night (the story now has 5 nights and three endings: [[projects/roblox/design-docs/Night Shift - Story (The Failed Ritual)|The Failed Ritual]]).
- [ ] **Monetization beyond the revive.** Cosmetic or convenience passes (flashlight skins, uniform colors, extra battery slot). Avoid pay-to-skip-the-scare.

## Honest flag
- [ ] **Single player only.** The best-known Roblox horror hits are co-op, and playing with friends helps a game get recommended. Not for v1, but a 2-4 player co-op mode is the biggest growth lever for game #2 or a major update.
