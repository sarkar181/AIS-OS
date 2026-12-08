# Night Shift - Performance Audit 2026-12-04

Phase 1-2 of the performance brief: the measured baseline plus a fix list. The user approved going ahead on 2026-12-04. What changed is in "Fixes applied" at the bottom.

**Correction after the first draft:** Roblox's scene-analysis guide says shadow-pass triangles should not be counted against the 0.8 M / 600 draw-call reference. They are engine work, not scene content. Without shadows the store is within range (see the table). Items 1 and 2 below are cheap wins, not the cause of lag.

Related: [[Night Shift - Store Optimization Plan]], [[Night Shift - Full Optimization Prompt]], [[Night Shift - Thunderstorm System]]

## How it was measured

- Studio Play Solo, full storm forced on, shift running at minute 41, one customer active.
- Server: Heartbeat timing, network send rate, replication counters.
- Client: frame time over 5 s and SceneAnalysisService triangle and draw-call counts at 4 camera spots.
- One MicroProfiler capture on the client.
- Test switches used: `IntroConfig.PlayInStudio = false` (now back to true), `TestFullStorm` on the server (runtime only, gone after Stop).

## Read this first: client FPS in Studio was not trustworthy

- Client frame time was a flat 67-74 ms (about 15 fps) at every spot.
- Turning off the one shadow light, GlobalShadows and all 4 post effects changed it by under 3 ms.
- The forest view draws 10x fewer triangles than the store but ran at the same 15 fps.
- The MicroProfiler showed engine frames of about 15 ms with workers mostly asleep.
- Conclusion: Studio was throttling its framerate because it was a background window during the test. These fps numbers say nothing about the game.
- **What you need to do:** take the real fps baseline yourself, with Studio focused. Steps are at the end.

What is still valid: triangle counts, draw calls, instance counts, server timing and network. Those do not depend on window focus.

## Baseline numbers

### Server (valid)

| Metric | Value | Comment |
|---|---|---|
| Heartbeat avg / p99 / max | 16.7 / 19.0 / 33.0 ms | Healthy. Locked to 60 Hz. |
| Physics | 60 fps | Healthy |
| Network send, steady | 1-9 KB/s | Low. One 125 KB/s burst at startup streaming. |
| Biggest replication source | Customer NPC limbs, 2,184 CFrame changes/s | Expected for a walking humanoid |
| Attribute changes/s | Rain 1, Fuel 1, Minutes 0.7, Wind 0.7 | Fine |

### Client rendering (valid)

| Spot | Triangles | Draw calls | Shadow pass share |
|---|---|---|---|
| Counter, looking at aisles | 5.68 M | 1,267 | 5.48 M tris, 1,075 draws |
| Aisle toward back door | 5.57 M | 939 | 5.35 M tris, 875 draws |
| Pumps facing store | 4.93 M | 1,549 | 4.54 M tris, 1,012 draws |
| Forest edge facing forest | 0.43 M | 340 | 0.33 M tris, 296 draws |

Without the shadow pass: counter 0.20 M tris / 177 draws, aisle 0.22 M / 55, pumps 0.38 M / 523, forest 0.10 M / 43. All inside the reference range.

Reference point from Roblox's own scene-analysis guide: about 0.8 M triangles and 600 draw calls holds 60 fps on mid devices.

### Instances

| Area | Instances | Notes |
|---|---|---|
| Workspace total | 14,099 | 7,795 parts, 3,270 meshes |
| 03_Forest | 5,804 | 2,011 meshes, all CollisionFidelity Default, 863 collide |
| PinewoodMart | 4,388 | Products 2,826 (342 Precise collision, 630 cast shadows) |
| IntroSets | 1,496 | Persistent streaming, always loaded, 17 lights |
| ServerStorage | 49,556 | Mostly backups. Not sent to clients. |

Other counts: 2,421 parts cast shadows. 57 lights, 1 of them with shadows on (CoffeeStationLight). 368 SurfaceGuis. Client memory tags: LuaHeap 890 MB and Script 288 MB, but Studio runs client and server in one process, so treat those as upper bounds only.

## What is actually causing load, biggest first

### 1. Shadow pass in and around the store (big)

- **Measured:** 96% of the triangles at the counter come from the shadow pass (5.48 M of 5.68 M). The visible scene is only about 0.2 M.
- **Systems:** global moon shadows over the store, products, shelves and signage. 2,421 parts cast shadows, many of them small products and props.
- **Fix:** turn CastShadow off on small props that cannot throw a readable shadow (products, small shelf items, signage pieces, small clutter). Keep it on walls, shelves, pumps, canopy, vehicles and characters.
- **Expected benefit:** the shadow triangle count should drop a lot. I will measure it before and after with the same 4 spots. No promise of a number until measured.
- **Risk:** low. It changes how the store looks, so it gets the quality check at graphics levels 3 and 10 with screenshots. Fully reversible.

### 2. Draw calls at the pumps and counter (big)

- **Measured:** 1,267-1,549 draw calls vs the 600 reference. At the pumps, 360 draws are UI (SurfaceGuis).
- **Systems:** 368 SurfaceGuis (216 on products, 58 on aisle signage), many unique meshes and materials.
- **Fix:** set `MaxDistance` on product and signage SurfaceGuis so they stop drawing past about 30-40 studs. Check whether some labels can become one shared texture instead of a live GUI.
- **Expected benefit:** fewer UI draw calls from outside the store. Measure.
- **Risk:** low. Labels fade out at a distance where they are unreadable anyway.

### 3. Forest collision and queries (medium)

- **Measured:** 2,011 forest meshes on Default collision fidelity, 863 colliding.
- **Fix:** Box or Hull collision on trunks, CanCollide and CanQuery off on leaves and small ground clutter.
- **Expected benefit:** less physics memory and cheaper raycasts (the weather system raycasts for roofs every 0.2 s). Measure physics memory.
- **Risk:** low. Must check that player walls along the forest still block.

### 4. Customer NPC network owner is the player (medium, also a fairness issue)

- **Measured:** the active customer's network owner was the player, not the server.
- **Why it matters:** the player's client simulates the NPC. On a laggy phone the customer can stutter, and an exploiter could move customers. Customers.lua sets `SetNetworkOwner(nil)` in only one place (around line 716).
- **Fix:** set server ownership on every customer part right after spawn, in the existing spawn function. No rewrite.
- **Risk:** medium. This touches the customer system. I will test item pick-up, queueing and payment after the change.

### 5. Precise collision on products (medium)

- **Measured:** 342 products on Precise collision.
- **Fix:** Box collision for products. Raycasts for picking items still hit the box.
- **Risk:** low. Test that the player can still pick and scan every product type.

### 6. IntroSets always loaded (small to medium)

- **Measured:** 1,496 instances and 17 lights set to Persistent streaming, so they stay loaded for the whole shift.
- **Fix:** look at whether IntroSets can stream normally or be parented out after the intro. This touches the cutscene, so I would only propose a plan first.
- **Risk:** medium. The skip and drop-off flow depends on these sets. No change without your approval.

### 7. StreamingTargetRadius 1024 (small, mostly phones)

- **Measured:** target radius 1024 studs, min 64.
- **Fix:** try 384-512. The map is mostly the store and its lot, so far content rarely matters.
- **Risk:** low to medium. The highway traffic and forest might pop in later. Test from the pumps and the forest edge.

### 8. Post effects on phones (small)

- **Measured:** Bloom, DepthOfField, Blur and ColorCorrection all on. No measurable cost in this test (but the test was capped).
- **Fix:** optional low-quality profile that turns off DepthOfField and Blur when the player's graphics quality is low.
- **Risk:** low. Look changes only on low settings.

### Not a problem right now

- Server script cost, network bandwidth and weather attribute replication.
- Rain system: 1 particle emitter, 2 beams, 9 sounds during a storm. Already light.
- ServerStorage backups (49.5k instances) cost server memory and place file size only. Clients never get them. Leave them for now; archiving them is a separate decision.

## Proposed order

1. Shadow cleanup on small props (item 1). Measure.
2. SurfaceGui MaxDistance (item 2). Measure.
3. Forest and product collision (items 3 and 5). Measure.
4. Customer network ownership (item 4). Full cashier test.
5. Streaming radius test (item 7).
6. Plans only, for your approval: IntroSets (item 6) and the low-quality profile (item 8).

Every step: backup to ServerStorage first, same 4 camera spots before and after, quality check at graphics 3 and 10.

## Fixes applied (2026-12-04)

| Fix | What changed | Proof | Undo |
|---|---|---|---|
| Customers stay server-owned | `Customers` spawn: `root.RootPriority = 127`, and the model reclaims `SetNetworkOwner(nil)` whenever a weld is added or removed (basket, products, bag, unloading at the till) | Before: 112 of 397 checks owned by the player. After: 359 of 359 server-owned across several customers, 80 checks while carrying items. No errors. | Copy in `ServerStorage.PerfBackups_2026-12-04.Customers` |
| Product shadows off | `CastShadow = false` on 666 product parts. They sit under the store roof, so the moon never lights them and their shadows were never visible. | Not re-measured: Studio was not rendering frames during the second test | Every changed part has the tag `Perf20261204_ShadowOff` |
| Shop labels draw distance | `SurfaceGui.MaxDistance`: Products, PegWall_Aisle3, StockBoxes and DrinkFridge set to 45. AisleSignage set to 90. 334 GUIs in total. Canopy and CoffeeStation are unchanged. | Not re-measured (same reason) | Tag `Perf20261204_SGMax`, MaxDistance back to 0 |

Checked and left alone:
- **Forest:** already set up well. Trees collide through 863 simple invisible box parts. All 2,011 meshes have collision, query and touch off.
- **Products:** none have CanCollide on, so collision fidelity does not matter for them.

Not tested:
- ~~Paying at the till after the customer change~~: tested 2026-12-05. Cash (wrong change rejected, right change accepted, receipt, paid) and card both work. Customers stayed server-owned in 59 of 59 checks.
- **Real fps:** still needs a focused Studio window. Steps below.

Streaming radius test (item 7), done 2026-12-04:
- The map reaches about 266 studs from the centre, so 512 or 1024 keeps everything loaded either way.
- Tested 256 in Play at the counter: 7,907 client parts vs 7,913 at 1024. Only 6 parts unloaded.
- Roblox only unloads content under memory pressure, and phones already get that automatically.
- Result: no benefit. Radius kept at 1024.

Still open, waiting for your call:
- IntroSets plan (item 6).
- Low-quality profile for phones (item 8).

## Your 3-minute real fps baseline

1. In Studio, click **Test > Play**. Click inside the game view so Studio is the focused window.
2. Press **Shift+F5** to show the fps counter (or **Ctrl+F7** for the MicroProfiler bar).
3. Stand behind the counter facing the aisles for 10 s. Note the fps.
4. Walk out to the pumps and face the store. Note the fps.
5. Walk to the forest edge facing the trees. Note the fps.
6. Send me the three numbers. Those become the "before" in the final report.
