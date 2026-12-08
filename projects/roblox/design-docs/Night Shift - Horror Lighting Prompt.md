# Night Shift - Horror Lighting Prompt

Copy everything under "PROMPT" into a new AI session (Claude Code with the Roblox Studio MCP connected, place "horror demo phase" open in Studio). Related: [[Night Shift - Lighting Next Steps Prompt]], [[Night Shift - Design Doc]], [[Night Shift - Store Optimization Plan]].

Written 2026-12-02. Ship date for game #1: 2027-01-15.

---

## PROMPT

You are helping me make the lighting in my Roblox horror game **Night Shift** feel scarier (place: "horror demo phase", open in Studio). Right now the store reads as "a dim shop at night". I want it to read as "a small lit box in the dark, and something out there can see me". Work one milestone at a time. After each one: playtest, check the console for errors, take screenshots from the counter and from the back aisle, and tell me what changed and why it works before moving on. Tell me exactly where to click for anything I have to do by hand.

### What already exists (read before changing anything)

- **Map:** `Workspace.NightShift_Map.PinewoodMart` (store), `06_LightZones`, `07_Streetlights`, canopy lights under `PinewoodMart.Canopy`.
- **Lighting config:** `ReplicatedStorage.LightingConfig` holds every lighting value and has `apply()`. `ServerScriptService.Systems.LightingSetup` calls it once at server start. New numbers go here, never hard-coded elsewhere. Current look: `Ambient` rgb(34,40,40), `ExposureCompensation` 0, Grade saturation -0.4, contrast 0.25, pale green tint, Bloom threshold 2, grey-green Atmosphere.
- **Ceiling fixtures:** long hanging strip fixtures in `PinewoodMart.Lights` (dark metal box on two rods, one tube along the bottom). Warm yellowed tubes: `Config.Fluorescent` (light) and `Config.PanelColor` (tube). 6 are lit, 4 are dead on purpose (tube dull, no light, no tags, attribute `Dead`). `CounterPanel` (tag `CounterLight`) and `RegisterDownlight` keep the register readable.
- **Client lighting:** `StarterPlayerScripts.LightFlicker` is the ONE script that changes lamp brightness on the client: ambient flicker (`FlickerPanel` tag), low-fuel dimming in steps, Lamplighter-near stutter, hunt kills 1-2 panels, blackout "fighting" lamps, red emergency lights (`PinewoodMart.EmergencyLights`, tag `EmergencyLight`). Numbers in `LightingConfig.Reactive`, `.Flicker`, `.Emergency`. Extend this script, don't add a second one that fights it.
- **Power:** `ServerScriptService.Systems.Generator` owns blackouts (`Powered` tag: Enabled / Material). State on `ReplicatedStorage.Power` attributes `On`, `Fuel`, `MaxFuel`, `Stalled`. Never change Enabled/Material of `Powered` things from other scripts.
- **Shift:** `ReplicatedStorage.Shift` attributes `State`, `Night`, `Minutes`, `Paused`. `ServerScriptService.shiftclock` drives `ClockTime`.
- **Lamplighter:** appears in `workspace` as model `Lamplighter` only while visible. Attributes: `Feet`, `ClickId` (bumps on each hunting step), `CreakId`, `Reaching`, `RecoilId`. `ReplicatedStorage.DrainKill` changes Exposure/Ambient during a kill and restores them: don't break that.
- **Gameplay light:** `ServerScriptService.Systems.Light` decides what is "lit" from `LightZone` / `DarkZone` parts, not from real lights. The whole shop is one `ShopInterior` LightZone. Anything you make look dark is still "safe" unless I ask for a DarkZone.
- **Loading cover:** `ReplicatedFirst.LoadingCover` hides the Future-lighting warm-up (`LightingConfig.Startup`).
- **Budgets:** shadow-casting lights max 8 (currently 7: 4 ceiling, 2 canopy, back door). Phone-friendly: no per-frame server loops for visuals, client effects only.
- **Must stay readable:** checkout counter and register, the fridge (`PinewoodMart.DrinkFridge`), product faces on the aisle shelves, HUD.

### Colour: mix it where it helps

You may mix colours, it doesn't have to be one yellow everywhere. Real old stores are mixed: tubes age at different rates and outside light is a different colour. Rules:

- Keep a small palette: warm yellow tubes (main), 1-2 "old" tubes with an off tint (sickly green or faint pink, like aging fluorescents), cold blue moonlight outside, sodium orange canopy/streetlights, red emergency. Nothing else unless you ask me.
- Mixing must have a reason the player can feel: warm = safe-ish inside, cold = outside/danger, off-tint = something is wrong here.
- Per-fixture tints go in `LightingConfig` (for example `Config.FixtureTints` keyed by a fixture attribute), not hard-coded. `apply()` and `LightFlicker` must respect them.
- Check mixed colours after the Grade: the green tint and Neon glow shift tube colours (deep amber reads as yellow). Screenshot it, don't trust the RGB.
- The counter and fridge stay neutral enough that product colours read true.

### Milestone H1: Real darkness between the lights ✅ DONE 2026-12-02

Built: `LightingConfig` base values (profiles untouched): `Ambient` rgb(10,11,12) (was 34,40,40), `OutdoorAmbient` rgb(12,14,18), `EnvironmentDiffuseScale` 0.15, Grade contrast 0.35 / saturation -0.45, ceiling fixtures Brightness 5, Range 16, Angle 100 (tighter pools). New `Config.Vignette` + `StarterPlayerScripts.Vignette` (four edge UIGradients, DisplayOrder -1 under the HUD). Playtest: counter, register and lit shelves readable, back-left corner and back door black, no console errors. `DrainKill` not run, but it saves the current values and raises Ambient to its own floor during a kill, so a darker base is safe. Judge on a real phone; if too dark, raise `Config.Lighting.Ambient` first.

**Retuned 2026-12-02 (later) to match a target image** (readable grimy store, cold fluorescent): H1 went too dark (a black void at the counter). Now Ambient rgb(36,42,38), OutdoorAmbient rgb(18,22,32), EnvDiffuse 0.4, EnvSpecular 0.5, Exposure 0.2, Grade contrast 0.1 / saturation -0.25, Bloom 0.5 / threshold 2.5, Atmosphere density 0.4, DistanceBlur far 0.2 / focus 30 / radius 20, Blur 2, Vignette edge 0.55. Fixtures back to cold white-green (light 222,240,226, tube 205,222,208), Brightness 3.5, Range 18, Angle 120. The hanging fixture shape stays. Values follow the roblox-horror-lighting skill. Original brief kept below.

Goal: light comes in pools. Between and behind them it is properly dark, so the flashlight matters.

1. Drop `Ambient` and `OutdoorAmbient` close to black (start around rgb(10,11,12)). This is the single biggest horror lever: ambient is what lights the corners.
2. Re-balance the fixtures so the pools under them still read (raise `Fluorescent.Brightness` a little if needed, keep `Range` short so pools have edges).
3. Grade: a bit more contrast, slightly lower saturation. Keep the warm tubes reading yellow.
4. Add a soft screen vignette: a client ScreenGui with an edge-darkening ImageLabel, low `DisplayOrder`, `IgnoreGuiInset = true`, values in `LightingConfig.Vignette`. Roblox has no built-in vignette.
5. Check `DrainKill` still looks right with the darker base (it lifts Exposure/Ambient during a kill).

Done when: from the counter you see bright pools with dark gaps, the back aisle under the dead fixtures needs the flashlight, products near lit fixtures are still readable, and the kill scene still works.

### Milestone H2: Warm inside, cold outside

Goal: the store is a warm lit box; outside is cold and blue, so the windows feel like the dark is looking in.

1. Cold moonlight outside: blue-grey `OutdoorAmbient`, a cold Atmosphere colour, canopy and streetlights stay sodium orange as small warm islands.
2. Windows: from inside at night they should read mostly black with faint reflections, not show the lot clearly. Try glass `Transparency`/`Reflectance` on `PinewoodMart.Glass`, values in config.
3. Note: this replaces item 1 of Milestone 3 in [[Night Shift - Lighting Next Steps Prompt]] (that was written when the inside was cold green). Update that file to say so.

Done when: standing at the counter, the windows look like a black wall with a few cold shapes, and stepping outside feels colder than inside.

### Milestone H3: Lights that get worse as the night goes on

Goal: the building feels like it is failing. The player notices it without a HUD.

1. Slow "mains hum" drift: every lit fixture breathes a few percent brightness over several seconds, out of sync.
2. Night progress: as `Shift.Minutes` rises, the drift and flicker get stronger. Night 2+ starts worse than night 1. One random lit fixture per night dies for a minute, then comes back.
3. All in `LightFlicker`, numbers in `LightingConfig.Reactive` (or a new `Config.Decay`).

Done when: a full night (speed it up for the test) visibly degrades from start to end, and night 1 still feels calm at the start.

### Milestone H4: Fear cues before the scare

Goal: lights warn the player a moment BEFORE the Lamplighter does something, so tension builds instead of only jump-scares.

1. Lamplighter getting close (before the current 20-stud stutter): fixtures near it slowly dim and shift slightly colder for a few seconds. The anticipation is the scare.
2. A short client-side Grade change (a touch less saturation and colour) while it is within a bigger radius, tweened in and out, never snapping.
3. Blackout: emergency lights pulse slowly instead of being steady, and the first second of the blackout has the tubes fade out with an orange afterglow instead of cutting instantly.
4. Respect `DrainKill`: if it is running, don't touch Grade/Exposure.

Done when: with the Lamplighter walked toward the shop in a playtest, you can feel it coming from the lights alone, and blackouts feel like the power dying, not a switch.

### Milestone H5: One shadow moment

Goal: one place where shadows themselves are scary.

1. Use the last free shadow slot (7 of 8 used) for one low, angled light that throws long shelf shadows across the back aisle or the back door hallway.
2. Ask me before adding `DarkZone` parts under the dead fixtures (it makes those spots dangerous in gameplay, not just dark).

Done when: walking the back aisle, long shadows move as you pass, and the shadow light count is 8 or fewer.

### Rules

- One milestone at a time. About 5 steps, then verify. Show me screenshots before and after.
- Use `ChangeHistoryService` recordings so I can undo with Ctrl+Z.
- Every new number goes in `LightingConfig`. Client-side visuals only.
- Don't change gameplay scripts (Generator, Lamplighter, Light, Catalog, Customers) unless the milestone needs it. If it does, read the script first and tell me what you'll change.
- Archive, never delete: move old things to `ServerStorage` in a dated `Archive_...` folder.
- If Studio is in Play mode, stop it before editing.
- Phones: play once with Test > Device set to a phone each milestone. If it gets too dark on a phone screen, say so and give me the one number to raise.
- At the end of each milestone, remind me to save (File > Save to Roblox).

---

## Things I do by hand (not for the AI)

- [ ] Lighting > Technology = **Future** (scripts can't set it)
- [ ] Judge darkness on my real phone, not only the Studio window (screens differ a lot)
- [ ] Save the place after every session
