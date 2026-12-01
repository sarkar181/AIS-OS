# Handoff: Lamplighter "consume and replace" kill sequence

For: the Claude working in Studio (VS Code + Roblox Studio MCP). Written 2026-11-30.
Read first: `CLAUDE.md` (how yungpl4to wants to work), `projects/roblox/design-docs/Night Shift - Design Doc.md`, devlogs `projects/roblox/devlog/2026-11-27.md` + `2026-11-28.md` (death scene, rig, DeathSceneOutside), this folder's `README.md`.

## Goal
Replace the Lamplighter's current grab + cap-lift kill with a slow cinematic. Its coat opens onto a black void, thin black tendrils come out, wrap the player and pull them inside, the coat closes, then the EXISTING ending plays (black, switch click, window shot of it behind the counter in your cap and name tag). It is not just killing you. It consumes you and takes your place.

Look: slow, deliberate, quiet. No gore, no jumpscare, no cartoon or octopus tentacles. Storyboard: `kill_storyboard.png`.

## What already exists (built in Blender, NOT yet in Studio)
`export/` holds 4 FBX files + `placement.json` + `InstallCoatAndTendrils.lua`. See `README.md` for the import steps and bone names.
- New `Torso` (coat front cut out), `CoatFront` (skinned panels, 19 bones), `CoatVoid` (black cup), `Tendrils` (skinned, 73 bones).
- Coat bones: `Coat{L|R}{1..3}_{1..3}`. Row 1 = knee/hem, 2 = hips, 3 = chest. `_1` = hinge at the side seam, `_3` = front edge. Open = rotate each bone about the vertical axis. In Blender the right panel was +angle and the left -angle. Re-check after import, since the axis conversion can flip signs. Tested factors: row hem 1.0 / hips 0.85 / chest 0.55, segment 1.0 / 0.25 / 0.15, open 80-100 deg.
- Tendrils: `T1` waist (10 studs), `T2`/`T3` arms (9), `T4`/`T5` shoulders (8), `T6` free (7). 12 bones each, root inside the void, bind pose pointing straight forward.
- Void: Material Neon, Color 0,0,0. That renders flat pure black, which reads as endless depth.

**Unverified:** the install script has never run, and nothing confirms the FBX axes match the old rig (it could come in mirrored or offset). Step 1 below checks this.

## Constraints (do not break)
- Lamplighter AI, flashlight defense, darkness-only kills, the 1.5 s grab window (flashlight or light still interrupts it), money, night progression, the paid revive (`DeathScene` offerChoice / grantRevive), co-op (1-4 players, caught = spectate till dawn).
- The server owns the caught/dead state. The cinematic camera runs only on the victim's client. Every client sees the coat, tendrils and pull-in.
- Never trigger twice per victim. Never more than one capture at a time per Lamplighter.
- Respawn or revive must restore camera, controls, character and lighting (see the camera-stuck bug fix in devlog 11-27).
- Keep the existing ending (`DeathSceneOutside`).

## Stages. Stop after each one and show the user (screenshots). One stage at a time.
1. **Install + verify.** The user imports the 4 FBX by hand (README steps) or you do it via MCP. Run `InstallCoatAndTendrils.lua`. Check: 92 bones, coat looks closed and normal, no hole, not mirrored, existing rig animations still play. Commit nothing broken: there's a backup and Ctrl+Z.
2. **Coat + tendril drivers (client module, preview only).** A ModuleScript that, given the rig, can:
   - `setCoatOpen(0..1)` by rotating the coat bones about world-up at their hinge
   - drive each tendril chain along a curve (path following, below)
   Preview it in Studio on `LamplighterRig_Preview`. Tendrils must bend smoothly and move independently (noise and phase per tendril), never stiff or in sync.
3. **Server capture state.** Hook in where the grab succeeds (`Lamplighter.kill` → `DeathScene.play`):
   - set a `Capturing` guard
   - swap the in-game hunter (11 rigid mesh parts) for a clone of the jointed rig at the same CFrame
   - anchor and restrict the victim
   - send every client one message: `{victim, rig, startServerTime = workspace:GetServerTimeNow(), seed}`
   - after the sequence length, mark the victim caught and continue into the existing death/spectate/revive flow
   Validate everything server-side, and rate-limit any client→server remote.
4. **The sequence on every client,** timed from `startServerTime` so all players stay in sync:
   - 0-2 s approach: total silence, head tilts slowly, arms hang low, lantern swings gently
   - 2-4.5 s: arms rise, coat opens
   - 4-6 s: tendrils emerge from the void, curling and reaching
   - 6-8 s: T1 wraps the waist, T2-T5 reach the arms and shoulders
   - 8-11 s: the victim is pulled smoothly into the void (no teleport), coat opens wider. As each part passes the coat line, fade and shrink it (`Model:ScaleTo` on a client-side visual copy, or `LocalTransparencyModifier` on the real character).
   - 11-12.5 s: victim gone, coat closes slowly, tendrils slide back in
   - 12.5-15 s: perfectly still, then the head turns to where the victim stood and tilts to match the victim's last camera roll/pitch (the server sends it in the capture message), and the lantern glows
   - Then the existing black → click → `DeathSceneOutside`
   The victim's client also runs the cinematic camera: slow moves, held pauses, no shake.
5. **Hand-off + cleanup.** After the ending, go into the existing spectate (or the CONTINUE / START OVER choice). On respawn or revive, restore camera, controls, transparency, scale and lighting, and remove the visual rig. Test: solo death, 2-player (victim's view + teammate's view), revive, start over, everyone caught, flashlight interrupting the grab before capture starts, and two players caught close together.

## Tendril path following (method proven in Blender)
For each chain, every frame:
- `head` = bone 1's root position.
- For bone k (1..12): `target = P(k * seg)`, where `seg` = length / 12. Point bone k so its tip lies on the target, then the next bone starts from that tip. Measure each bone's "along" axis from the rest pose at init: the vector to its child, in bone space.
- `P(s)` = a cubic Bezier from the root (tangent = forward) to an entry point on a circle around the target limb, then a wrap around that circle (radius about 1.18 for the waist, 0.55-0.6 for arms and shoulders, slight rise per turn). Unattached tendrils use a curl path whose bend grows toward the tip, plus slow noise.
- Emerging: only the first `e * length` of the chain follows the path outside. The rest coils tightly just behind the void surface, where the black hides it.
- Set the pose with `Bone.Transform` (rotation in the bone's local space), or by writing the bone's CFrame directly. Pick one and stay consistent.
- Budget: 73 bones × up to 4 players. Only update while the sequence is playing and the rig is within about 150 studs of the camera.

## Done when
All stages pass on a 2-player local server with no errors or warnings in client or server output, and the user has signed off on how it looks. Add a devlog entry to `projects/roblox/devlog/`, and suggest a decisions-log line for the kill redesign.
