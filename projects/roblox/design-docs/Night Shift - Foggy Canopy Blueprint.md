# Night Shift - Foggy Canopy Blueprint

Goal: make the outside of Pinewood Mart (canopy, pumps, lot) look like the reference: dense blue-grey fog, a few mismatched fluorescent panels (green-white and amber) under a dirty concrete canopy, wet asphalt with puddles catching the light, the red PINEWOOD neon sign, a car's headlights cutting through the fog. And it must still look dark and moody on **low graphics** and on phones.

Related: [[Night Shift - Horror Lighting Prompt]], [[Night Shift - Full Optimization Prompt]], [[Night Shift - Lighting Next Steps Prompt]]. Written 2026-12-02.

Copy everything under "PROMPT" into a new AI session (Claude Code + Roblox Studio MCP, place "horror demo phase" open), or ask the current session to do it milestone by milestone.

---

## PROMPT

You are a senior Roblox environment artist and technical director helping me make the outside of my horror game **Night Shift** match a reference image: a foggy retro gas station canopy at night. Work one milestone at a time. After each: playtest, screenshot the same 3 views (under the canopy looking at the road, from the road looking at the canopy, the PINEWOOD sign), check the console, and tell me what changed and why. **Every milestone must be checked at graphics quality 3 and 10** (playtest > Esc > Settings > Graphics Mode: Manual). Tell me exactly where to click for anything I do by hand.

### What exists (read before changing anything)

- `ReplicatedStorage.LightingConfig`: every lighting value (Lighting, Grade, Bloom, Atmosphere, DistanceBlur, SoftBlur, Fluorescent, `FixtureTints`, Emergency, Vignette, Profiles). New values go here, never hard-coded. Now: Atmosphere density 0.4 grey-green, OutdoorAmbient rgb(18,22,32), Ambient rgb(36,42,38), Exposure 0.2.
- `StarterPlayerScripts.LightFlicker`: the only client script that changes lamp brightness (flicker, low fuel, Lamplighter, blackout). Lights tagged `Powered` are owned by `Systems.Generator` (Enabled/Material); never change those from other scripts.
- Canopy: `NightShift_Map.PinewoodMart.Canopy` (canopy parts, 2 vintage pumps `VintagePump_1/2`, hidden gameplay cabinets with `PumpDisplay` meters, `RemovableNozzle_1/2`). Canopy lights also in `NightShift_Map.Lights_Preview` (CanopyLight_E/W, BackDoorLight). Streetlights in `07_Streetlights`. Forest in `03_Forest` (420 meshes). Ground is a part called `Site` (no Terrain).
- Car customers: `Systems.FuelCustomers` builds the cars at runtime in `workspace.FuelCars` (Blender sedan in `projects/roblox/assets/vehicles/sedan`).
- Lamplighter gameplay uses `LightZone`/`DarkZone` parts (`Systems.Light`), not real lights. Don't move LightZones.
- Budgets: max 8 shadow-casting lights in the whole place (7 used). Phone-friendly, client-side visuals.

### Milestone F1: Fog that sells the scene (biggest win, cheapest) ✅ DONE 2026-12-02

Built in `LightingConfig`: Atmosphere density 0.55, offset 0.25, colour rgb(120,132,140), decay rgb(60,70,80), haze 2.5; OutdoorAmbient rgb(14,18,28); new `Config.Sky` (no stars, no moon) applied by `apply()`. DistanceBlur already 0.2. Playtest: the forest fades to blue-grey silhouettes, the canopy reads as a pool of light in fog; the Lamplighter at the tree line (~53 studs from the canopy) is a clear dark silhouette; the store interior only gets a faint softening at the back wall. Not yet checked at graphics quality 3 (F5). Original brief kept below.

1. Atmosphere (in `LightingConfig.Atmosphere`): Density ~0.55, Offset ~0.25, Color blue-grey rgb(120,132,140), Decay rgb(60,70,80), Glare 0, Haze ~2.5. The fog does most of the mood: it hides the forest edge, softens far detail and gives the lights a halo.
2. OutdoorAmbient a little bluer and darker, rgb(14,18,28). Sky: a dark overcast night skybox (no stars, no moon disc).
3. DistanceBlur: keep FarIntensity at or under 0.2 (above ~0.22 it jumps and looks wrong).
4. Check the Lamplighter still reads at the tree line (68-78 studs). If the fog hides it completely, lower Density a little: seeing it is the game.

Done when: from under the canopy the forest fades into blue-grey and the road disappears into fog, and the Lamplighter is still a dark shape at the tree line.

### Milestone F2: Canopy lights like the reference ✅ DONE 2026-12-02

Built: the 6 existing canopy lights (4 `CanopyFixture` panels + `Lights_Preview.CanopyLight_E/W`) tagged `CanopyLight` with a `Tint` attribute; new `LightingConfig.CanopyTints` (White, Green, Amber) applied by `apply()`: panels become Neon in the tint colour, lights take the tint. Left/road side cold (Green, White), right side Amber; the flickering one (Flicker attribute) kept; still 2 canopy shadows. `PumpAmbientLight` x2 now tagged `Powered` (they stayed on in blackouts). Sign `02_Primary.PriceSign` tagged `NeonSign`: deep red box frame replaced by thin neon tube outlines on both faces (old frame in `ServerStorage.Archive_2026-12-02_SignFrame`), red `SignGlow` PointLight, text Brightness 3 so Bloom picks it up, PINEWOOD lettering red, sign SurfaceGuis tagged `Powered`; values in `LightingConfig.Sign`. Playtest: mixed panels read like the reference, blackout turns off 18/18 lights + sign text and 8/8 neon tubes, all back after. Shadow lights 8/8 (a new `CoffeeStation.CoffeeStationLight` with shadows was added since F1, so there is no shadow budget left). Not verified by screenshot: the sign text from the road (capture lost camera control). Original brief kept below.

1. Under-canopy panels: flat rectangular Neon panels flush with the canopy ceiling (4 to 6), each with a downward SurfaceLight (Range 16-18, Angle 100-120). Mixed tints using the existing `FixtureTints` system: mostly cold green-white, 1-2 amber "old tube" panels, 1 flickering (tag `FlickerPanel`). Tag them `Powered` so blackouts kill them.
2. Shadows: at most 2 of these cast shadows (budget 8 total). The rest Shadows = false.
3. PINEWOOD sign: Neon red letters/frame + one PointLight (red, Range ~10, Brightness ~1, no shadows) so it tints the fog and the ground near it. Tag `Powered`.
4. Pillars and canopy underside: one concrete material with grime (see F3), not plain grey.

Done when: the canopy reads as a pool of mixed fluorescent light in the fog, and blackouts turn all of it off.

### Milestone F3: Materials that look real (MaterialVariants, not many textures)

1. Use **MaterialVariants** (MaterialService) for the big surfaces: `Asphalt_Wet` (dark, low roughness ~0.35 so lights make long highlights), `Concrete_Grimy` (pillars, islands, canopy), `Metal_Rusty` (bollards, canopy edge, trim). One variant is shared by every part that uses it, so it costs one texture set, not one per part.
2. Sources: free CC0 PBR sets (ambientCG, Poly Haven) at 1024 px. Tell me exactly which sets to download and how to make each MaterialVariant (MaterialService > + MaterialVariant, paste the 4 map IDs, set StudsPerTile).
3. Puddles: a few flat dark parts or decals just above the asphalt with very low roughness (Future shows the light reflections as streaks). Keep them under the canopy and near the pumps, where the light hits them.
4. Bollards stay yellow but chipped (Metal_Rusty variant tinted yellow).

Done when: the asphalt shows light streaks from the canopy panels at quality 10 and still reads as dark wet ground at quality 3.

### Milestone F4: Props and the car

1. Props from the reference, each a reusable model (same mesh = drawn in one batch): ICE freezer box, stacked tires, metal trash can, mop bucket and mop, a few bags of rubbish. Tell me which to make in Blender (my `projects/roblox/assets/` pipeline) and which to take from the Creator Store, with the quality bar: no low-effort or toy-looking models.
2. Car headlights: two SpotLights on the customer car (Angle ~45, Range ~30, warm white, Shadows off) plus small Neon lenses, created in `FuelCustomers` when the car is built. They cut through the fog like the reference.
3. Hoses: the vintage pumps already have a Beam hose; make it hang in a curve to the ground (Beam CurveSize) like the reference.

Done when: the scene has the reference's clutter without blocking the player's path to the pumps and cars.

### Milestone F5: Low graphics must stay dark (the "too bright on low" problem) ✅ DONE 2026-12-02 (quality 3 vs 10 checked by eye: looks good)

Built: less spill in `LightingConfig`: new `Config.Canopy` (canopy light Range 26 -> 22, CeilingBounce fills 0.4/12 -> 0.25/10, applied by `apply()`), ceiling fluorescents Range 18 -> 16. New `Config.LowGraphics` (Exposure -0.05, Ambient 26,30,28, EnvironmentDiffuse 0.2, Grade brightness -0.05, contrast 0.16) and `Config.applyGraphicsProfile(low)`. New client `StarterPlayerScripts.GraphicsProfile`: low = player's Esc graphics set by hand to 1-4, or a touch-only device on Automatic; Studio's Rendering Quality Level also counts for testing; re-checks every 2 s. Verified by numbers: normal profile restores 0.2 / 36,42,38 / 0.4 / -0.02 / 0.1, low profile applies the LowGraphics values; console clean. Screenshots not possible this session (the capture tool returns black once Studio has focus), so judge quality 3 vs 10 by eye. Original brief kept below.

Why it happens: at low quality levels Future lighting stops calculating proper shadows and spreads each light like a soft glow. Light leaks onto ceilings, walls and the whole lot, so the game looks flat and bright. Phones mostly run at low quality, so most players see this version.

1. **Less light, not darker settings.** Shorter `Range` on every light (each one spreads further on low), no overlapping ranges, fewer lights. Brightness down slightly. Check every change at quality 3.
2. **Let fog and the grade do the darkness**, not Ambient alone: Atmosphere density (F1) and the Grade (contrast, slight negative brightness) look the same on every quality level.
3. **Read the player's setting where possible:** a LocalScript can read `UserSettings().GameSettings.SavedQualityLevel`. When it's a manual low level (1-4), apply a "LowGraphics" profile from `LightingConfig.Profiles` on the client (lower Exposure, slightly lower ambient, lower light Brightness). When it's Automatic, the actual level can't be read: tune the base values so both ends work.
4. Test: quality 1, 3, 6, 10 at the same 3 views, plus Device Simulator with a phone. Show me all screenshots side by side.

Done when: quality 3 looks like a slightly softer version of quality 10, not a brighter one.

### Milestone F6: Performance pass

1. Shadow lights still 8 or fewer. No shadows on small lights, signs, headlights.
2. Props: identical meshes reused (batching). Small props CastShadow off, CanCollide/CanQuery off where not needed.
3. Textures 1024 or smaller; MaterialVariants instead of per-part textures.
4. Streaming radius covers the lot and tree line (Lamplighter 68-78 studs) but not much more.
5. Measure before/after with `rbx-scene-analysis` (triangles and draw calls at the 3 views) and FPS with Studio focused (Shift+F5).

### Rules

- One milestone at a time, about 5 steps, then verify. Screenshots at quality 3 and 10 every time.
- All lighting numbers in `LightingConfig`. Client-side visuals only.
- Don't change gameplay scripts unless the milestone needs it (F4 car lights in `FuelCustomers` does); read first and tell me what changes.
- Archive, never delete (`ServerStorage` dated `Archive_...` folder). ChangeHistoryService recordings for undo.
- Stop Play before editing. Remind me to save (File > Save to Roblox) after each milestone.

---

## Things I do by hand

- [ ] Download the PBR texture sets for F3 (the AI tells me which) and upload them (Asset Manager > Import)
- [ ] Judge F5 on my real phone, not only Studio
- [ ] Save after every milestone
