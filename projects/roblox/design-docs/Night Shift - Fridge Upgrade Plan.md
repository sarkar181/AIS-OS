---
tags: [night-shift, design-doc, fridge]
date: 2026-12-02
status: proposed
---

# Night Shift - Fridge Upgrade Plan

Goal: a real convenience-store beverage cooler with a black frame, glass doors, cool LED light, and neat, forward-facing rows of the same drink. Built on [[Night Shift - Store Optimization Plan]] (ProductConfig, stamped keys, template items) so it also replaces M4 to M6 for the fridge.

Brand rule: the reference photo shows Coca-Cola and Pepsi. We copy the **layout and look**, not the brands. Every label and sign uses our made-up Pinewood products.

## What's there now (inspected 2026-12-02)

**Structure**
- 3 doors, each 4.4 studs wide. 5 shelves, 1.4 studs apart, 2.6 studs deep. Glass is 7.6 studs tall.
- Frame and mullions are light grey/white metal, so it reads like a cabinet, not a cooler.
- No frame around each door, no header sign, and only thin handles.
- Glass: Glass material, transparency 0.8, no reflections.
- Lights: 2 horizontal neon strips, each with a SurfaceLight and a PointLight (4 lights).

**Drinks: why it "looks wrong"**
- 250 slots in 2 depth rows. Every shelf has a **random mix of 3 brands** across the full width.
- Two sets of slots sit at slightly different heights.
- Cans sit 0.25 studs **inside** the shelf (their hitbox is taller than the shelf gap allows).
- Assets:

| Drink | State |
|---|---|
| Cola, Orange Fizz | finished Blender bottle |
| Iced Tea, Water | toolbox bottle + 2 SurfaceGuis each |
| Lime, Energy | toolbox can (7 parts, 13 welds) + 2 SurfaceGuis each |

**What the game needs from fridge drinks** (from the audit)
- A part in `Products` with `ProductKey`, Z > 41 (that makes it a Fridge item).
- A standing spot inside x 10.9 to 22.
- Taking a drink hides the slot, `restock()` brings it back, and `newItem()` hands out the template copy. The cashier only sees the carried copy.

## Proposal

### Planogram (one brand per shelf per door, labels facing the glass)

| Shelf | Door 1 | Door 2 | Door 3 |
|---|---|---|---|
| 1 top | Night Owl Energy | Night Owl Energy | Night Owl Energy |
| 2 | Pinewood Cola | Pinewood Cola | Pinewood Cola |
| 3 | Lime Sparkling | Lime Sparkling | Lime Sparkling |
| 4 | Orange Fizz | Orange Fizz | Lemon Iced Tea |
| 5 bottom | Spring Water | Spring Water | Lemon Iced Tea |

- About 14 drinks across each door shelf, 0.31 studs apart, front row 0.15 studs behind the glass.
- **Front row: about 210 interactive slots.** Customers take from here, and a gap shows until restock, like a real store.
- Optional back row (display only, not in `Products`, never taken) adds depth. Decide after seeing the front row alone.

### Planogram lives in data, not by hand

- New ModuleScript `Systems.Checkout.FridgeLayout`: doors, shelves, which key goes where, spacing.
- `FridgeLayout.build()` reads ProductConfig for the template and texture, then places one anchored MeshPart per slot. Each slot gets `ProductKey`, and collision, touch, query and shadow are all off.
- Change the planogram or a product's texture, run build again, and the fridge updates. This is the M7 "ShelfSync" idea, for the fridge first.

### Missing drink assets (reuse, no new complicated models)

- Iced Tea, Lime, Water: same bottle mesh. Paint 3 labels with `paint_bottle.py`, upload 3 images.
- Energy: one-piece 473 ml can. Built in Blender through MCP (about 200 tris, one UV layout, can be reused for future cans), with 1 upload.

### Cooler structure (restyle and reuse the existing parts, few new ones)

- **Frame:**
  - All frame, top and bottom parts become black powder-coated metal.
  - Each door gets a black 4-sided frame (12 thin parts).
  - Handles become tall dark chrome bars.
- **Header lightbox:** the existing top part gets a painted sign texture ("ICE COLD · PINEWOOD · REFRESHING", our brands) and 1 SurfaceLight facing out for a soft glow.
- **Interior:** light grey back panel, and a thin dark price strip on each shelf front (15 parts).
- **Light:**
  - Replace the 2 strips (4 lights) with vertical neon LED strips on the inside of each mullion. Neon gives the glow at no light cost.
  - Plus 1 SurfaceLight per door, shining down on the drinks: **3 lights in total**, and no PointLights.
- **Glass:** transparency 0.88, reflectance 0.12, so it's clearer with a subtle sheen.
- **Dev toggle:** an attribute `GlassHidden` on the Coolers model. One command-bar line hides or shows the fridge glass while you arrange drinks. Restore before publishing.

### Performance budget

| | Now | After (front row) | After (+ back row) |
|---|---|---|---|
| Fridge drink instances | ~3,000 | ~210 | ~420 |
| SurfaceGuis in fridge | ~150 | 0 | 0 |
| Welds in fridge | ~1,300 | 0 | 0 |
| Lights in fridge | 4 | 3 (+1 sign) | same |
| Distinct drink meshes | 5 | 2 (bottle, can) | 2 |

All drinks share 2 meshes, so Roblox can batch them. 6 textures in total.

## Stages (each one testable)

| # | Stage | Test |
|---|---|---|
| F1 ✅ 2026-12-02 | Restyle the structure: black frame, door frames, handles, glass, LED strips, lights. Drinks untouched. | Done:<br>- black metal frame (8 parts), 3 door frames (12), dark chrome handles, 15 price strips<br>- glass 0.88 / reflectance 0.12, tagged `FridgeGlass`<br>- 6 vertical and 3 top neon LEDs, 3 SurfaceLights (were 4 lights), dim-neon back panel plus 2 side liners so the inside reads cool white<br>- fridge is 68 instances<br>Backup: `ServerStorage._Legacy_FridgeBeforeF1`. Playtest: no errors. |
| F2 | Missing assets: 3 bottle labels plus the Energy can. Add `template`/`textureId` in ProductConfig. | Each template previewed; tris and size checked; take() hands out each one. |
| F3 | `FridgeLayout` + `build()`. Old 250 fridge slots go to `_Legacy`. | Catalog counts the new fridge slots; take/restock per drink; customers buy each drink; nothing floats or clips. |
| F4 | Header sign texture and glow. Optional back row. Final screenshots, instance count, mobile check. | Before and after counts; Device Emulator check. |

Nothing is deleted. Old parts go to `ServerStorage._Legacy_*` until the Phase 5 cleanup is approved.
