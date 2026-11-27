# Brainstorm decisions (running log)

The brainstorm for the original Roblox anomaly game in Metro Anomaly's genre started in VS Code on 2026-11-16 and
continued in the desktop app. Each decision below is TJ's answer. The written spec comes after the design is approved.

| # | Topic | Decision | Date |
|---|---|---|---|
| 0 | Content line | Different metro; our own anomaly list written from scratch. Overlap with KEXO's individual tropes is fine; we don't work down his list. | 2026-11-16 |
| 1 | Players | Solo and duo only (max 2). | 2026-11-16 |
| 2 | Duo gun | One gun per car, passed to the partner at the next car. The holder shoots, the other spots. A wrong shot resets both. | 2026-11-16 |
| 3 | Setting | Modern late-night metro: clean steel cars, harsh white light, an LED route display, ads. | 2026-11-16 |
| 4 | Passenger look | **Porcelain commuters.** Smooth, glossy white faceless heads like porcelain mannequins, at normal human height. Modern commuter suits in mixed colours (navy, charcoal, a beige trench) with lanyards, earbuds and bags. The scary face appears only on the jump scare, or when you shoot the fake one: the porcelain face cracks open (our own reveal design). Not Slender Man (normal height, no black-suit uniform) and not KEXO's identical red-tie clerks. | 2026-11-16 |
| 6 | Reflections | Window glass shows reflections, and some anomalies live only there: a passenger you can't see in the car appears in the window. Built as a mirrored copy of the car and its passengers behind slightly see-through dark glass. The invisible passenger exists only in the mirror copy. Roblox has no real reflections. | 2026-11-16 |
| 7 | Reference level | TJ: "similar in every aspect" to Metro Anomaly. We keep its structure and feel: one bullet, cars counting down, a mistake resets the run, rule cars, faceless suited passengers whose face turns scary on reveal, and a gallery with hints. We don't take its name, character design, its specific 52 anomalies, its carriage look or its ending. That's the line agreed in VS Code and here. | 2026-11-16 |
| 5 | Visual style | Realistic. The map is built with TJ's `/make-map` skill (MapKit realistic pipeline). ForgeGUI is used for ultra-realistic props wherever it beats CC0 scans; a comparison is being run. | 2026-11-16 |

## Spike result: realistic metro car (2026-11-16)
Shots are in `research/passenger-style/look-test/`: `metro-car-aisle-forgegui.jpg`, `porcelain-commuter-closeup.jpg`
and `metro-car-phone-size.jpg`.
- **ForgeGUI makes every prop and character.** This test made the seat rows, bin, backpack, extinguisher, two posters
  (fictional brands) and the porcelain commuter. Each generation took about 2 minutes and came out at 14-15k triangles
  after prep. TJ: no CC0-vs-ForgeGUI comparison needed.
- **CC0 (ambientCG through make-map's `run.py material`) makes the surfaces:** rubber floor, brushed aluminium, white
  panels.
- **Pipeline that works today:**
  1. ForgeGUI direct delivery gives a GLB.
  2. `forge_import.py` scales it to real size, runs make-map's Blender prep, then uploads with TJ's Open Cloud key.
  3. `fetch_slim_b64.sh` fetches it through Asset Delivery and slims it with Lune.
  4. `SerializationService:DeserializeInstancesAsync` loads it in Studio.

  The scripts are in this session's scratchpad; they'll be moved into the project when the build starts.
- **Blocked:**
  - make-map's Studio kit can't install: the Studio Assistant blocks HTTP to `127.0.0.1:8777`.
  - `InsertService:LoadAsset` refuses TJ's own uploads ("Requester does not have permission").
  - ForgeGUI's Roblox publish connection is rejected (HTTP 401).
  - Studio's `generate_avatar` times out.
- **Next deciding test:** rig the porcelain commuter to R15 (Studio Avatar Auto Setup, Development type) so it can
  sit and do anomalies, and design the porcelain-crack reveal face.

## Locked (TJ, 2026-11-16): "we are going with realistic, no face mannequin is what we are going for"
- Passengers are realistic faceless mannequin commuters (the porcelain-commuter design above), made with ForgeGUI and
  rigged to R15. No more style comparisons or look tests.

## Locked (TJ, 2026-11-16): money
- **Cosmetics shop:**
  - Gun skins (about 99-299 R$).
  - Shatter effects for when your shot cracks a fake (about 149-199 R$).
  - Phone cases and flashlight colours (about 49-149 R$).
  - Lobby emotes (about 75-149 R$).
- **Line Pass:** a season pass with a free track and a paid one (about 399 R$) that refreshes with each anomaly
  update.
- **Night Shift Club:** a monthly Roblox subscription with a daily hint token, a monthly exclusive cosmetic and a name
  colour. Confirm the price tier on the Creator Dashboard.
- **Prank scares:** about 19-49 R$, sent to your duo partner in the lobby only, never during a run.
- **Hint tokens:** paid only, priced higher, at about 49 R$ for one and 199 R$ for five. A hint names the anomaly type,
  never the passenger. The free hint after dying twice to the same anomaly stays (it's part of the approved run
  structure).
- **Not doing:** private lobby servers, rewarded video ads, paid second chances, paid random items.

## Locked (TJ, 2026-11-16): hosting, ending, money direction
- **Hosting:** a lobby place (station platform) where you queue solo or with a friend. The party teleports to its own
  private run server, as Doors and Pressure do.
- **Ending:** the terminus twist. The train stops at the end of the line, the platform is packed with porcelain
  commuters who all turn to you, and your reflection in the door glass is porcelain too. Credits.
- **Money:** cosmetics plus extra ideas, being brainstormed now. Rules: no buying past a mistake, no prompts during a
  run, no paid random items, and a free path beside anything that helps.

## Locked (TJ, 2026-11-16): launch scope
- **All 29 anomalies** from the draft ship at launch.
- **Phone flashlight:** in. It powers blackout cars and the "Quiet Car" rule.
- **Rainy night:** in. Rain on the windows, dripping umbrellas, wet floors (Dry Umbrella, Wrong Season).

## Locked (TJ, 2026-11-16): anomaly list
- `docs/anomaly-list-draft.md` (29 of our own anomalies in body, behaviour, props, reflection, rule cars, duo-only and
  attackers) is approved as the working list.

## Locked (TJ, 2026-11-16): "Lets go and lock in forge gui and realistic characters dir everything"
- **ForgeGUI makes everything:** characters, props, posters. Everything is realistic. CC0 is used only for tiled
  surface materials.
- **Run structure approved:**
  - 10 cars; the LED display counts down stops to the terminus.
  - 2-4 mannequin commuters per car, exactly one of them fake.
  - One bullet per car. In a duo, the holder shoots, the partner spots, and the gun passes at each door.
  - A timer of about 45 s with a warning sound.
  - A wrong shot, a timeout or a broken rule triggers the porcelain-crack reveal, then you're back at car 10.
  - Rule cars announce their rule on the LED display or the ads.
  - The anomaly gallery, plus a hint after dying twice to the same anomaly.
  - The ending at the end of the line is our own, still to be designed.
- **Rig pipeline (works, 2026-11-16):**
  1. ForgeGUI A-pose GLB, then `forge_import.py` (scale, prep, upload), then the fetch/slim/deserialize loader into
     Workspace.
  2. Studio Avatar Auto Setup (`auto_setup_avatar`, Development, `r15_plus=true`). The MCP call times out, but the
     job finishes in Studio about 5 minutes later as `<name>_autosetup`.
  3. The result is a full R15 rig: 15 body parts on AnimationConstraint joints, plus finger, spine and `HeadBase`
     bones.
  4. **Auto Setup leaves `SurfaceAppearance.ColorMapContent` empty**, so the body renders grey. Set it back to the
     source colour map on all 15 parts; the UVs line up.
- Anomaly list, run structure and ending, rule cars, monetisation: not discussed yet.

Evidence: `research/passenger-style/` (recommendation.md, look-test/).
