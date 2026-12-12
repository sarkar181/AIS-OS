# Night Shift - CCTV

Status: **Two-camera version built (2026-12-10)**, Milestone 1 of [[projects/roblox/design-docs/Night Shift - Lamplighter Visits Audit|the Lamplighter Visits plan]]. Detection and the warning are tested. The re-aimed feeds still need checking by eye (Studio's viewport rendered black during the test).

## How it works
- A CRT security monitor sits on the back counter, behind the till (`Workspace.NightShift_Map.CCTVSystem.CCTVMonitor`). Press E on it.
- The server decides who is watching: the player attribute `OnCCTV` (`ServerScriptService.Systems.CCTV`).
- The client shows the feeds while `OnCCTV` is true (`StarterPlayerScripts.CCTVClient`).
- **One feed at a time.** The real game camera jumps to a fixed lens, so only the shown feed renders.
- **Feeds are the camera props on the map.** Any model in `CCTVSystem.Cameras` with a `Feed` attribute (its number) and a `FeedLabel` attribute (its name) is a feed. To move a feed, move or rotate its prop.

| Feed | Name | Prop | Mounted on | Sees |
|---|---|---|---|---|
| CAM 01 | FRONT / FUEL PUMPS | Camera_05 (re-aimed) | west front canopy pillar | both pumps, the forecourt and the road: anything coming from the road |
| CAM 02 | BACK ENTRANCE | Camera_08 (moved) | generator shed, south wall, left of the shed door | the store's back door and the yard between it and the shed |

- The other 7 camera props stay on the map as decoration, with no feed (`CameraName` = "... (not wired)").
- The monitor's own screen says CAM 01 / FRONT / FUEL PUMPS, and the tape label says CCTV 1-2.

## Movement warning
- The server checks the **real** Lamplighter twice a second: is his body in the world, moving (0.6+ studs per check), inside a camera's view cone (50°, 75 studs) and not blocked by a wall? One raycast per camera, only when he's already in its cone.
- Result: `ReplicatedStorage.CCTV` attributes `Motion1` / `Motion2`. Each stays on for 4 s after his last movement.
- He's found by the tag `LamplighterBody`, not by name: `workspace.Lamplighter` is an old, disabled Script.
- Dead cameras see nothing: no detection while the generator is down.
- **On screen:** a red MOTION DETECTED CAM 0n banner above < EXIT >, the camera's MOTION light blinking red in the panel, and a short beep when it starts.
- **Tested:** walking the body across the forecourt lit CAM 01 only. Walking it through the back yard lit CAM 02 only. Both cleared 4 s after it stopped.
- Not yet: a warning when you're *not* at the monitor. That belongs to the Night 2 delivery milestone.

## Controls
- PC: E at the monitor to start. A/D or the arrow keys switch. E or Backspace leaves. **Esc can't be used**, because Roblox keeps it for its own menu.
- Mobile and gamepad: < EXIT > buttons, plus the two camera buttons in the panel. Gamepad uses the D-pad and B.
- While watching: movement, other prompts, flashlight/crouch/sprint keys and every other game screen are off. Everything is put back on exit.

## Safety
- The cameras close when you die, a death or manager scene starts (instantly), you respawn, or you end up more than 9 studs from the monitor (the server checks twice a second).
- On exit the camera is only taken back if it is still on a feed, so a death scene's camera is never overwritten.

## Power
- Watching burns 0.03 extra fuel a second on top of the normal 0.27 (about 11% more). Switching costs nothing.
- If the generator dies, the feed shows NO SIGNAL until the power is back.
- The monitor's screen, glow and LEDs are tagged `Powered`, so they go dark in outages and in the story blackout.

## The monitor screen
- **Picture:** black and white night-vision grade on your own camera while watching. `Lighting.Grade` is switched off meanwhile and put back on exit.
- **CRT layers:** line noise, grain, a slow rolling band, dark corners, a thin white frame. Same textures as `FilmFilter`.
- **Top left:** blinking REC, CAM number, camera name. **Top right:** clock, NIGHT n, tape stamp.
- **Bottom left:** POWER % (red at 15% or less) and 4 USAGE bars.
- **Bottom middle:** < EXIT >, with the motion banner above it.
- **Bottom right:** CAMERAS panel. One row per camera: its button (current one filled white) and its MOTION light.
- **Switching:** a relay click and a flick of static. **Interference:** a short static burst every 9-22 s.
- **Phones:** scales to the screen (never below 62% on touch). Overlap-checked at 800×360, 667×375, 1024×768 and 1920×1080. Camera buttons are about 90×31 px on a phone.
- **Performance:** one 15 Hz loop while watching, nothing when the monitor is off. The motion check rides on the server's existing twice-a-second loop.

## Camera-only scares (2026-12-09, testing not finished)
`CCTVClient.CCTVEvents`, rolled by the server inside the ScareDirector's gap rules. Night 1 now uses 2 of the 4:
- **Silhouette** on CAM 01: him, still, out on the road. Switch away and back: gone, or a step closer.
- **Static figure** on CAM 01 / 02: a see-through static burst with him standing in it.
- **Behind you** and **delayed feed** are off (weight 0). They need a camera inside the store, which the two-camera plan removed.
- Known: the first silhouette test didn't show the figure. Still to debug.

## Settings
`ReplicatedStorage.CCTV.CCTVConfig`: DrainPerSecond, ExitDistance, FieldOfView, LensForward, SwitchStatic, StartFeed, Look, Static, Sounds, Events, Motion (Range, HalfAngle, MinMove, Hold).

## Dev keys
- **V**: stand at the monitor and turn the cameras on, or off.
- **G**: next camera scare (opens the cameras first).
- **H**: fake movement on CAM 01, then CAM 02 (tests the warning without the AI).

Backups: `ServerStorage.Backup_CCTV_TwoCam_2026-12-10` (the six-camera version: config, server, client, DevTools, camera props, monitor). Older: `ServerStorage.Backup_CCTV_2026-12-09`.
