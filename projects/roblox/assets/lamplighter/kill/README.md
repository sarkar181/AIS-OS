# Lamplighter kill: coat opening + tendrils

Built 2026-11-30 in Blender 5.3 from `../lamplighter_rig_parts.glb`. Storyboard: `kill_storyboard.png`. Coat test: `lit_sheet4.png`.

## Files in `export/`
| File | What | Tris | Bones |
|---|---|---|---|
| Lamplighter_Torso.fbx | New Torso, coat front cut out. Replaces the old Torso | 2,499 | 0 |
| Lamplighter_CoatFront.fbx | Left + right coat panels, skinned | 4,436 | 19 (`CoatRoot`, `Coat{L/R}{row 1-3}_{1-3}`) |
| Lamplighter_CoatVoid.fbx | Black cup behind the panels | 4,373 | 0 |
| Lamplighter_Tendrils.fbx | 6 tendrils, skinned | 6,996 | 73 (`TendrilRoot`, `T1..T6_1..12`) |
| placement.json | Offsets from the old Torso centre | | |
| InstallCoatAndTendrils.lua | Command Bar script: place, swap Torso, wire joints, set looks | | |

Coat bones: row 1 = hem/knee, 2 = hips, 3 = chest. `_1` is the hinge at the side seam, `_3` is at the front edge. Opening = rotate around the vertical axis, hem most.
Tendrils: T1 waist, T2/T3 arms, T4/T5 shoulders, T6 free. Bones run root (inside the void) to tip, 12 per chain.

## Import into Studio
1. Open the Night Shift place. **Home** tab → **Import 3D** (or **File → Import 3D**).
2. Pick `Lamplighter_Torso.fbx`. In the import window:
   - **File General → Scale Unit**: Stud (it should read about 7.2 studs tall).
   - **Rig General → Rig Type**: None for Torso and CoatVoid. For CoatFront and Tendrils leave it on the detected rig (keep bones).
   - Turn **Insert In Workspace** on. Click **Import**.
3. Repeat for `Lamplighter_CoatVoid.fbx`, `Lamplighter_CoatFront.fbx`, `Lamplighter_Tendrils.fbx`.
4. Check the Explorer: each import should be a Model in Workspace with a MeshPart named `Torso`, `CoatVoid`, `CoatFront`, `Tendrils`. CoatFront and Tendrils should have Bones inside.
5. **View → Command Bar** (or **Window → Command Bar**). Paste all of `InstallCoatAndTendrils.lua`, press Enter.
6. Output should say `Bones in rig: 92`. Drag a copy of `ServerStorage.LamplighterRig` into Workspace and check: coat looks closed and normal, no hole, tendrils invisible.

If the coat sits in the wrong place or is mirrored, stop and send a screenshot. Undo with Ctrl+Z.

## Still to build
- Server capture state + hunter-to-rig swap at the grab (stage 3)
- Coat open, tendril reach/wrap/pull, swallow, camera (stage 4)
- Spectate hand-off + respawn restore (stage 5)
