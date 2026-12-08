# Night Shift - Gas Station Remodel List

Every object in the Pinewood gas station right now, what it looks like today, and what the real model should be.
Linked from [[Night Shift - Design Doc]] (Art pass section).

**Source:** `assets/mart/mart_boxes.json`, `assets/mart/PinewoodMart.rbxmx`, `assets/shed/shed_boxes.json`, devlogs 2026-11-28 to 11-30. The game place was not open in Studio, so props added by hand in Studio after Nov 28 are listed from the devlog.
**Units:** metres from the Blender export. Studs ≈ metres x 3.57 (Lamplighter: 3 m = 10.7 studs).
**Status key:** 🟢 already real model · 🟡 started · ⚪ still blocks

---

## Scripts depend on these (keep names, tags, attributes)

Before swapping any model, keep these working or the game breaks:
- `FrontDoor`, `FrontDoorL`: attributes `Slide`, `LinkedTo`, `Auto`. `BackDoor` swings.
- 10 ceiling panels tagged `Powered` with PointLights, one marked `Flicker`.
- Products: 1,081 parts named `Product`, tagged by colour into 14 products by `Systems.Checkout.Catalog`.
- Counter hardware: scanner, POS monitor, card terminal, belt, bagging area are used by `Systems.Checkout.Register`.
- Shed: `ShedDoor` (Swing = 1), invisible `Generator` collider with the Refuel prompt, lamp `Flicker` / `FlickerLight`.
- Fuel car parking spot between pumps at z -15.4.

Rule: new model = visual only. Keep the old invisible collider / tagged part, or move the tag onto the new part.

---

## 1. Forecourt (outside, front)

### Fuel canopy ⚪ (Canopy, 49 parts)
- **Now:** flat white roof 14 x 7.5 m, 4.7 m up, on 4 thin white square columns with grey base plates. Fascia band around the edge with a red stripe. 4 ceiling light panels under it (one is grey = dead).
- **Real model:** steel canopy with a thicker fascia (0.6 m), brand stripe, recessed LED panels, columns wrapped in metal cladding, small rust/drip stains. One light panel dead or flickering for mood.

### Fuel pumps x2 ⚪ (inside Canopy)
- **Now:** red box 0.56 x 1 x 1.75 m with a white top cap. Each side has a green screen, dark keypad and a dark nozzle holster with a thin hose.
- **Real model:** old roadside dispenser. Price display on top, grade buttons, nozzle + rubber hose that hangs, scuffed paint, a "pay inside" sticker. Night readable: screen glows.

### Pump islands x2 ⚪
- **Now:** concrete curb 1 x 4 m, yellow bumper strips at both ends, 2 yellow bollards per island.
- **Real model:** raised island with chipped edges, yellow bollards with worn paint, squeegee bucket + paper towel holder, trash can.

### Lot and pad ⚪ (Site, 6 parts)
- **Now:** dark grey asphalt 18 x 25 m. Light concrete pad around the building with a yellow curb edge at the front. 3 white parking stripes in front of the shop.
- **Real model:** keep as Roblox terrain or flat parts with a decal/texture: cracks, oil stains, faded paint lines, wheel stops at the parking bays.

### Front exterior props ⚪ (Exterior, 9 parts)
- **Ice chest:** white box 1.4 x 0.75 x 1.1 m with a blue band. Real: outdoor ice merchandiser with "ICE" lettering, frosty lid.
- **Trash bin:** dark box 0.55 x 0.55 x 0.95 m by the door. Real: metal bin with a hood top.
- **Propane cage:** grey cage 1.2 x 0.7 x 1.4 m with 3 white tanks. Real: wire cage with padlock, propane tanks, warning sign.

### Signs ⚪
- Storefront sign + neon details (built in M1, kept on purpose). Design doc says keep neon. Optional: tall price sign pole by the road.

---

## 2. Shop building (Pinewood Mart)

### Walls ⚪ (28 parts)
- **Now:** 14.5 x 10.5 m footprint, 3.6 m tall. Grey lower band, beige upper, brick-red accent panels.
- **Real model:** brick or block lower wall, siding above, trim, gutters and downpipes, AC unit and vents on the side.

### Roof ⚪ (29 parts)
- **Now:** flat dark roof with a pale parapet edge.
- **Real model:** flat roof with parapet cap, rooftop AC box, small vents. Players only see the edge, so keep it cheap.

### Storefront glass ⚪ (Glass, 15 parts)
- **Now:** pale blue panes along the front and sides.
- **Real model:** aluminium window frames, posters/stickers on glass (hours, lottery, "cold drinks"), slight dirt. Glass stays transparent so the Lamplighter can be seen through it.

### Doors ⚪ (20 parts)
- **Front sliding doors:** dark grey frames, 2 m wide, 2.6 m tall, with a push bar. Real: auto sliding doors with rubber seals, "OPEN" sign.
- **Back door:** grey metal door 1 m wide, 2.2 m, dark panel. Real: steel fire door with push bar, scuffs, small window or peep hole, a light above it. Important: the Lamplighter comes in here.

### Floor ⚪ (140 parts)
- **Now:** cream and grey checker tiles, 140 separate parts.
- **Real model:** one floor part with a tile texture (or 1 mesh). Cuts 139 parts. Easy performance win.

### Ceiling lights ⚪ (Lights, 20 parts)
- **Now:** 10 flat panels, warm white, flush with the ceiling.
- **Real model:** fluorescent troffers with diffusers. Keep `Powered` tags and the `Flicker` one.

---

## 3. Shop interior

### Checkout counter 🟢 (Counter, 82 parts)
- Already remodelled in Blender: `assets/mart/checkout_counter/` (Checkout_Counter.glb/.fbx).
- Pieces: counter body 3.2 m, worktop, flat scanner, tower scanner, belt/mat, POS monitor, keyboard, receipt printer, cash drawer, plexi shield, card terminal, customer display, impulse rack, bag rack, shelf stock.
- To do: check it is actually swapped in-game, and hook the Register script to the new parts.

### Shelves / aisles ⚪ (Shelves, 63 parts)
- **Now:** grey gondola shelves in the middle, about 7 x 4.6 m area, 1.6 m tall, white edges.
- **Real model:** metal gondola shelving with price strips, end caps, a few gaps where stock is missing. Build one shelf unit, reuse it.

### Products ⚪ (1,081 parts, the biggest cost)
- **Now:** coloured boxes (orange, red, white, yellow etc.) on shelves and in coolers. Script turns colours into 14 products ($1-$6, 6 drinks + 8 aisle goods).
- **Real model:** ~14 small low-poly meshes (chip bag, soda can, bottle, candy bar, batteries, etc.) with one shared texture atlas. Keep the `Product` name/tags.
- Warning: 1,081 parts is a lot for phones. Merging per shelf or using meshes will help.

### Wall coolers ⚪ (Coolers, 62 parts)
- **Now:** glass-door fridge wall along the back, 10.5 m long, 2.8 m tall, grey frames, white handles.
- **Real model:** reach-in cooler doors with frames, handles, inside light strip, frost at the bottom. Glowing interior looks great at night.

### Coffee station ⚪ (CoffeeStation, 12 parts)
- **Now:** wooden cabinet 3.6 m long on the right wall. 2 dark brewers, a dark base with a red and a blue pot, white cup stack, lid holder, small trash bin. Orange menu board on the wall.
- **Real model:** coffee counter with brewers, glass carafes on warmers, cup dispensers, sugar/creamer caddy, menu board. Player passes this a lot.

### Hand-placed in Studio (from devlog)
- **Battery display** ⚪ on the counter. Real: small cardboard/plastic battery rack.
- **Desk clock** ⚪ on the counter L-return. Already on the art list.
- **Fuel can rack** ⚪ by the back door. Real: wall rack with red jerry cans.

---

## 4. Back of the station

### Dumpster ⚪ (Exterior)
- **Now:** green-grey box 1.9 x 1.1 x 1.3 m with a dark lid, behind the shop.
- **Real model:** metal dumpster, lids, rust, a bag next to it. Good hiding spot visual.

### Back path ⚪
- About 17 studs of dark path between back door and shed. Street lamp (tagged `Flicker`).
- **Real model:** old street lamp with a cone shade, gravel path.

---

## 5. Generator shed

### Shed building 🟡 (Walls 154 + Roof 34 + curved mesh)
- **Now:** user's model rebuilt as 347 box parts + one mesh for curved pieces. Wood planks in brown tones, about 3.3 x 2.9 m, 2.7 m tall.
- **Real model:** one Blender mesh: weathered planks, tin roof, door hinges. Swap boxes for mesh to cut ~300 parts.

### Shed door ⚪ (16 parts)
- Plank door, swings outward. Keep the invisible root and `Swing = 1`.

### Generator ⚪ (107 parts)
- **Now:** 0.9 m cube, dark grey frame with copper/orange parts, made of 107 boxes.
- **Real model:** portable/industrial generator with frame, fuel tank, fuel gauge, exhaust, pull cord, warning stickers. Player stares at this every night: highest detail in the shed. A visible fuel gauge would also help gameplay.

### Shed props ⚪ (28 parts)
- Red fuel cans (decoration only), yellow items, grey toolbox, wooden crate.
- **Real model:** jerry cans, toolbox, oil drums, shelf with junk.

### Shed lights ⚪ (4 parts)
- Hanging bulb inside (`Powered`). Real: caged bulb with a wire.

---

## 6. Vehicles and characters (already on the art list)

- **Fuel customer cars** 🟡: `assets/vehicles/` has `sedan` and `pickup` + `build_vehicle.py`.
- **The Lamplighter** 🟢 rig done, animations in progress.
- **Customer NPC looks** ⚪: only 3 colour variants now.
- **Flashlight in hand** ⚪.

---

## Suggested order (most seen first)

1. Pumps + canopy (first thing players see, thumbnail shot)
2. Generator (stared at every night)
3. Coolers + shelves (one shelf unit reused)
4. Products as 14 meshes (also the biggest performance win)
5. Floor as one textured part (5 minutes, 139 fewer parts)
6. Doors (back door first)
7. Coffee station, exterior props, dumpster
8. Shed mesh, walls, roof

Budget reminder: GTX 1650 dev machine, but players are often on phones. Target low-poly + shared textures. Check each new model with `/fwjelaa:quality-score` before it goes in.
