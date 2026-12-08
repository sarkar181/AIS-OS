# Night Shift - Lighting Next Steps Prompt

Copy everything under "PROMPT" into a new AI session (Claude Code with the Roblox Studio MCP connected, place "horror demo phase" open in Studio). Related: [[Night Shift - Design Doc]], [[Night Shift - Store Optimization Plan]], [[Night Shift - Gas Station Remodel List]].

Written 2026-12-02. Ship date for game #1: 2027-01-15.

---

## PROMPT

You are helping me finish the lighting and look of the gas station interior in my Roblox horror game **Night Shift** (place: "horror demo phase", open in Studio). Work one milestone at a time. After each milestone: playtest, check the console for errors, take a screenshot, and tell me what changed before moving on. Explain why things work, not only what to paste. Tell me exactly where to click for anything I have to do by hand.

### What already exists (read before changing anything)

- **Map:** `Workspace.NightShift_Map.PinewoodMart` (store), `06_LightZones`, `07_Streetlights`, canopy lights under `PinewoodMart.Canopy`.
- **Lighting config:** `ReplicatedStorage.LightingConfig` holds every Lighting and post-processing value and has `apply()`. `ServerScriptService.Systems.LightingSetup` calls it once at server start. Add new lighting values here, never hard-code them in other scripts.
- **Ceiling lights:** 10 panels in `PinewoodMart.Lights` plus `CounterPanel`. SurfaceLights face down.
  - Tag `CeilingFluorescent` = normal panel light. Tag `CounterLight` = steady register light. Tag `FlickerPanel` (on 3 panels) = flickers via `StarterPlayerScripts.FluorescentFlicker` (client).
  - 2 panels are dead on purpose (no light, not tagged `Powered`).
- **Power:** `ServerScriptService.Systems.Generator` owns blackouts. Everything tagged `Powered` gets `Enabled = false` (lights, SurfaceGuis) or Material = SmoothPlastic (parts) when power is off. State lives on `ReplicatedStorage.Power` attributes `On`, `Fuel`, `Stalled`. Never fight the Generator: other scripts may change Brightness/Color, not Enabled/Material of `Powered` things.
- **Other scripts that touch Lighting:** `ServerScriptService.shiftclock` drives `ClockTime` during a shift. `ReplicatedStorage.DrainKill` raises Exposure/Ambient during a kill and restores them.
- **Lamplighter (the monster):** `ServerScriptService.Systems.Lamplighter` (+ `LamplighterModel`). Read it to find how to get its position and state (hunting, blackout).
- **Shadow budget:** max 8 shadow-casting lights in the whole place (5 ceiling panels, 2 canopy fixtures, back door light). Keep it at 8 or below.
- **Archives:** never delete. Move old things to `ServerStorage` in a dated `Archive_...` folder.
- **Gameplay areas that must stay readable:** the checkout counter and register, the fridge (`PinewoodMart.DrinkFridge`), the aisles (customers take products from `PinewoodMart.Products`).

### Milestone 0: Hide the bright flash at startup ✅ DONE 2026-12-02

Built: `ReplicatedFirst.LoadingCover` + `LightingConfig.Startup` (WarmupSeconds 3, FadeSeconds 1, MaxSeconds 15). Playtest: cover up at 1.9 s, gone at 4.7 s, no errors. Only revisit if phones still flash (raise `WarmupSeconds`). Original brief kept below for reference.

**The problem:** for the first few seconds of every playtest or join, the store is blown-out white, then it "settles" into the dark look.

**What we already proved (don't re-investigate):** no script causes it. Lighting values (Exposure, Brightness, Ambient, Grade) were logged every second from the start of a playtest and never changed. It's Roblox's Future lighting engine warming up: until it has built its shadow maps and indoor light data, the ceiling panels light everything with no occlusion. This can't be turned off with Lighting properties.

**The fix: a loading cover that hides the warm-up.**

1. Add a LocalScript in `ReplicatedFirst` (there is no loading screen yet; ReplicatedFirst is empty).
2. It immediately shows a full-screen black ScreenGui (`IgnoreGuiInset = true`, `DisplayOrder` above the HUD) and calls `ReplicatedFirst:RemoveDefaultLoadingScreen()`.
3. Simple text in the game's style, for example "NIGHT SHIFT" and "Clocking in...". No spinner graphics needed.
4. It waits for, in order: `game:IsLoaded()` (or `game.Loaded:Wait()`), the local player's character, then a warm-up delay so the lighting can settle.
5. Then it fades the cover out over about 1 second and destroys it.
6. Put the warm-up delay and fade time in `LightingConfig` (for example `Config.Startup = { WarmupSeconds = 3, FadeSeconds = 1 }`). The loading script reads it with `WaitForChild`, since ReplicatedFirst runs before everything else replicates.
7. Keep a hard timeout (about 15 seconds total) so a slow phone never gets stuck on a black screen.
8. Must not block gameplay scripts: it's only a GUI on top.

Done when: starting a playtest shows black "Clocking in..." first, then fades into the already-settled dark store with no white flash. Test it 3 times, including once with Test > Device set to a phone. If 3 seconds isn't enough on a phone, raise `WarmupSeconds` in the config.

### Milestone 1: Reactive lighting ✅ DONE 2026-12-02

Built: extended `StarterPlayerScripts.LightFlicker` (it already did fuel dimming and Lamplighter flicker) so one client script owns lamp brightness. `FluorescentFlicker` merged into it and archived in `ServerStorage.Archive_2026-12-02_ReactiveLighting` (with a backup of the old LightFlicker). New `LightingConfig.Reactive` (LowFuel 25%, 3 dim steps 80/60/40%, NearRadius 20, hunt kills 1-2 panels within 24 studs for 3-5 s) and `LightingConfig.Emergency`. `PinewoodMart.EmergencyLights` (front: ceiling inside the glass, back: wall above the door), tag `EmergencyLight`, not `Powered`, no shadows. Generator now publishes `Power.MaxFuel`. Fixed: the ceiling panel at (-8, 28) had no `Powered` tag and stayed lit in blackouts. Playtest: fuel 10% put panels at 60% with stutters, refuel back to 100%; blackout turned off 64/64 Powered lights and both red lights came on; Lamplighter at (-6, 22) stuttered panels within 20 studs and killed the 2 nearest, all back after it left; no console errors. Shadow lights still 8. Hunting is detected from its `ClickId` (each stutter-step), so no change to the Lamplighter script. All of this is visual only: `Systems.Light` (LightZones) still decides what is really lit. Original brief kept below.

Goal: lighting reacts to gameplay, so the player feels danger without reading the HUD.

1. **Low fuel:** when `Power.Fuel` drops below about 25% of max, ceiling panels dim in steps and `FluorescentFlicker` stutters more often. Back to normal when refueled.
2. **Lamplighter near:** when the Lamplighter is within about 20 studs of a ceiling panel, that panel stutters. While it hunts, 1 or 2 panels near it go dark for a few seconds. Lights come back when it leaves.
3. **Blackout emergency lights:** small red emergency lights over the front door and the back door. They turn ON when `Power.On` becomes false and OFF when power returns. They are NOT tagged `Powered`. No shadows.
4. All tunable numbers (fuel threshold, dim steps, radius, emergency light colour and brightness) go in `LightingConfig`.
5. Prefer client-side visuals (brightness/colour changes) driven by replicated attributes, so the server does no extra work.

Done when: forcing low fuel, a blackout, and the Lamplighter near a panel in a playtest each shows the right effect, power cuts still turn off every `Powered` light, and the console has no errors.

### Milestone 2: Colour accents

Goal: break the all-green look with small, motivated light sources.

1. **EXIT sign** over the back door (red or green, small glow, no shadows).
2. **Neon "OPEN" sign** in the front window, tagged `Powered` so it dies in blackouts.
3. **Register monitor glow:** a soft blue light from the screen on the counter.
4. Each one is at most 1 small light. Shadow budget stays at 8.

Done when: each accent is visible from the aisles, the counter is still the best-lit area, and blackouts turn off the OPEN sign but not the EXIT sign.

### Milestone 3: Outside light and air

1. A dim warm orange spill through the front windows from the canopy and streetlights (cold inside, warm outside).
2. Very faint dust particles drifting under 2 or 3 panels (ParticleEmitter, low rate, low transparency). Must be cheap on phones.

Done when: the windows show the warm-cold contrast and the dust is barely noticeable, not foggy.

### Milestone 4: Floor debris module (needs assets from me)

1. Write a ModuleScript that scatters debris (leaves, paper, wrappers) on the store floor with random rotation, size and density, heavier near walls and corners.
2. It takes templates from a folder (for example `ServerStorage.DebrisTemplates`) and puts the result in `PinewoodMart.FloorClutter`. No collision, no queries, no shadows.
3. Keep away from the walkway in front of the counter and the customer standing spots in front of the shelves and fridge.
4. Before writing it, tell me exactly which meshes I need to bring in (from Blender or the Creator Store) and how to put them in the templates folder. Do not use plain blocks as debris. They look cheap.

### Milestone 5: Walls and ceiling grime (needs textures from me)

1. Tell me which textures to make or find (rust and water streaks, grime near the floor, stained ceiling tiles, dirty window glass) and how to upload them (Asset Manager or Creator Dashboard).
2. Once I give you the asset IDs, apply them with Decals or SurfaceAppearance, plus a few missing ceiling tiles.

### Rules

- One milestone at a time. About 5 steps, then verify.
- Use `ChangeHistoryService` recordings so each change can be undone with Ctrl+Z.
- Do not change gameplay scripts (Catalog, Customers, Generator, Lamplighter) unless the milestone needs it. If it does, read the script first and tell me what you will change.
- Keep performance phone-friendly: shadow lights at 8 or fewer, no per-frame server loops for visuals.
- At the end of each milestone, remind me to save (File > Save to Roblox).

---

## Things I do by hand (not for the AI)

- [ ] Lighting > Technology = **Future** (scripts can't set it)
- [ ] Find a fluorescent buzz loop in the Toolbox (Audio) and paste its ID into `LightingConfig.Flicker.BuzzSoundId`
- [ ] Save the place after every session
- [ ] Milestone 4: debris meshes (leaves, crumpled paper, wrappers)
- [ ] Milestone 5: grime and rust textures

## After this: optimization schedule

| When | What |
|---|---|
| Every milestone | Quick check: shadow lights 8 or fewer, play once with Test > Device (phone emulator) |
| Mid-December | Structural steps in [[Night Shift - Store Optimization Plan]] (one MeshPart per shelf product) |
| Jan 5-8 | Final pass on a real phone: MicroProfiler, memory, loading time, streaming |
