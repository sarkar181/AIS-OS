# Night Shift - Station Expansion Audit + Layout (2026-12-20)

Goal: the reference pack look (lonely, spacious, rainy forest highway station at night) AND a map built for being chased and hiding, ready for the Lamplighter work after.
Related: [[Night Shift - Gas Station Remodel List]], [[Night Shift - Horror Lighting Prompt]], [[Night Shift - Design Doc]].

## Audit: what's there now

**Layout (world coordinates, station at the origin)**
- Highway runs east-west at z -84..-40. Station driveway joins at z -50 (x -44..44).
- Canopy: x -25..26, z -29..5. Only 2 pumps (VintagePump_1, _2).
- Store (PinewoodMart + Shell): x -48..26, z 9..59. Booth/cashier at x ~20, z 24.
- Basement under the store. Generator shed behind it: x -26..0, z 64..83. Back door at (-18, 55).
- Parking: one small block west, centred at (-37, -5).
- Offering tree across the road (z -101..-79). Key tree at (4, -47).
- Forest: 594 trees (2,663 parts). The nearest are only **57 studs** from the shop. One tree stands right in front of the canopy.
- Playable area: a circle, **radius 115** around (0,0,0) (Systems.EdgeWatch). Past it, the mist kills you. Along the road, past |x| 100, the Lamplighter comes.

**Budget**
- Map: about 8,300 parts. 89 lights, 15 of them with shadows. StreamingEnabled is on.
- Shadow lights are the expensive part on phones. 15 is already a lot.

**The big constraint: positions are hard-coded in scripts**
40+ scripts use fixed coordinates. The worst:
- IntroConfig (cab route, drop-off)
- ManagerConfig (tour + cinematic shots)
- FuelCustomers / ShopCars / TrafficManager / Customers (car and NPC routes)
- Deliveries, Lamplighter, ScareDirector, StoryBeatClient (counter, shed, back door)
- DeathScene / CashierSpot / CCTV

**So: the store, booth, basement, shed, doors, pumps and road stay exactly where they are. We grow the station OUTWARD around them.** Moving the shop would break the cashier, customers, manager, intro, CCTV and most scares at once.

## Problems vs the reference
1. Cramped: forest at 57 studs, the canopy almost touches the store, nowhere to run.
2. The canopy is small, with 2 pumps. The reference has a wide canopy over 3-4 islands.
3. No real entrance/exit, no price sign, the lot just blends into the road.
4. The generator is a lone shed. No utility yard, nothing to circle around.
5. Lighting is one flat blue fog. No warm store vs cold canopy contrast, no wet shine.
6. For the chase: no loops, no line-of-sight breakers, no hiding spots outside the store.

## Proposed layout

```
                    N  (forest, pushed back to ~90 studs)
        +-----------------------------------------------+
        |   UTILITY YARD (fenced)       back loop        |
        |   shed + tank + transformer  <------------->   |
        |   floodlight pole                              |
        |        +-------------------------+             |
 TRUCK  |        |      PINEWOOD MART      |  dumpsters  |  EAST LOT
 PARKING|  west  |   (stays where it is)   |  ice chest  |  4 stalls
 semi + |  lot   +-------------------------+  propane    |  parked car
 trailer|  5 stalls                                     |  old car-wash
        |        ==============================          |  bay (hide)
        |        ||  WIDE CANOPY, 4 islands  ||          |
        |        ||  (2 real pumps + 2 new)  ||          |
        |        ==============================          |
        |   IN  driveway                OUT driveway     |
 =======+======= HIGHWAY (unchanged) ===================+======
   price sign (Regular / Plus / Diesel, 24/7)
```

**Size**
- Clearing: trees pushed back from ~57 to about **90 studs**.
- Playable circle: **115 → 150** (EdgeWatch RADIUS and ROAD_LINE move out with it).

**Built for the chase (and for the Lamplighter later)**
- **Loops** you can run around:
  - the store itself (new back path behind it);
  - the semi trailer;
  - the canopy islands;
  - the utility yard.
  Loops are what make a chase fun instead of a dead end.
- **Line-of-sight breakers:** the trailer, dumpsters, propane cage, parked cars, the car-wash bay. You can break his view and hide.
- **Hiding spots:** the car-wash bay, behind the trailer, the utility yard corner. They're risky on purpose: dark, one way in.
- **Light pools as safe islands:** streetlights spaced so there are dark gaps between them. Crossing a gap is the tense part. He already hunts outside light (Light.isLit), so this works with his current brain and needs no AI changes now.
- No AI changes in this job. Every new area gets a dev menu button to teleport there.

**Lighting plan**
- Store: warm amber (about 255, 196, 140).
- Canopy: cold white panels (about 220, 232, 255). Light pools, no shadows.
- Night: dark blue-black ambient, fog that shows forest silhouettes at 80-150 studs.
- Wet asphalt: darker, slightly reflective ground plus the existing puddles, so the canopy and store reflect.
- **Budget:** shadow lights cut back to ~6. Every new light is shadowless. Total lights about the same as now, by swapping old ones out instead of only adding.
- No neon colours. The red sign stays muted.

## Milestones (screenshots after each)
1. **Ground + clearing:** bigger lot, entrance/exit driveways, trees pushed back, playable circle to 150.
2. **Canopy:** wide canopy, 4 islands. The 2 working pumps stay exactly where they are.
3. **Chase layer:** back loop, utility yard, semi trailer, car-wash bay, dumpsters, cars, sign.
4. **Lighting pass:** amber / cold / dark, wet ground, fog, light pools, shadow budget.
5. **Systems check:** customers, fuel cars, traffic, manager tour, intro drop-off, generator, CCTV, Lamplighter spawns still valid. Plus a phone performance check (parts, lights, fps).

Backup before each milestone. Every change logged in decisions/log.md.
