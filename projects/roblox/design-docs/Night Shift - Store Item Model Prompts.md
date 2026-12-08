# Night Shift - Store Item Model Prompts

How every product sold in the Pinewood Mart should be made, as copy-paste prompts.
Names, prices, counts and sizes come from the live game (`Systems.Checkout.Catalog`, 2026-12-02).
Fixtures and building: [[Night Shift - Gas Station Remodel List]].

## How to use

- **AI 3D generator (Meshy, Tripo, Roblox Cube):** paste the **Master prompt** + one **item prompt**.
- **Blender (by hand or with Claude):** follow the **Build rules** + the item's **Shape / Materials / Label / Details**.
- Export `.glb`, name it by the **Key** (`Cola.glb`), put it in `projects/roblox/assets/store/`. I check it and swap it in.

---

## Master prompt (paste first, every time)

> Create a photorealistic, game-ready 3D model of a single convenience store product for a Roblox horror game set in a small roadside gas station at night.
> Real-world scale in centimeters. Single object, centered, pivot at the bottom center, Y axis up, no base, no ground, no background.
> Low-poly but realistic: clean quads, smooth silhouette, no hidden or interior faces, all detail from textures and normal map, not geometry.
> PBR materials: base color, roughness, normal. One material, one 512 x 512 texture, tight UVs with the label on one clean UV island.
> Packaging uses a made-up brand only. No real logos or trademarks. Text on the label must be crisp, spelled exactly as given, and readable at arm's length.
> Real-life wear: slight dents, crinkles, scuffs, a little dust. Not brand new, not destroyed.
> Colors stay saturated enough to read in dim fluorescent light.

## Build rules (for Blender or checking an AI result)

| Rule | Drinks | Snacks |
|---|---|---|
| Max triangles | 300 | 500 |
| Texture | 512 px, 1 material | 512 px, 1 material |
| Pivot | bottom center | bottom center |
| Scale | real cm, apply transforms | real cm, apply transforms |
| Front of label faces | -Z (toward the aisle) | -Z |
| Export | .glb, Y up, no camera/light | same |

Why so strict: the 14 models are copied **1,081 times** on the shelves. 100 extra triangles on the cola = 11,300 extra triangles in the shop.

---

## A. Fridge drinks

All 6 share **one bottle or can shape**. Make the shape once, then only the label changes. Size: **8 x 24 cm** (0.29 x 0.86 studs).

### Shared bottle shape (Cola, Orange Fizz, Iced Tea, Lime, Water)
- **Shape:** 500 ml PET soda bottle. Round body 8 cm wide, slight waist under the label, petaloid base (5 feet), shoulder tapering to a 2.8 cm neck, screw cap with ridges, 24 cm tall. 12-16 sides around.
- **Materials:** clear plastic shows the liquid colour (bake it into the base colour, don't make real transparency). Label is matte paper, cap is glossy plastic.
- **Label band:** wraps the middle 8 cm of the body, full 360 degrees.

### Cola · Key `Cola` · $2 · 113 on shelves
> 500 ml PET soda bottle, "PINEWOOD COLA". Dark brown-black cola visible through clear plastic, 2 cm air gap at the top. Glossy red wrap-around label: white pine tree logo, bold retro white lettering "PINEWOOD COLA", small "500 ml" and nutrition panel on the back. Red ribbed screw cap. Light condensation droplets on the upper bottle.

### Orange Fizz · Key `OrangeSoda` · $2 · 117
> 500 ml PET soda bottle, "ORANGE FIZZ". Bright orange soda with tiny bubbles. Orange and white wrap-around label with bubble pattern and an orange slice, bold rounded lettering "ORANGE FIZZ". Orange screw cap.

### Lemon Iced Tea · Key `IcedTea` · $3 · 105
> 500 ml PET bottle, "LEMON ICED TEA". Clear amber tea. Pale yellow wrap-around label with a watercolor lemon slice and tea leaves, elegant serif lettering "Lemon Iced Tea". Yellow screw cap.

### Lime Sparkling · Key `LimeSoda` · $2 · 80
> 500 ml PET bottle, "LIME SPARKLING". Pale green fizzy soda with bubbles. Green and white wrap-around label with a lime wedge and sparkle graphics, clean modern lettering "LIME SPARKLING". Green screw cap.

### Spring Water · Key `Water` · $1 · 108
> 500 ml PET water bottle, "SPRING WATER". Clear water, ribbed horizontal grip rings on the body. White and light blue wrap-around label with a mountain spring line drawing, lettering "Pinewood Spring Water". White sport cap.

### Night Owl Energy · Key `Energy` · $4 · 92 · **can, not bottle**
- **Shape:** tall slim 473 ml aluminum can, 6.6 cm wide, 24 cm tall (scale the width to 8 cm to fit the slot), rolled top rim, recessed lid with a pull tab, domed bottom. 16 sides.
- **Materials:** printed metal, low roughness, silver showing at the top and bottom rims.
> Tall slim aluminum energy drink can, "NIGHT OWL ENERGY". Matte midnight-blue print with a glowing light-blue owl face logo, claw-scratch graphics, bold condensed lettering "NIGHT OWL". Silver lid and pull tab, small dent near the bottom.

---

## B. Aisle snacks and goods

Bags all start from **one pillow-bag shape**: flat rectangle, puffed in the middle with air, crimped seals top and bottom (zig-zag edge), soft wrinkles on the sides. Change size and label per item.

### Beef Jerky · Key `Jerky` · $6 · 55 · 15 x 16 x 29 cm
- **Shape:** stand-up resealable pouch, flat gusset bottom, zip line near the top, tear notch, hang hole.
> Stand-up resealable pouch of "TRAIL BOSS BEEF JERKY". Matte charcoal-black bag with a clear oval window showing dark dried jerky strips. Western-style tan lettering "TRAIL BOSS", red banner "ORIGINAL", small "Net wt 85 g". Hang hole at the top.

### Salted Pretzels · Key `Pretzels` · $3 · 75 · 14 x 21 x 28 cm
- **Shape:** pillow bag, medium puff.
> Crinkled foil pillow bag of "SALTED PRETZELS". Royal blue foil with a photo of golden twisted pretzels with coarse salt. White bold lettering "PRETZELS", yellow badge "BAKED". Crimped top and bottom seals.

### Sour Gummies · Key `Gummies` · $2 · 60 · 15 x 15 x 29 cm
- **Shape:** narrow pillow bag, light puff, hang hole in the top seal.
> Glossy candy bag of "SOUR GUMMIES". Lime green plastic with a clear window showing sugar-coated gummy worms in green, red and yellow. Playful bubble lettering "SOUR GUMMIES", cartoon worm mascot. Crimped seals, hang hole.

### Grape Candy · Key `GrapeCandy` · $1 · 55 · 12 x 30 x 30 cm
- **Shape:** cardboard box, 12 cm deep, beveled edges, one slightly dented corner. Box, not a bag.
> Glossy cardboard box of "GRAPE CANDY" chewy candies. Deep purple with a bunch of grapes illustration and candy pieces spilling out, bold white lettering "GRAPE CHEWS". Small "Fun size" badge, light wear on the corners.

### Hot Chips · Key `HotChips` · $3 · 55 · 20 x 24 x 24 cm
- **Shape:** short wide pillow bag, full puff.
> Crinkled foil chip bag of "HOT CHIPS". Black foil with a red-orange flame wave, a chili pepper and a photo of red spicy chips. Aggressive italic lettering "HOT CHIPS", "EXTRA SPICY" flame badge. Crimped seals.

### Cheese Puffs · Key `CheesePuffs` · $3 · 70 · 14 x 23 x 33 cm
- **Shape:** tall pillow bag, full puff.
> Crinkled foil snack bag of "CHEESE PUFFS". Bright orange foil with a photo of puffy orange cheese snacks, a cartoon cheese wedge. Chunky white lettering "CHEESE PUFFS". Crimped seals.

### Potato Chips · Key `Chips` · $3 · 52 · 16 x 17 x 33 cm
- **Shape:** tall pillow bag, full puff.
> Crinkled foil chip bag of "PINEWOOD POTATO CHIPS". Golden yellow foil with a photo of wavy golden chips and a small pine tree logo. Red lettering "POTATO CHIPS", "CLASSIC SALTED". Crimped seals.

### Paper Towels · Key `PaperTowels` · $4 · 49 · 12 x 27 x 29 cm
- **Shape:** 2 rolls standing side by side, each 13.5 cm across and 29 cm tall, squashed slightly to 12 cm deep, wrapped in tight clear plastic with folded ends.
> 2-roll pack of white quilted paper towels in clear shiny plastic wrap. Printed band around the middle: white and light blue, "PINEWOOD HOME PAPER TOWELS", "2 ROLLS". Embossed quilt pattern on the rolls, wrinkled plastic at the ends.

---

## Checklist before you send me a model

- [ ] Name = Key (`Cola.glb`)
- [ ] Under the triangle limit
- [ ] Real size in cm, transforms applied
- [ ] Pivot at the bottom center
- [ ] Label text spelled right, no real brands
- [ ] One material, one 512 px texture

## Order to make them

1. Shared bottle shape, then 5 labels (Cola, Orange, Iced Tea, Lime, Water)
2. Energy can
3. Shared pillow bag, then Pretzels, Hot Chips, Cheese Puffs, Potato Chips, Gummies
4. Jerky pouch, Grape Candy box, Paper Towels
