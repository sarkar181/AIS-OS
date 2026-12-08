# Night Shift - Full Optimization Prompt

Copy everything under "PROMPT" into a new AI session (Claude Code with the Roblox Studio MCP connected, place "horror demo phase" open in Studio). Related: [[Night Shift - Store Optimization Plan]] (the shelf product migration, M4 to M10, is part of this), [[Night Shift - Horror Lighting Prompt]], [[Night Shift - Lighting Next Steps Prompt]].

Written 2026-12-02. Ship date for game #1: 2027-01-15. Numbers below were measured in Edit mode on 2026-12-02.

---

## PROMPT

You are helping me optimize my Roblox horror game **Night Shift** (place: "horror demo phase", open in Studio) the way experienced Roblox studios do it: **measure first, fix the biggest cost, measure again, and never make it look worse.** The game must run smoothly on phones without losing the horror look. Work one milestone at a time. After each: playtest, compare numbers to the baseline, take the same screenshots as the baseline, check the console, and tell me what changed and why it helps. Explain the why, not only the what. Tell me exactly where to click for anything I have to do by hand.

Before you start, load these Roblox skills with `get_roblox_skill` and follow them: `rbx-perf-profiling` (MicroProfiler), `rbx-scene-analysis` (instances, memory, leaks), `rbx-device-simulator-lua` (phone testing).

### The quality rule (most important)

- Every milestone ends with **before/after screenshots from the same 3 camera spots** (behind the counter with the POS open, the left aisle looking at the back door, outside at the pumps), at **graphics quality 3 and 10**. Set it in the playtest: Esc > Settings > Graphics Mode: Manual > Graphics Quality.
- If a change is visible in a screenshot and I didn't ask for it, revert it or ask me first.
- Things that must never get worse: the lighting mood (pools of light, dark gaps, yellow tubes, red emergency lights), product readability on shelves and in the fridge, the Lamplighter's look and animations, UI text sharpness.
- Archive, never delete: move old things to `ServerStorage` in a dated `Archive_...` folder (or export to a file, see P7). Use `ChangeHistoryService` recordings so I can undo with Ctrl+Z. If Studio is in Play mode, stop it before editing.

### What we know (measured 2026-12-02)

| What | Now |
|---|---|
| Workspace instances | 6,194 (was 31,130 at the first audit) |
| BaseParts / MeshParts / Unions | 3,206 / 1,201 / 0 |
| Visible parts casting shadows | 1,771 (630 of them are shelf products) |
| Parts with CanTouch on | 1,380 |
| Parts with CanQuery on | 1,467 |
| SurfaceGuis + BillboardGuis / TextLabels | 345 / 642 (216 / 432 on shelf products, 58 / 122 on `AisleSignage`) |
| Lights / shadow-casting lights | 35 / 7 (budget 8) |
| Welds | 723 (612 on shelf products) |
| Shelf products (`PinewoodMart.Products`) | 522 products, 2,826 instances |
| `03_Forest` | 840 parts, 420 meshes (only 31 cast shadows) |
| ServerStorage | 30,564 instances (mostly backups) |
| Streaming | on, TargetRadius **1024**, MinRadius 64, PauseOutsideLoadedArea, Opportunistic |
| Post effects | Bloom, ColorCorrection (Grade), DepthOfField (DistanceBlur), Blur (SoftBlur Size 1), Atmosphere, Vignette GUI |
| Lighting | Future (set by hand), values in `ReplicatedStorage.LightingConfig` with Future/ShadowMap `Profiles` |
| Client per-frame code | RenderStepped: `FlashlightClient`, `PeripheralWatcherClient`, `DeathChoiceClient`. Heartbeat: `LamplighterAudio`, `LightFlicker` (returns early when powered), `POSClient` |
| Server loops | `Lamplighter` (0.1 s tick, raycasts), `Customers`, `FuelCustomers`, `Generator` (1 s), `NightEvents`, `shiftclock`, `AutoDoors`, `PeripheralWatcher`, `Flashlight`, `Register` |
| Last Studio playtest | **15 fps** behind the counter with the POS open. Graphics on Automatic, so Roblox drops quality and Future lighting goes flat and bright (ceiling lit, no shadows). |
| My PC | Acer Nitro 5, Ryzen 5 5600H, 16 GB, GTX 1650 |

Systems to know (read before touching): `ServerScriptService.Systems.*` (Generator owns `Powered` Enabled/Material, Light owns lit/dark rules via LightZones, Lamplighter, Customers, Checkout.Catalog/Register/ProductConfig), `StarterPlayerScripts.LightFlicker` (the only client script that changes lamp brightness), `ReplicatedFirst.LoadingCover`. Do not change gameplay behaviour.

### Milestone P0: Baseline (measure, change nothing) ✅ DONE 2026-12-02

Results are in "Baseline (P0, 2026-12-02)" at the end of this file, including the new milestone order. Original brief kept below.

1. Playtest in Studio and record: FPS (Shift+F5), frame time, and a MicroProfiler capture (Ctrl+F6) behind the counter with the POS open and 2+ customers in the store. Find the top costs: render (draw calls, shadows, post effects, transparency), scripts, physics, or UI.
2. Run scene analysis: memory by category, instance counts, textures and mesh memory, unparented or leaked instances after a full night.
3. Developer Console (F9): Memory tab totals (client and server), ScriptProfiler top 10 scripts.
4. Phone: Device Simulator with a low-end phone, same spots. Note FPS and memory.
5. Take the 3 baseline screenshots at quality 3 and 10.
6. Write all numbers into a "Baseline" table in a new section at the end of this file (`projects/roblox/design-docs/Night Shift - Full Optimization Prompt.md`).

Done when: I can see where the frame time goes, ranked, with numbers. **The next milestones are ordered by expected impact, but reorder them to match what P0 actually shows.** Tell me the new order before continuing.

### Milestone P1: Free wins (no visible change)

These are what top devs do first because they cost almost nothing to look at:
1. **CastShadow off** on parts too small or too hidden to cast a visible shadow: shelf products, items inside the fridge, shelf internals, signage, small props under 1 stud, anything always inside another object. Keep shadows on walls, shelves, counter, big props, the Lamplighter. Compare screenshots.
2. **CanTouch off** on everything no script listens to with `.Touched` (search all scripts for `Touched` first, and leave those parts alone).
3. **CanQuery off** on decoration that no raycast or ProximityPrompt needs. Check first: the Lamplighter's sky raycast and light checks, `Light.canSee` / `isWatching`, flashlight beam, mouse targeting, prompts.
4. **Meshes:** `CollisionFidelity = Box` (or Hull) on meshes the player never needs precise collision with. `RenderFidelity = Automatic` so small far meshes use lower detail.
5. Remove exact duplicate parts and invisible parts that do nothing (archive them).

Done when: screenshots match the baseline and the numbers (shadow casters, touch/query counts, frame time) went down.

### Milestone P2: Shelf products

Continue [[Night Shift - Store Optimization Plan]] milestones M4 to M8 (one MeshPart per slot, `ProductKey` attribute, no hitbox/weld/SurfaceGui). Follow that file's test checklist exactly.
- Why it is the biggest win: fewer instances, and many **identical MeshParts** (same MeshId + same texture) get drawn together in one batch (GPU instancing). 500 identical bottles can cost about as much as a few unique objects.
- Check why 396 product parts are unanchored. Welded to an anchored part is fine; free physics is not.

Done when: the plan's milestones pass and product instances are near one per slot.

### Milestone P3: Text and UI

1. `AisleSignage`: 58 SurfaceGuis with 122 TextLabels. Bake each sign into one texture (Decal or SurfaceAppearance) so it draws like a normal part. Tell me what images to make and how to upload them (Asset Manager), or use one shared atlas.
2. Remaining SurfaceGuis: lower `PixelsPerStud` where text is still sharp, set `MaxDistance` so far ones stop drawing.
3. HUD and POS: check they don't rebuild every frame (`POSClient` Heartbeat). Update only when values change.

Done when: GUI count is much lower and all text is still sharp at the 3 spots.

### Milestone P4: Lighting and post effects cost (keep the look)

1. Measure each post effect on/off in the MicroProfiler: SoftBlur (a full-screen pass for a barely visible effect), DistanceBlur (DepthOfField), Bloom, Atmosphere. Cut the ones that cost a lot and change little; screenshots decide.
2. Lights: keep shadow casters at 8 or fewer. Shorten `Range` where lights overlap. No shadows on fridge, sign or small lights.
3. Transparency: count transparent parts (glass, windows, fridge doors) the camera sees through at once. Overlapping transparency is expensive on phones.
4. Low-quality look: at graphics quality 1 to 3, Future lighting is flat and bright. Tune `LightingConfig` so the low-quality look is still dark (less light spill: lower Brightness/Range). Scripts can't read the player's actual quality level, so it must look good at both.
5. Optional: an in-game Graphics setting (Low/High) that turns off the most expensive post effects, defaulting to Low on touch devices. Ask me first; it adds UI.

Done when: frame time is lower at the counter, and the quality 3 and 10 screenshots still show the horror look.

### Milestone P5: Streaming

1. `StreamingTargetRadius` 1024 is far bigger than the map. Lower it to fit the playable area plus the tree line, so phones keep less in memory.
2. `StreamingMinRadius` must cover what gameplay needs instantly: the Lamplighter stands at the tree line 68 to 78 studs from the station center, so the player must always see it.
3. `ModelStreamingMode`: `Atomic` for models that must appear whole (fixtures, fridge, pumps), `Persistent` only for things client scripts need at all times. Check client scripts use `WaitForChild` or tag signals (`LightFlicker` already handles streaming).
4. Test: walk the whole map, check for pop-in, missing parts, and infinite yield warnings.

Done when: client memory is lower, nothing pops in where the player looks, no warnings.

### Milestone P6: Scripts

1. ScriptProfiler (F9 > ScriptProfiler) during a busy night. Fix the top costs only.
2. Client per-frame loops (`FlashlightClient`, `PeripheralWatcherClient`, `DeathChoiceClient`, `POSClient`, `LamplighterAudio`): each must return early when it has nothing to do (for example `DeathChoiceClient` when no choice is open). Prefer events and attribute signals over polling.
3. Server: `Lamplighter` tick (raycasts per player per 0.1 s), `Customers`, `FuelCustomers`. Cache things looked up every tick, no `GetDescendants` in loops.
4. Leaks: after a full night, check instance counts and connections didn't grow (customers, sounds, clones).
5. Don't change gameplay behaviour. Read each script first and tell me what you'll change.

Done when: script time is lower in the profiler and a full night plays the same.

### Milestone P7: Place size (ask me first)

ServerStorage holds 30,564 instances of backups. Players never download it, but it slows saving, loading in Studio and server start. Export old backups to `.rbxm` files in `projects/roblox/assets/backups/` (right-click > Save to File), confirm they open, then remove them from the place. **Needs my approval and a File > Save to Roblox first**, since it takes them out of the place.

### Milestone P8: Phone pass

1. Device Simulator: low-end and mid phones. Then my real phone (publish to a private test place if needed).
2. Check FPS, memory (F9 Memory on the phone), loading time (LoadingCover `WarmupSeconds`), and whether text and prompts are readable.
3. Textures: big textures on small props go down to 512 or 256 (looks the same at that size).

Done when: mid phones hold 30+ fps through a whole night, and the look holds up on a small screen.

### Rough targets (adjust after P0)

| What | Target |
|---|---|
| My PC, real Roblox player, quality 10 | 60 fps |
| Mid phone | 30+ fps, no memory crashes in a full night |
| Shadow-casting lights | 8 or fewer |
| Visible parts casting shadows | only the ones you'd miss |
| Product instances | about 1 per shelf slot |

### Rules

- One milestone at a time. About 5 steps, then verify with numbers and screenshots.
- Measure before and after every change. No "should be faster": show the number.
- Don't change gameplay scripts (Catalog, Customers, Generator, Lamplighter, Light, Register) unless the milestone needs it. If it does, read it first and tell me what you'll change.
- All lighting numbers stay in `LightingConfig`.
- At the end of each milestone, remind me to save (File > Save to Roblox) and update this file (mark the milestone done with the before/after numbers, like the lighting prompts do).

---

## Things I do by hand (not for the AI)

- [ ] Check FPS in the real Roblox player after publishing (Shift+F5), not only in Studio
- [ ] Play a full night on my real phone after P4 and after P8
- [ ] Approve P7 (removing backups from the place) after saving
- [ ] Make baked sign images for P3 if we go that way
- [ ] Save the place after every session

---

## Baseline (P0, 2026-12-02)

Measured in a Studio playtest on my PC, night 1, 3 customers in the store. Nothing was changed.

### The "15 fps" was Studio, not the game

| Check | Result |
|---|---|
| Game logic (Heartbeat) | **60 per second** |
| Frames drawn (RenderStepped) | 15 per second |
| MicroProfiler, client | 16.7 ms frames, mostly **Sleep**. GPU opaque pass ~0.8 ms, shadow casters ~0.5 ms |
| MicroProfiler, server | ~5 ms of work per frame, physics ~1.4 ms, steady 60 |

Studio draws only ~15 frames per second when its window isn't focused (the measurements ran while I was in the Claude app). The game itself has lots of headroom on this PC. Side effect: with graphics on Automatic, the throttled frame rate can also make Roblox drop graphics quality, which gives the flat bright lighting. **Real FPS must be checked with Studio focused or in the real Roblox player (Shift+F5).**

### Rendering per view (SceneAnalysisService)

| Spot | Triangles | Draw calls | Opaque | UI (world SurfaceGuis) |
|---|---|---|---|---|
| Counter | 205k | 164 | 202k / 75 | 1k / 84 |
| Left aisle | 375k | 353 | 368k / 36 | 6k / **312** |
| Pumps (outside) | **936k** | 404 | **929k** / 102 | 6k / **295** |

Reference: roughly 800k triangles and 600 draw calls is where most devices can hold 60 fps.
- **Draw calls are mostly UI**: world SurfaceGuis (216 product labels, 58 aisle signs, pump screens) are 75 to 88% of all draw calls in the aisle and at the pumps. Opaque geometry is only 36 to 102 draw calls, because identical meshes are already drawn in batches.
- **Triangles peak outside** (929k at the pumps), above the reference. Likely the forest (420 meshes), the car and the pumps. Not yet broken down per object.

### Other numbers

| What | Result |
|---|---|
| Unanchored parts (physics) | 566 (396 are shelf products) |
| Console | no errors |
| Memory | Studio reports 2.6 GB, but that's Studio plus client plus server plus plugins in one process, so it's not usable. Measure on the real client and a phone (F9 > Memory). Notable tags: Gui 132 MB, GraphicsTexture 109 MB |

Screenshots taken at the 3 spots (counter, left aisle, pumps) at Automatic quality, low fuel. Retake at quality 3 and 10 with Studio focused before P1 changes anything.

### New milestone order (based on the numbers)

1. **Measure real FPS by hand first**: Studio focused (click into the game window), Shift+F5, at the 3 spots. Then the real Roblox player after publishing.
2. **P3 (Text and UI) moves to first**: world SurfaceGuis are the biggest draw-call cost. Start with `AisleSignage` (58) and pump screens.
3. **P2 (Shelf products)**: removes the 216 product label SurfaceGuis and most of the 396 unanchored parts at the same time.
4. **New: triangles outside**: find what makes up the 929k at the pumps (forest trees, car, pumps) and fix it with `RenderFidelity`, simpler tree meshes far away, or streaming.
5. **P1 (free wins)**: still cheap and safe, lower impact than thought (the shadow passes cost under 1 ms).
6. **P5 (Streaming)**: mostly for phone memory.
7. **P6 (Scripts)**: server work is ~5 ms; only fix what a full-night ScriptProfiler run shows.
8. **P4 (Post effects)**: GPU is light on this PC; check on a phone before cutting anything.
9. **P7, P8** as planned.
