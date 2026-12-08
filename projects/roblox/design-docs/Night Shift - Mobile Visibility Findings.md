---
type: design-doc
status: findings 2026-12-05, fixes not started
created: 2026-12-05
---
# Night Shift - Mobile Visibility Findings

From yungpl4to's real-phone screenshot (2026-12-05): "too dark and no visibility". Part of [[Night Shift - Mobile Plan]].

## What the screenshot shows
- The store is nearly black. Only the ceiling tubes read; the shelves, counter and floor are mud.
- The HUD covers about a third of the top-left: three bars, all at "fine" values, still with keyboard hints ([F], [SHIFT]).
- "NIGHT 1" sits on screen the whole time. "Hands empty" is a big pill in the bottom centre.
- The touch buttons are the **old** layout (Note sits in the arc). The phone is running the last published version, so none of today's mobile fixes are on it yet.

## Why it is so dark on phones (in order of impact)
1. **Our own code darkens phones on purpose.** `GraphicsProfile` puts every phone on Automatic graphics into the "Lowest" tier. That tier was made for low-graphics PCs, where lights spread into a flat glow. On a phone it stacks four darkening layers:

   | Setting | PC (Normal) | Phone (Lowest) |
   |---|---|---|
   | ExposureCompensation | +0.15 | -0.26 (about 25% darker overall) |
   | Ambient | 36,42,38 | 16,20,18 (about half) |
   | Every lamp | x1.0 | x0.8 |
   | Contrast | 0.14 | 0.22 (crushes the dark parts) |
   | Fog end | none | 74 studs |

2. **Phones render at low quality.** Local lights are weaker and fewer, with a shorter draw distance. Forum reports (not official) say SpotLights don't show below graphics level 5.
   - Our SpotLights include the **register light** (the most important lit spot) and the **flashlight beam**.
   - If those reports hold on your phone, the flashlight barely works there.
3. **Two vignettes plus film grain.** `Vignette` and `FilmFilter` both darken the screen edges, and on a small screen that eats most of the picture.
4. **My earlier phone tests were misleading.** The Studio Device Simulator only changes the screen size. Studio still renders at quality 21, the maximum. I tried switching Studio to quality 3, but screen capture times out at that level, so I couldn't see the true phone look. Your phone is the real test.

## What other horror games do
- **Brightness calibration.** Games that rely on darkness show a calibration screen ("turn it up until the symbol is barely visible"), because the developer can't control the player's screen. Frictional Games (Penumbra) points out that gamma, contrast and brightness all affect each other. ([Unity forum](https://discussions.unity.com/t/led-vs-lcd-monitors-brightness-issue/592681), [Frictional Games](https://frictionalgames.com/?p=637), [PC Gamer](https://www.pcgamer.com/be-honest-do-you-crank-up-the-brightness-slider-in-horror-games))
- **Roblox has no gamma setting for players,** so games build their own with ColorCorrection brightness on the client. ([DevForum](https://devforum.roblox.com/t/gamma-correction-on-roblox/2578153))
- **Darkness comes from contrast, not from lowering everything.** Remove fill light where you want uncertainty, but keep the silhouettes, landmarks and interactable items readable (keys, switches, notes). Rim and background lights make silhouettes pop when a key light gets lost. ([GDC 2018 level lighting recap](https://www.blog.radiator.debacle.us/2018/03/gdc-2018-how-to-light-level-slides-and.html), [small-budget horror guide](https://www.positioniseverything.net/make-a-convincing-horror-game-on-a-small-budget-lighting-fog-and-smart-asset-choices/))
- **Fog separates silhouettes from the background** (Left 4 Dead), and **light steers the player** to where they should go. ([L4D notes](https://www.patreon.com/GameDesignerNotes/posts/left-4-dead-161836386), [Bloody Disgusting](https://bloody-disgusting.com/news/3227846/horror-declassified-a-look-at-lighting-in-horror-games/))
- **Minimal, auto-hiding HUD.** Dead Space shows 3-4 pieces of information at most, built into the suit. Others (Metro) hide a stat until it changes. ([Game Developer](https://gamedeveloper.com/design/video-designing-i-dead-space-i-s-immersive-user-interface), [Gfinity](https://www.gfinityesports.com/article/the-unsung-hero-of-dead-space-why-diegetic-hud-design-is-crucial-for-ultimate-immersion))
- **Other developers hit the same Roblox problem:** "fine on PC, too dark on mobile". The fixes they report are client-side lighting values per device and higher ambient. ([DevForum 1](https://devforum.roblox.com/t/game-is-darker-on-mobile/2806476), [DevForum 2](https://devforum.roblox.com/t/dark-lighting-on-mobile/4192167), [SpotLight under level 5](https://devforum.roblox.com/t/spotlight-not-showing-on-lower-than-5-graphics/1675183))
- I couldn't confirm whether Doors or Pressure have brightness sliders. The searches didn't find one.

## Fix plan (proposed, one at a time, your OK on each)
| # | Fix | Where | Size |
|---|---|---|---|
| A ✅ | **Phone lighting tier.** Done 2026-12-05, see below. Stop darkening phones. Lift ambient back to about the PC value, exposure about +0.2, lamps x1.1, softer contrast. The mood stays from the dark gaps between light pools, not from dimming everything. | `LightingConfig.QualityTiers` (values only) | small |
| B | **Brightness slider plus a first-night calibration card** ("raise it until the hand print is barely visible"). Client-only, saved per player. | new client script + small UI | medium |
| C | **Phone-safe gameplay lights.** Give the register a SurfaceLight that works at any quality. Give the flashlight a stronger near glow on low graphics, in case the beam doesn't render. | `LightingConfig`, `FlashlightClient` | small |
| D | **One vignette on phones.** Turn off FilmFilter's vignette on short screens and lighten the grain. | `FilmFilter` | tiny |
| E | **Quiet HUD.** Hide the bars while they're full and not changing, show them when they change or run low. Fade NIGHT 1 after a few seconds. Hide "Hands empty". Make the HUD smaller on phones. | `HUDController` | medium |

## Fix A result (2026-12-05)
- New tier `LightingConfig.QualityTiers.Mobile`:
  - Exposure 0.25 and ambient 42,48,44, both a bit above PC.
  - Lamps x1.1, contrast 0.08.
  - Classic fog from 12 to 130 studs.
  - The PC grade tint.
- `GraphicsProfile` sends touch-only devices on Automatic or graphics 1-5 to "Mobile" (before, they went to "Lowest"). A phone set to graphics 6+ gets the PC tiers, since it renders well. PCs are unchanged.
- Tested in Play:
  - PC still gets "Normal" (exposure 0.15).
  - The Mobile tier applied by hand on the A06 simulator: the back wall, the door, the counter and the notice board read clearly, while the corners and the window stay dark.
  - No errors.
- Not tested: the routing on a real phone. Studio can't be set to Automatic graphics, so it always reports graphics 10. The real phone after publishing is the test.
- Backups: `ServerStorage.LightingBackups_2026-12-05_MobileTier`.
- If it's too bright on the phone, lower `Mobile.Lighting.ExposureCompensation` in 0.1 steps. If it's still too dark, raise `Ambient`.

## Need from you
- **Publish first** (File > Publish to Roblox), then on the phone:
  1. Turn the flashlight on. Does a beam appear on the floor?
  2. Check Esc > Settings > Graphics. Is it on Automatic or a number?
- These two answers tell us whether C is urgent.
