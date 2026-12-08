---
tags: [night-shift, design-doc, optimization]
date: 2026-12-02
status: phase-1-done
---

# Night Shift - Store Optimization Plan

Phase 1 (audit) is done. Nothing in the place was changed for this audit. Related: [[Night Shift - Store Item Model Prompts]], [[Night Shift - Gas Station Remodel List]].

## Baseline (measured 2026-12-02, Edit mode)

| What | Count |
|---|---|
| Shelf products (`PinewoodMart.Products`) | 1,081 |
| Instances under Products | **15,670** (whole place: 31,130) |
| SurfaceGuis / TextLabels | 1,655 / 3,310 |
| Welds + WeldConstraints | 3,133 |
| Visual parts casting shadows | 1,878 |
| Hitboxes with CanTouch on | 1,081 |
| `ServerStorage._ProductSwapBackup` | 7,328 instances |
| StreamingEnabled | on |

### Per product

| Key | Slots | Instances | SurfaceGuis | Welds | Visual today |
|---|---|---|---|---|---|
| Cola | 113 | 452 | 0 | 113 | Blender bottle (done) |
| OrangeSoda | 116 | 464 | 0 | 116 | Blender bottle (done) |
| IcedTea | 104 | 1,456 | 208 | 104 | toolbox "Soda bottle" + labels |
| Water | 108 | 1,512 | 216 | 108 | toolbox "Soda bottle" + labels |
| LimeSoda | 79 | 2,607 | 158 | 1,027 | toolbox can (7 parts) + labels |
| Energy | 92 | 3,036 | 184 | 1,196 | toolbox can (7 parts) + labels |
| Jerky | 55 | 770 | 110 | 55 | toolbox chip bag + labels |
| Pretzels | 74 | 962 | 148 | 74 | visible box + Detail part + labels |
| Gummies | 59 | 826 | 118 | 59 | toolbox chip bag + labels |
| GrapeCandy | 55 | 715 | 110 | 55 | visible box + Detail part + labels |
| HotChips | 55 | 770 | 110 | 55 | toolbox chip bag + labels |
| CheesePuffs | 70 | 980 | 140 | 70 | toolbox chip bag + labels |
| Chips | 52 | 728 | 104 | 52 | toolbox chip bag + labels |
| PaperTowels | 49 | 392 | 49 | 49 | visible box + Detail part + labels |

Biggest wins, in order:
1. The 2 can drinks (Lime, Energy): 5,643 instances, 36% of the shelves.
2. The 1,655 SurfaceGuis.
3. Every product being 3 layers: hitbox, folder, mesh + weld.

All 1,081 products are inside a fridge or gondola zone, so customers can pick any of them. None are pure decoration today.

## What the scripts depend on

| Script | Reads from a shelf product | Notes |
|---|---|---|
| `Systems.Checkout.Catalog` | `Position`, `Color`, attributes `ProductKey` `Gondola` `Taken` `OrigT`, every descendant BasePart and SurfaceGui | **Key is guessed from hitbox colour** at server start. `take()` clones the whole shelf object. `restock()` restores transparency. |
| `Systems.Customers` | Calls `Catalog.init/pick/standSpot/take/restock/restockAll` | Carried item gets `ProductKey`. Welds it to hand. Dropped items get unanchored (dark event). |
| `Systems.Checkout.Register` | The carried item: `Size.Y`, `CFrame`, key | Adds a ProximityPrompt to the item. Price and name from `Catalog.info(key)`. |
| `POSClient` | Nothing from products | Reads `ReplicatedStorage.Checkout` board only. |
| `Economy` | Nothing | Fuel price only. Shop prices live in Catalog. |
| `ShopAmbience`, `PetrolPumpServer` | Nothing | Only reference the `PinewoodMart` model. |

Things that do **not** exist yet:
- There's no inventory system. "Stock" is the `Taken` attribute on a shelf product. `restock()` runs 20 s after a customer leaves, and `restockAll()` at the end of the shift.
- No script references `MeshVisual`, `UnbrandedCan`, `ProductLabel` or `ServerStorage.ProductTemplates` by name. That makes them safe to remove later.
- Nothing raycasts against shelf products. Customers pick from a list.

## Target architecture

- **`ProductConfig` ModuleScript** (`Systems.Checkout.ProductConfig`) is the single source of truth. One entry per product:
  - `key` (product ID), `name`, `price`, `category` (Fridge/Aisle)
  - `template` (name in `ServerStorage.StoreModels`) and `textureId`
  - `display` (size, rotation offset, shadow)
  - `legacyRgb` (only during migration)
- **Catalog** keeps the zone, stand-spot, pick, take and restock logic, and reads products from ProductConfig.
- **A shelf slot = one anchored MeshPart.**
  - Attribute `ProductKey` is set on the part itself, so the key is no longer guessed from colour.
  - CanCollide, CanTouch, CanQuery and CastShadow are all off.
  - No hitbox, folder, weld or SurfaceGui.
- **Interaction is separate from display.**
  - `Catalog.take(slot)` hides the slot and returns a **fresh clone of the config template**. It no longer clones the shelf object.
  - Register and Customers keep getting a part with `ProductKey`, `Size` and `CFrame`, the same as today.
- **ShelfSync:** one function that walks every slot and makes its mesh and texture match ProductConfig. Edit one entry, run sync (and it runs at server start), and every matching slot updates.

Expected result once every product has a finished model:

| | Instances |
|---|---|
| Today | 15,670 |
| After | ~1,081 |
| Optional: back rows merged into one mesh per shelf | a few hundred |

## Change log

- 2026-12-02: fridge wall cut from 8 to 5 doors (right end, x 9.75 to 23.7 removed).
  - 250 drinks were moved to `ServerStorage._Legacy_FridgeDoors6to8`, along with 15 shelves, 3 handles, 3 frames, 3 glass doors and 1 light strip.
  - Catalog fridge stand clamp is now x -12.5 to 8.5. ShopAmbience fridge hum is at x -1.9.
  - Shelves: **831 products, 11,896 instances** (was 1,081 / 15,670). The new fridge has 362 drinks.
- 2026-12-02 (later): fridge moved to the counter end and cut to 3 doors, x 9.5 to 23.8, so it's visible from the cashier spot.
  - The original doors 6-8 were restored from legacy.
  - Doors 1-5, their 362 drinks and 2 light strips went to `ServerStorage._Legacy_FridgeDoors1to5`.
  - Catalog fridge stand clamp is now x 10.9 to 22. ShopAmbience fridge hum is at x 16.65.
  - Shelves: **719 products, 9,917 instances**. The fridge has 250 drinks; every drink type is still stocked.

## Migration plan (small milestones, each one testable and reversible)

Rollback for every milestone:
- Save to Roblox before starting (File > Save to Roblox). Version History can then restore it.
- Studio undo points are set on every scripted edit.
- Old objects are moved to a `_Legacy` folder, never deleted, until Phase 5 is approved.

| # | Milestone | Destructive? | Test that must pass |
|---|---|---|---|
| M1 ✅ 2026-12-02 | Create `ProductConfig`. Catalog reads names and prices from it. | No | Passed: names, prices, categories match the snapshot; all 1,081 slots get the same key old vs new; playtest customer put Sour Gummies on the belt, no errors. Products instances unchanged (15,670). Rollback: `ServerStorage._M1_CatalogBackup`. |
| M2 ✅ 2026-12-02 | Stamp `ProductKey` on every slot. Catalog uses the attribute first and colour as a fallback. | No (adds an attribute) | Passed: 719/719 stamped (fridge was cut since the audit); stamped key = colour key on all 719 (0 differences); a stamp beats colour; an unknown stamp warns and falls back; playtest put Iced Tea and Cola on the belt, no errors. Rollback: `ServerStorage._M2_CatalogBackup`. |
| M3 ✅ 2026-12-02 | `take()` returns a clone of the config template, not of the shelf object. | No | Passed: Cola leaves as 1 MeshPart (2 instances with its prompt, was 15); Iced Tea, Chips, Paper Towels still use the old copy until converted; all 4 categories go on the belt with the right name and POS count, then restock. Orange Fizz template follows a moving hand and falls and tips over in the dark-event drop. Real customers bought snacks and Iced Tea, no script errors. Not covered: hand scanning and payment (needs a player at the counter). Rollback: `ServerStorage._M3_CatalogBackup`. |
| M4 | Convert Cola + OrangeSoda (229) to single MeshParts. Old ones go to `_Legacy`. | Moves only | Counts, playtest purchase, screenshot. |
| M5 | Paint IcedTea, Lime, Water. Upload 3 images. Convert (291). | Moves only | Same as M4. |
| M6 | Energy can: one-mesh can in Blender. Convert (92). | Moves only | Same as M4. |
| M7 | `ShelfSync`: change one config entry and confirm every matching slot updates. | No | Change Cola texture, run sync, all 113 change, revert. |
| M8 | Snacks, one product at a time, as each model is finished. | Moves only | Same as M4. |
| M9 | Cleanup: `_Legacy`, `_ProductSwapBackup`, unused `ProductTemplates`, SurfaceGuis on baked products. | **Yes, needs approval** | Full Phase 6 test pass first. |
| M10 | Optional: merge back-row decoration into one mesh per shelf. | Needs a gameplay decision | Customers still have enough to pick from. |

Report instance counts after every milestone.

## Phase 6 test checklist

Run in a playtest after M3, M4, M5, M6 and M8:
- [ ] A customer buys at least 1 product from every category (Fridge drinks, Aisle snacks, Paper Towels)
- [ ] Items land on the counter belt at the right height (uses `Size.Y`)
- [ ] Pick up, scan, beep, price on the POS
- [ ] Total and payment, card and cash
- [ ] The shelf slot hides when taken, comes back after 20 s, and `restockAll` runs at shift end
- [ ] Dark event: dropped items fall and disappear
- [ ] No missing meshes, no errors in the Output window
- [ ] Mobile: Device Emulator on a low-end phone, plus a MicroProfiler capture before and after (frame time, draw calls)

## Decisions needed before M7 to M10

1. **ShelfSync timing.**
   - Option A: run it in Studio on demand, so you can see the real shelves while editing. Recommended.
   - Option B: also run it at server start, as a safety net.
2. **Back rows (M10).** Should customers only take from front rows, so back rows can become one merged mesh per shelf? This changes how full the store feels after a busy night.
3. **Energy can.** Model a one-piece can in Blender (fits the quality bar), or keep the toolbox can merged into one mesh.
