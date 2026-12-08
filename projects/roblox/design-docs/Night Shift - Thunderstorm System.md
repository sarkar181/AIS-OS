---
type: design-doc
status: built, tested in Studio solo (2026-12-04)
created: 2026-12-04
---
# Night Shift - Thunderstorm System

Overhaul of the existing rain + thunder. Same three scripts, no second weather system.
- `ServerScriptService.Systems.WeatherSystem`: the state, the same for every player (rain, wind, which strike, where).
- `StarterPlayerScripts.WeatherClient`: draws and plays it on each screen.
- `ReplicatedStorage.WeatherConfig`: every number and sound id. Edit here only.
- Backups of all three: `ServerStorage.WeatherBackups_2026-12-04`.

## What I found (before)
- **Working:**
  - The server owns the state; clients draw it. Already in sync for everyone.
  - Rain curtains (Beams) show on every graphics level. The particles were extra.
  - Thunder was delayed by distance.
- **Why rain "didn't show" for people:**
  - It was dry until 11:40 PM in-game, so short tests never saw rain.
  - Inside the store, all rain was switched off, including what you'd see through the windows.
  - Low graphics drops particles (the curtains already covered that).
- **Thin:**
  - One thunder clip with rain baked in, played at random spots. Every strike had the same weight.
  - The flash was one smooth fade.
  - No roof, window or wind layers.
  - Nothing stopped thunder from landing on a scripted moment.

## What changed
- **Rain:**
  - It's raining from clock-in (0.3), building to a full storm at 2 AM.
  - The rain swells and eases slowly (±0.06).
  - Curtains show from inside the store, so you see rain past the canopy through the glass.
  - Rain slants with the wind.
  - Splashes pop up on open ground (off on phones).
  - Water runs down the two big front windows.
- **Wind:** a server value from 0 to 1. It grows with the rain, gusts every 25-70 s, and a massive strike brings a gust.
- **Audio:** everything is in `SoundService > Weather` (SoundGroup), with `StormAmbience` and `Thunder` under it. Thunder has a limiter (compressor) so it never clips. The player's Roblox volume still applies.

  | Layer | Outside | Under canopy | Inside store |
  |---|---|---|---|
  | Downpour | full | 0.7, slightly dulled | 0.22, highs cut |
  | Roof drumming | 0.12 | full | full, muffled |
  | Window patter (3D on the glass) | near the glass | near the glass | near the glass |
  | Wind | full | full | 0.3, muffled |
  | Thunder | full | full | 0.8, highs cut, lows kept |

- **Thunder kinds** (the server picks one per strike):

  | Kind | Where | Flash | Delay after flash | Sound |
  |---|---|---|---|---|
  | Distant | 170-320 studs | faint | 4-9 s | low booms, pitched down, highs cut |
  | Medium | 70-140 studs | strong, often double | 1.2-3.2 s | rolling crack from its direction + bass |
  | Massive | 45-70 studs | strobe x4, forked bolt | 0.04-0.18 s | sharp strike from its direction + deep bass body + 9 s rolling tail |

- **Massive rules:**
  - Rain at 0.75 or more.
  - 150 s cooldown, and not in the first 60 s of the storm.
  - Only after 12 s with no other strike, so it lands in quiet.
  - Never during the intro, a death scene, a Lamplighter hunt (AIState not Idle), a power outage, or within 30 s of a NightEvents event.
- **Lightning:**
  - Each strobe hits at full strength, then dies in 0.32 s, so it's dark again almost at once.
  - Inside, the room barely changes. The windows throw the flash in (SurfaceLights on the glass).
  - Distant strikes start at 11:45 PM, medium and massive at 1:30 AM.
- **Reactions on massive strikes:**
  - The streetlights and canopy lights stutter, then come back. Only Brightness changes, and only if nothing else changed it. The generator is never touched.
  - A wind gust follows.
- **The figure:**
  - On 6% of medium/massive flashes (at most once per 5 min per player), a tall black figure stands beside a tree you're looking at, 45-85 studs away, for 0.12 s.
  - It's never explained, and only shows where you could actually see it.
  - It's per player, so two players won't both see it.

## Sounds (all licensed Pro Sound Effects)
- Downpour 9112858162 (Rainstorm Heavy Summer Downpour 2)
- Roof 9112857612, window 9112857764 (Rain Splatty Asphalt And Wood Roof 1/2)
- Wind 9114625552 (Gods Wind Spooky Eerie 3, same as the forest path)
- Thunder rolls 9120016022, 9120015808 (Thunder And Rain 2/1)
- Thunder strikes 9120021540, 9120021539, 9120021794 (Thunder Sharp Booming Strikes Rumbling 1/3/4)
- Bass body 9113169432, 9113169252 (Artillery Distant 2, "possible use: thunder")
- Rejected: APM "Thunderclap 1" (1836408415) is 131 s long. It's a music track, not a crack.
- Missing: nothing is placeholder. The one gap is a dedicated rain-on-glass loop. The window layer uses a porch-patter loop. Swap `Audio.WindowId` if a better licensed one turns up.

## Testing tools (Play mode)
- `ReplicatedStorage.Weather` > Attributes > `TestFullStorm` = true: full storm now.
- `ForceStrike` = `Distant` / `Medium` / `Massive`: one strike, then it clears itself.

## Tested 2026-12-04 (Studio, solo)
- Rain, curtains, splashes and all loops play.
- Indoor mix switches as you walk in. Window patter is on the glass.
- Massive: strobe peaks at 0 and 0.12 s, dark at 0.55 s, crack at 0.08 s, 17-part forked bolt, lamps dipped to 10% and came back.
- Distant: faint single flash, dark in 0.3 s.
- Figure: showed 79 studs out in the trees for 0.15 s, then removed.
- No console errors from weather.

## Fix pass 2026-12-04 (your playtest: "rain going wrong direction, not visible from inside")
- **Sideways rain:** I had switched the drops to `VelocityParallel`, which draws the streaks sideways. They're back to `FacingCameraWorldUp` (upright), and the drops no longer get a sideways push. The sheets do the wind slant.
- **The rain sheets never showed at all.** This bug was there before the overhaul. Each sheet fades at its top and bottom, but it had `Segments = 1`, so Roblox only read its two fully see-through ends. Now it has 10 segments. Until this fix, the only rain you ever saw was the particles.
- **Strength retuned** now that the sheets show:
  - Near, mid and far rings: 0.8 / 0.85 / 0.9 see-through.
  - Rain reaches full visibility at rain 0.77 (`VisibilityBoost` 1.3).
- **Inside the store:**
  - Everything right outside the windows is under the canopy, which hides the camera-following sheets.
  - New fixed rows of sheets stand in the open air in front of the store: between the store and the canopy, past the canopy edge, and on the road (`Curtains.WindowRows`). They only show while you're inside.
  - Inside, the camera sheets switch off, so the two don't stack.
- **Map change:** the two big front panes went from Glass to SmoothPlastic, Reflectance 0.08, same 0.8 transparency. Roblox doesn't draw rain, beams or glows behind Glass material.
- Water on the glass: 0.7 see-through at full rain.
- **Checked in Play at full storm:**
  - Outside, heavy upright rain.
  - Inside, rain through both windows, and you can still see the pumps and a customer's car.
  - No console errors.

## Fix 2026-12-04 (your playtest: "tunnel" of rain looking up or down)
- **Cause:** the rain sheets are Beams that always turn to face the camera. Look straight up or down and they all spin around you, which makes a radial tunnel.
- **Fix:** the sheets fade out as you tilt your view. Fully visible below `Curtains.SteepFrom` (0.45, about 27 deg), gone at `SteepTo` (0.7, about 44 deg). The drop particles stay, so you still see rain.
- The curtain loop now updates every 0.05 s instead of 0.25 s, so the fade follows head turns. It only rebuilds a sheet when its value changes.
- **Checked in Play at full storm:** straight up shows scattered drops, no tunnel. Straight down, no fan. Level view still shows full heavy rain. No weather errors.

## Fix 2026-12-04 (your playtest: "I can see patterns")
- **Cause:** every sheet had the same texture scale and width, and the window rows were evenly spaced, so the same streak layout repeated side by side.
- **Fix (WeatherClient):**
  - Each sheet gets its own texture scale (0.7-1.35x) and width (0.8-1.25x).
  - Window-row sheets get random spacing (±2.5 along, ±3 deep) and random top height (±4).
  - Camera rings get a small random angle per sheet.
- **Earlier fade (WeatherConfig):** the sheets now start fading at `SteepFrom` 0.2 (about 12 deg down or up) and are gone at `SteepTo` 0.5 (30 deg). Up close at a tilt, the sheets showed their tiles.
- **Checked in Play:** the window view reads as random rain. No weather errors.
- **Still visible:** faint vertical bands at the sheet sides outside. Roblox fades a Beam only along its length, not its sides. The real fix is a rain texture with soft left and right edges, which needs a new image upload (permanent asset).
- Unrelated console error: the Chevelle body texture 2193218915 is "not approved for the requester".
- **Side bands fixed with a new texture (you approved the upload):**
  - `Curtains.Texture` is now `rbxassetid://86035439864537`, a generated 256 x 512 tile of thin streaks that fade to clear at the left and right edges.
  - The source file is `projects/roblox/assets/weather/rain_sheet_softedge.png`, with a preview beside it.
  - Old id 120393104989322 is kept in a comment. The water on the glass still uses the old tile.
  - Checked in Play: outside reads as separate streaks with no panel edges, and the window view shows rain with no bands.
  - It's a bit lighter than before. To make it heavier, lower the `Transparency` values in `Curtains.Layers` and `WindowRows`.

## Fix 2026-12-04 (your playtest: "it rains outside but I can't see it from the back door")
- **Cause:** inside the store, all the rain sheets around the camera switched off. Only the fixed rows in front of the store windows stayed, so the back door, the shed and any other opening showed no rain.
- **Fix (WeatherClient, curtains loop):**
  - Under any roof, the camera sheets stay on.
  - A sheet only shows if its centre and both side edges are under open sky.
  - So rain shows through any door, window or past a roof edge, and never inside a room.
- **Checked in Play at full storm:**
  - From inside the back door (door opened by hand for the test, Edit mode untouched): rain falls in front of the shed, and the room stays dry.
  - Front windows: still rain, store floor dry.
  - No console errors.

## Rain audio overhaul 2026-12-04 (your brief: "Immersive Rain Audio Overhaul")
Same three scripts, no second system. Backups: `ServerStorage.WeatherBackups_2026-12-04_AudioOverhaul`.

**Found before:**
- 4 layers existed: downpour, roof, glass (3D) and wind.
- The roof was a 2D wood/asphalt loop played everywhere, not a roof you stand under.
- Inside/outside was a yes/no switch: the volumes faded, but the tone jumped at the door.
- No trees, one outside recording, no storm surges.

**Layers now (`WeatherConfig.Audio`):**

| Layer | Sound | How it's heard |
|---|---|---|
| Downpour | PSE Rainstorm Heavy Summer Downpour 2 | all around you |
| Pavement | PSE Heavy Rain 3 (on concrete, close plops) | all around you |
| Trees | "Rain on Leaves and Branches" (Roblox licensed DistroKid catalog, 120 s) | all around you |
| Wind | PSE Gods Wind Spooky Eerie 3 | all around you, rougher in gusts |
| Metal roof, over the counter | PSE Rain On Vehicle Roof Interior 1 | 3D from the roof at (16, 12.5, 26) |
| Store roof | PSE Rain Splatty Asphalt And Wood Roof 1 | 3D from (-6, 12.5, 30) |
| Pump canopy | PSE Rain On Vehicle Roof Interior 2 | 3D from (0, 17, -15) |
| Glass | PSE Rain Splatty Asphalt And Wood Roof 2 | 3D on each big pane (unchanged) |

- Pro Sound Effects had no trees or leaves recording. That layer is the only non-PSE sound.
- **Inside/outside:** one smooth value, `enclosed`.
  - Open lot 0, canopy 0.25, standing in an open doorway 0.45, deep in the store 1.
  - It eases over about a second.
  - Every outside layer fades and loses its highs with it (0 to -22 dB), and the roofs get hollower.
  - Thunder uses it too, instead of the old yes/no.
- **Doorways:** inside the store, the outside gets clearer as you walk to the front or back door (fully inside 14 studs in). A closed back door doesn't count.
- **Counter:** the metal roof sound sits right above it, so the drumming is loudest there and fades as you walk to the entrance.
- **No obvious loop:**
  - Two outside recordings.
  - Every layer slowly swells and eases on its own curve (±22%, `Audio.Drift`).
  - Each loop starts at a random point once.
  - Nothing restarts.
- **Surges (`WeatherConfig.Surge`, server, same for everyone):**
  - Every 150-300 s once rain is 0.45+, for 18-35 s with a 6 s ramp.
  - Rain +0.12, wind +0.3, roof +45%, outside rain +30%.
  - Often opens with a distant roll of thunder.
  - Never during the intro, a death scene, a hunt, an outage or right after a NightEvents event, and it backs off if one starts.
  - Test: `Weather` > `ForceSurge` = true.

**Tested in Play, full storm:**

| Spot | Downpour volume | Highs | What dominates |
|---|---|---|---|
| Counter | 0.09 | -22 dB | metal roof (7 studs away) |
| Store middle | 0.09 | -22 dB | store roof |
| Inside the front door | 0.26 | -11 dB | outside coming through |
| Under the canopy | 0.36 | -6 dB | canopy roof |
| Open lot | 0.49 | 0 dB | outside |

- Surge: ramps to 1 in 6 s, wind 0.75 to 0.85, roof volumes up.
- 9 storm sounds playing in total. No console errors.

**Not tested:**
- **2 players:** needs Test > Clients and Servers, which I can't start from here. All shared state is the server's `Surge`, `Rain` and `Wind`, and each player's audio is local, so it should match.
- **Phone:** same 9 sounds and no extra particles. Cheap, but not run on the Device Simulator.
- **Your ears:** I can't hear the mix. Tune `Audio.*Volume`, `RoofEmitters[].Volume` and `Surge.*Boost`.

## Open
- **Not tested with 2+ players.** All shared state is server attributes, so it should match. Run Test > Clients and Servers > 2 players to confirm.
- **Not heard yet:** the mix needs your ears. Tune `Thunder.Kinds.*.Layers[].Volume` and `Audio.*Volume` in WeatherConfig.
- Not tuned for the phone: it uses half rain particles, no splashes and the same audio. Check on the Device Simulator.
- Unrelated: the DeliveryVan meshes in `ServerStorage.VehicleFleet` are archived assets (console errors). The van spawns without them.
