# Handoff: import the Lamplighter walk animation

For: the Claude working in VS Code with the Roblox Studio MCP. Written 2026-11-30.
Read first: `CLAUDE.md` (how yungpl4to wants to work), devlog `projects/roblox/devlog/2026-11-28.md` section "Lamplighter rig + animations".

## Goal
Get the stylised Lamplighter walk into the open Night Shift place as a KeyframeSequence, play it on the preview rig, and show the user. Do not wire it into the live game yet.

## What exists
- `build_walk_ks.lua` (this folder). Run it as Studio code (Command Bar or MCP run-code). It:
  - finds `Workspace.LamplighterRig`, falling back to `Workspace.LamplighterRig_Preview` (it errors clearly if neither exists)
  - builds `KeyframeSequence` `LamplighterWalk` (Loop on, Priority Movement) from retargeted mocap + style settings (4.6 s stride, uneven limp split, 8 deg forward lean, lantern arm nearly still)
  - puts it in the rig's `AnimSaves`, replacing an older `LamplighterWalk` if there is one
  - returns `keyframes 33 over 4.6s`
- `giant_walk.json` + `retarget_walk.py`: source data and the Blender retarget. Only needed to regenerate.
- The rig: `ServerStorage.LamplighterRig` (37 Motor6D, AnimationController + Animator). Preview copy: `Workspace.LamplighterRig_Preview` (has AnimSaves).

## Steps. Stop after each and check.
1. Confirm the MCP reaches Studio and Night Shift is open: list Workspace children. Note which rig is there.
2. Run all of `build_walk_ks.lua` in Studio. Expect `keyframes 33 over 4.6s`.
3. Check `AnimSaves.LamplighterWalk` exists, with 33 Keyframes, and that the Pose tree starts at `HumanoidRootPart` > `Torso`.
4. Preview: load it on the rig's Animator, play it looped in Edit mode or a Play test, and take a screenshot or two mid-stride. Check the output for errors and warnings.
5. Show the user. The look should be slow, heavy, limping, head slightly tilted and down, lantern arm almost still, feet not sliding through the floor. If something looks wrong, tune the style block at the top of the script (`CYCLE`, `SPLIT`, `LEAN`, `AMP`, `BOB`, `SWAY`) and re-run. It is safe to re-run because it replaces the old KeyframeSequence.

## After the user signs off (not part of this task unless asked)
- Publish: the user right-clicks `AnimSaves` > `LamplighterWalk` > **Save to File** into `projects/roblox/assets/lamplighter/`, then upload via Open Cloud (assetType Animation, `model/x-rbxm`) and add the ID to `ReplicatedStorage.LamplighterAnimations`.
- The in-game Lamplighter still uses the code-driven body. Switch over only once all 6 animations exist (devlog 11-28).

## Done when
`LamplighterWalk` is in AnimSaves and plays on the preview rig, the output has no errors, and the user has seen a screenshot. Add a line to today's devlog.
