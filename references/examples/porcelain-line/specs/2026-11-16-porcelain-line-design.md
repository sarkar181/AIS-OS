# Porcelain Line [Anomaly]: design spec

Date: 2026-11-16 · Owner: TJ · Status: **draft for TJ's review**
Sources: `docs/brainstorm-decisions.md` (every decision and its date), `docs/anomaly-list-draft.md` (the 29
anomalies), and `research/` (Metro Anomaly report, Roblox market, vault digests, look test).

## 1. What we're making
An original Roblox anomaly-horror game in the genre of the Steam game *Metro Anomaly* (KEXO, 2026). You ride a
modern late-night metro on a rainy night through 10 cars. In every car, one of the faceless porcelain commuters isn't
human. You have one bullet. Find the fake, shoot it, and move on. A mistake sends you back to the first car. Play solo
or as a duo.

**Audience:** Roblox players on phone and PC who like anomaly and horror games, and streamers.
**Success at launch:** players finish a run (about 30-45 min), come back for the anomaly gallery and updates, and buy
cosmetics.

## 2. Reference line (agreed)
**We keep Metro Anomaly's structure and feel:**
- one bullet per car;
- cars counting down;
- a mistake resets the run;
- rule cars;
- faceless suited passengers whose face turns scary on the reveal;
- a gallery of found anomalies, with hints.

**We don't take** its name, character design (bald clerks in black suits with red ties), its 52 specific anomalies,
its mustard carriage look or its driver-cabin ending. Our anomalies, setting, characters, art, audio and ending are
our own.

**Feel to match (TJ, 2026-11-16, from two reference playthroughs; see `research/reference-findings-2026-11-16.md`):**

- dark, warm lamps with real darkness between them;
- random flickers and short blackouts;
- no HUD;
- slow, close watching of identical, busy passengers;
- the window reflection as part of the puzzle;
- a right shot is a spasm and a slump, never a break-apart;
- a fail is a blackout, then a lunge into the camera, then a fall to the floor and a restart;
- pressure from a heartbeat, not a visible clock.

## 3. Players and hosting
- **Players:** solo or duo (2 players max).
- **Lobby place:** a realistic station platform. Players queue solo or invite a friend, then the party teleports to its
  own private run server (`TeleportAsync` with `TeleportOptions.ReservedServerId`; `ReserveServerAsync` and
  `TeleportPartyAsync` are deprecated, per `research/tech-digest.md`). The run server keeps a run-guard record so a
  reserved id can't be reused.
- **Prank scares** (cosmetic) and lobby emotes happen only in the lobby.

## 4. The run
| Rule | Detail |
|---|---|
| Length | 10 cars. The car's LED route display shows how many stops are left to the terminus; this is the only progress counter. |
| Passengers | 2-4 porcelain commuters per car (mostly 3). Exactly one is fake. Every car has a fake. |
| The gun | One bullet per car. Aim down sights, then shoot. Solo: you always hold it. **Duo:** one player holds the gun for the car and the other spots and calls it out; the gun passes to the partner at the next door. |
| Timer | About 45 s per car, **hidden** (no clock on screen or on the LED; TJ, 2026-11-16). A heartbeat fades in about 15 s before the attack and speeds up until the fake attacks. Tune it in playtests. |
| Correct shot | One gunshot. The fake **spasms** for about 2 s: dark eyes and a mouth appear on the blank porcelain and an arm flings out. Then it slumps and stays slumped. Nothing breaks, and the other passengers don't react. The anomaly goes into the gallery, and the next door unlocks with a clunk. |
| Fail | Shooting a real passenger, missing, running out of time, or breaking a rule triggers the **reveal**: lights out, then the fake lunges into the camera with its face showing, the camera is knocked to the floor, black, and the run restarts at car 10. In a duo, both players restart. |
| Rule cars | The rule appears on the LED display or the ads (for example "PLEASE STAND CLEAR OF THE WINDOWS"). Breaking it is a fail. |
| Hints | A free hint after dying twice to the same anomaly (it names the anomaly type, never the passenger). Paid hint tokens are in §9. Hints can be turned off in settings. |
| Selection | Anomalies you haven't found yet come first. The same anomaly never appears twice within 2 cars. Hard ones appear in later cars. Duo-only anomalies appear only in duo runs. |
| Ending | Clear car 1 and the train reaches the terminus. The platform is packed with porcelain commuters who all turn toward you, and your reflection in the door glass is porcelain too. Credits roll, and the run counts as cleared. |

## 5. Anomalies
**29 ship at launch**, all from `docs/anomaly-list-draft.md`:

| Group | Count |
|---|---|
| Body | 7 |
| Behaviour | 5 |
| Props | 5 |
| Reflection | 4 |
| Rule cars | 4 |
| Duo-only | 2 |
| Attackers | 2 |

Every tell must read at phone size (844 px wide), and audio-only tells also get a visual cue. New anomalies arrive in
updates; each update refreshes the Line Pass (§9).

## 6. Characters
- **Porcelain commuters: one man, dressed the same (TJ, 2026-11-16).** A realistic adult of normal height and build,
  with no clipping and no bare patches.
  - **Head:** glossy white porcelain, sculpted in the mesh with a brow, nose ridge and shallow eye hollows, but no
    eyes or mouth.
  - **Uniform, the same on every passenger:** a charcoal-grey overcoat over a grey suit, a white shirt, no tie, and a
    lanyard ID badge.

  They're not KEXO's clerks (no black suit, no red tie, no bald head) and not Slender Man (normal height).
- **Variety** comes from what each passenger is doing (phone, book, newspaper, cup, watch, dozing) and their props, not
  from outfits. Normal passengers fidget, so a movement alone is never the tell.
- **Pipeline (proven 2026-11-16):**
  1. ForgeGUI generates an A-pose GLB.
  2. `forge_import.py` scales it to real size, runs make-map's Blender prep (under 20k triangles) and uploads it with
     TJ's Open Cloud key.
  3. An Asset Delivery fetch, a Lune slim and `DeserializeInstancesAsync` load it into Studio.
  4. Studio Avatar Auto Setup ("Development", R15+) rigs it.
  5. Restore `SurfaceAppearance.ColorMapContent` on all 15 parts, because Auto Setup empties it.

  The result is a full R15 rig on AnimationConstraint joints, with finger, spine and head bones, so standard R15
  animations and scripted poses work.
- **Body anomalies** move joints (head turned all the way round, long arms, backwards body). Bones can't be scaled at
  runtime, so "stretching" means moving joints apart.
- **Reveal face:** dark, wet-looking eye hollows and a gaping mouth appear on the blank porcelain. This is our own art,
  made with ForgeGUI. It shows in the death spasm and in the fail lunge, never on a living passenger. No cracking.
- **Animations:** idle-seated variants (phone, reading, dozing, looking out of the window), the brake sway, the stand
  and walk for attackers, and the reveal lunge.

## 7. World, look and sound
- **Style: realistic.** ForgeGUI makes every prop, character and poster (fictional brands only). CC0 ambientCG
  materials, made with make-map's `run.py material`, cover tiled surfaces: scuffed rubber floor, painted steel,
  worn vinyl.
- **The car (TJ, 2026-11-16): an old, worn night metro car.**
  - dark teal-green painted steel walls;
  - long bottle-green worn vinyl benches;
  - yellowed tungsten lamps, one per seat bay, with real darkness between them;
  - a scuffed dark rubber floor;
  - grab poles and overhead rails;
  - a painted car number by each end door;
  - aged ad frames;
  - end doors with a window that shows the chain of cars ahead, joined by a short dark passage;
  - an LED route display showing only the stops left (no clock).

  Cars repeat with variations (seat layout, ads, props) so they don't feel identical.
- **Flicker:** the lamps dip at random every 30-60 s, and now and then go fully out for 1-2 s. It runs on a seeded
  schedule so it can also cover anomaly changes.
- **Rainy night:** rain streaks on the windows, dripping umbrellas, wet footprints, and rain and track sounds.
- **Outside the windows:** the tunnel. Its lights sweep past, there are cables along the wall, and now and then a dim
  station goes by.
- **Reflections:** the windows show a fake reflection, a mirrored copy of the car and its passengers behind slightly
  see-through dark glass. It runs on the client and is updated per frame only for the passengers. Reflection
  anomalies (an extra or missing reflection, a reflection facing you) live only in that copy.
- **Lighting:** `LightingStyle` Realistic with `PrioritizeLightingQuality` on (`Lighting.Technology` is deprecated and
  script-locked). Blackout moments come from anomalies and rules.
- **Audio: few sounds (TJ, 2026-11-16).** The full list is:
  - a low train rumble and track clatter;
  - rain;
  - the door clunk;
  - the heartbeat;
  - a real pistol report with a short carriage echo;
  - one jumpscare sting.

  There is no shatter sound. Sounds come from ForgeGUI sound effects or licensed Creator Store audio. The heartbeat
  sits on a protected sound group that the music slider can't mute.
- **Lobby:** a realistic station platform at night with the train waiting, a queue board, the shop and the gallery.

## 8. Player kit and controls
- **Pistol:** one bullet per car. Hip aim, and aim down sights through a round rear sight. No HUD (TJ, 2026-11-16): no
  ammo text and no crosshair by default. The "no bullet" state is the trigger clicking dry while the gun twitches.
- **Phone flashlight:** toggle it on and off. Used in blackouts. Banned in "Quiet Car".
- **Interact:** grabbing the handrail (rule car "Hold On") and opening doors.
- **Phone controls:** move stick, swipe to look, an aim button, a fire button and a flashlight button. Every tell is
  checked at phone size.
- **Settings:**
  - hints on or off;
  - crosshair;
  - flash and shake reduction;
  - a photosensitivity and jump-scare warning on first launch;
  - volume groups.

## 9. Money (locked list)
| Item | Type | Price (Robux, to confirm) |
|---|---|---|
| Gun skins (chrome, gold, porcelain white, rain-soaked steel) | Cosmetic | 99-299 |
| Shatter effects (black glass, gold dust, ash, petals) | Cosmetic | 149-199 |
| Phone cases and flashlight colours | Cosmetic | 49-149 |
| Lobby emotes | Cosmetic | 75-149 |
| Line Pass (free track plus paid track, refreshed each update) | Pass | about 399 |
| Night Shift Club (daily hint token, monthly exclusive cosmetic, name colour) | Subscription | tier to confirm on the dashboard |
| Prank scares (sent to your duo partner, lobby only) | Developer product | 19-49 |
| Hint tokens (name the anomaly type) | Developer product | 49 for one, 199 for five |

**Rules:**
- Nothing buys you past a mistake.
- No purchase prompts during a run.
- No paid random items.
- Prices are read with `GetProductInfoAsync`.
- One server script owns `ProcessReceipt`; it's idempotent and backed by a DataStore.

## 10. Progression and live ops
- **Saved per player:**
  - the anomaly gallery (29 at launch);
  - runs cleared and best time;
  - cosmetics owned and equipped;
  - hint tokens;
  - Line Pass progress.
- **Badges:** first clear, all anomalies found, every rule broken once, a duo clear.
- **Updates:** new anomalies, a Line Pass season and time-limited events with real end dates. Each update gets dated
  patch notes.

## 11. Technical architecture (high level)
- **Server authority:**
  - The server owns the run state, the timer, which passenger is fake and the bullet count.
  - The client sends only "fired at this point". The server validates line of sight with a raycast and decides hit or
    miss.
  - Fails and the reveal are triggered from the server.
- **One physical car:** it's built from a template and re-dressed between stops behind a fade, using a seeded layout.
- **Data-driven anomalies:** each anomaly is one module with `id`, `group`, `requires` (fit rules such as minimum
  passengers or a free seat), a `server(ctx)` part (state and props) and a `client(ctx)` part (poses and per-frame
  visuals, because joint Transforms don't replicate). Adding an anomaly means adding a module.
- **Systems:** run manager, car builder, anomaly director (selection rules), gun, rules, reflection (client), reveal,
  hints, gallery and data, shop and receipts, lobby and matchmaking, and the duo gun hand-off.
- **Data:** a DataStore with session locking for the profile (gallery, cosmetics, tokens, pass).
- **Security:** never trust a client hit, rate-limit fire, and check movement speed.
- **Performance budget (phones):** under 500k triangles and 500 draw calls per view. Commuters are about 15k triangles
  each, so 4 per car is fine.

## 12. Production notes
- **ForgeGUI publishing:** ForgeGUI's own Roblox publish connection is rejected (HTTP 401), so assets go through TJ's
  Open Cloud key instead. TJ can reconnect ForgeGUI at forgegui.com/forge-mcp.
- **make-map:** its Studio kit can't install through the Studio MCP right now (the Studio Assistant HTTP allowlist
  blocks `127.0.0.1`). Its asset tools (`run.py material`, Blender prep, upload) still work. Fixing the kit is a
  separate task.
- **Rename the place:** the Studio place is still called "Metro Anomaly [HORRROR]". Rename it to Porcelain Line before
  publishing, and give it its own thumbnail and icon (a default thumbnail isn't eligible for Home).
- **Don't overwrite** the `_LookTest` folder: it holds the test car and the rigged commuter.

## 13. Build order (each milestone gets its own implementation plan)
1. **M1, the core run (solo):**
   - one car template;
   - the run manager (10 cars, LED countdown, timer);
   - the gun (server-validated);
   - a placeholder reveal with the reset to car 10;
   - 3 commuter variants rigged;
   - 6 anomalies from the groups whose systems exist in M1 (body, behaviour, props, attackers). Reflection and rule
     cars come in M2 with their systems.

   Playable end to end in Studio.
1.5. **M1.5, look and feel (added 2026-11-16 after TJ's playtest and the reference videos):**
   - the one-uniform commuter;
   - the old night carriage;
   - lamp flicker and blackouts;
   - the tunnel outside;
   - **the reflection system** (pulled forward from M2: the windows need it to look right, and it makes room for the
     reflection anomalies);
   - busy passengers with activity loops and normal fidgets;
   - the 6 M1 anomalies reworked as clear tells (WrongSeason and Seat Shuffle replaced);
   - the spasm death;
   - the blackout-lunge-floor fail;
   - the hidden timer with a heartbeat;
   - the real gunshot and the round rear sight;
   - the short sound list;
   - no HUD;
   - the fix for the "countdown sometimes doesn't work" bug.

   Special cars (a figure outside the window, a ceiling crawler, an aisle walker) stay in M2 as content.

   M1.5 is built as three plans, each playable on its own:
   - **M1.5a, the feel loop:** the hidden timer and heartbeat, the countdown check, the spasm death and death face,
     the blackout-lunge-floor fail, the gun with no HUD, and the sounds.
   - **M1.5b, the night carriage:** the car, the lamps and flicker, the tunnel outside, and reflections.
   - **M1.5c, one commuter:** the uniform commuter, the busy passengers, and the reworked anomalies.
2. **M2, the full roster:**
   - all 29 anomalies, including the reflection anomalies and the special cars;
   - rule cars;
   - rain;
   - the phone flashlight;
   - the hints and gallery (saved).
3. **M3, duo and lobby:**
   - the lobby place;
   - the party queue;
   - private run servers;
   - the duo gun hand-off;
   - duo-only anomalies;
   - the disconnect rules.
4. **M4, money and data:**
   - the profile DataStore;
   - the shop, Line Pass, subscription, prank scares and hint tokens;
   - receipts;
   - badges.
5. **M5, polish and launch:**
   - the terminus ending;
   - phone controls pass and performance budget;
   - settings and warnings;
   - thumbnail and icon;
   - the rename;
   - playtests.

## 14. Out of scope for launch
- Endless mode.
- More than 2 players.
- Private lobby servers.
- Rewarded video ads.
- Paid second chances.
- Easter-egg anomalies (we may add them in an update).

## 15. Open items to settle during the plan
1. ~~The reveal-face artwork.~~ Settled 2026-11-16: eye hollows and a mouth appear, with no cracking (§6).
2. ~~Visible timer or audio only.~~ Settled 2026-11-16: hidden, heartbeat only. The length still gets tuned in
   playtests.
3. ~~The 6 commuter outfit variants.~~ Settled 2026-11-16: one uniform for everyone (§6).
4. The lobby station's look and layout.
5. Duo edge cases: partner disconnects mid-run, or both reach a door at once.
6. Trademark and search check on the name "Porcelain Line".
