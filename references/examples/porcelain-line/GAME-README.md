# Horror game: project home

Set up 2026-11-16. TJ's game details haven't arrived yet; this folder holds the research and setup so work can
start the moment they do.

## Target place
| What | Value |
|---|---|
| Studio place | **Metro Anomaly [HORRROR]** (open in Studio) |
| placeId / universeId | 129381669307387 / 10777093932 (saved to the cloud) |
| State on 2026-11-16 | Fresh Baseplate: no scripts, no UI, default daytime lighting (ClockTime 14.5, FogEnd 100000), Sky + Atmosphere + Bloom + SunRays + DepthOfField. ServerStorage has `MHGArtUploader` (a BindableFunction left by the art export tool `tools/studio/export.luau` in my-roblox-game / restore-game; harmless). |

## Status (2026-11-17): playable end to end
- **Game: Porcelain Line [Anomaly].** Spec: `docs/superpowers/specs/2026-11-16-porcelain-line-design.md`.
  Plans M1 to M5 are in `docs/superpowers/plans/`. Decisions log: `docs/brainstorm-decisions.md`.
- Built: the run (10 cars, hidden timer, gun, 31 anomalies incl. rule cars, special cars and 2 duo-only), the
  terminus ending, the station lobby with party/board/gallery/locker/Line Pass, cosmetics, hints, badges,
  settings, phone controls. Store art in `marketing/`.

## How to test (Studio)
| What | How |
|---|---|
| The train | Press Play. Studio plays the run (car 10 down to the terminus). |
| The station lobby | Set `DEBUG_MODE = "lobby"` in `ReplicatedStorage.Shared.Config` (put it back to `nil` after). BOARD THE TRAIN really teleports into a run server, even in Studio. |
| Phone layout on a PC | In Play, give your player the attribute `ForceTouchUi = true`. |
| Duo | Test → Clients and Servers, 2 players, lobby mode; invite, accept, board. |
| Keys | Mouse aim/fire, right mouse sights, F flashlight, H hint token, P settings, G emote (lobby). |

## Still needs TJ
- Night Shift subscription: create it on the dashboard (Open Cloud can't) and put its `EXP-...` id in
  `Shop.NIGHT_SHIFT.id`. Every other store item and badge exists and is wired in (`marketing/store/README.md`).
- Done 2026-11-17 through Open Cloud: the experience is renamed Porcelain Line [Anomaly] with a description, and
  the icon and thumbnail are set. It's still private.
- Published privately on 2026-11-17 as place version 94 (the v93 save), through Open Cloud. Only people with
  access can join. Making it public is TJ's call. Nothing is pushed to git.

## Direction (2026-11-16)
TJ wants a game like the Steam game **Metro Anomaly** (KEXO, 6 Nov 2026). We build an **original** game in its
genre: same kind of loop, our own name, characters, anomalies, art and audio. Rename the place before publishing.
The genre-vs-theirs line is in `research/metro-anomaly-report.md` §6.

## Research (read these before designing or building)
- `research/metro-anomaly-report.md`: **start here.** Everything about Metro Anomaly: rules, run structure, all 52
  anomalies with video timestamps, look, reception, and what we may and may not use.
- `research/metro-anomaly-watched.md`: companion to the report. One row per anomaly (all 52) with the in-game
  gallery hint and a shoot / don't / attacker / reflection flag, full credits, YouTube table, Roblox build notes
  (fake reflections, look-away checks). Frame contact sheets in `research/metro-anomaly-frames/`.
- `research/metro-anomaly-web.md`: web sources, the fan guide's selection rules, achievements.
- `research/roblox-anomaly-market.md`: 31 Roblox anomaly games with CCU and visits, the IP policy, gaps.
- `research/design-digest.md`: sub-genres (Doors, Pressure, Piggy, Forsaken, 99 Nights, Grace, Dandy's World),
  pacing numbers, monster rules, the first 5 minutes, live ops, monetization, craft bar, gotchas, links.
- `research/tech-digest.md`: monster chase AI, monster animation, horror audio, dark lighting, interaction,
  lobby → reserved-server flow, procedural rooms, anti-exploit, reference images, symptom → fix rows.
- Vault (source copy, newer than the installed plugin): `C:/Vaults/fwjelaa/fwjelaa vault`.
  Search: `python "C:/Vaults/fwjelaa/fwjelaa vault/_tools/vault.py" "<question>"`.

## Vault gaps
- **No note on anomaly-spotting games** (the "Exit 8" / looping-corridor genre that the name "Metro Anomaly"
  suggests), and nothing on metro, subway or train-station settings. If that's the genre, research it on the web
  and the live charts (`fwjelaa:market-analyst`, `/fwjelaa:trend-game`) before locking the design.

## Tools and their state (checked 2026-11-16)
| Tool | State | Use it for |
|---|---|---|
| Roblox Studio MCP | Connected (2 places open) | Building, scripting, playtests. Studio MCP only while TJ is using the PC: no desktop screenshots or clicks. |
| MapKit (`C:\claude stuff\roblox-maps`, `/make-map`) | `run.py check` = ALL GOOD (Python 3.14.6, Pillow, numpy, Blender 5.1, Open Cloud key for user 4361599481) | Realistic dark environments: the `horror-house` and `backrooms` styles, scanned CC0 props, PBR textures, HDRI skies. Examples: `maps/farmhouse-night`, `maps/backrooms-level-0`. |
| Blender (headless, via MapKit) | OK | Prepping props and textures in the background. |
| Blender MCP (live) | **Not connected** (addon handshake failed: Blender isn't open or its MCP server isn't started) | Only needed for `/make-model` or hand modelling. To fix it: open Blender, then Preferences → Add-ons → Blender MCP → Start MCP Server (update first with `uvx mcp-for-blender install-addon` if asked). |
| Open Cloud API key | OK (`%USERPROFILE%\.fwjelaa\roblox-open-cloud.key`) | Uploading textures, meshes, sounds. Uploads only load for the account that made them. |
| ForgeGUI MCP | Available | Generated sound effects, music, images, GUI. |

## Skills to reach for
- Design: `superpowers:brainstorming` first, then `/spartan:spec` → `/spartan:plan` → `/spartan:build`.
- Market and verdicts: `/fwjelaa:trend-game`, `/fwjelaa:debate`, `/fwjelaa:council`.
- Map: `/make-map` (horror-house, backrooms or a custom style), `fwjelaa-worldbuilding` for layout critique.
- Monster: `fwjelaa-system-builder` / `fwjelaa-systems`, `make-anim`, `make-model` (needs live Blender).
- Audio: `fwjelaa-sfx` (licensed Creator Store audio only), ForgeGUI sound effects and music.
- Feel: `fwjelaa-vfx` (camera shake, hit-stop), `fwjelaa-ui` / `fwjelaa-ui-builder`, `fwjelaa-tutorial`.
- Safety: `fwjelaa-secure-remotes`, `fwjelaa-anti-exploit-review`, `fwjelaa-datastore-safety`,
  `fwjelaa-monetization-compliance`, `fwjelaa-performance-audit`.

## Questions for TJ when the details come
1. Genre spine: anomaly-spotting loop, Doors-style room run, chase / killer rounds, survival nights, or story chapters?
2. Solo or co-op (party size)? Lobby plus run servers, or one server?
3. Look: realistic (MapKit horror-house/backrooms pipeline) or stylized?
4. The monster(s): what they are, how they hunt, and the counter for each.
5. Session length, and how money is made (cosmetics, revives, passes).
