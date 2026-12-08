---
type: design-doc
status: ready (V1 head on V2 body)
created: 2026-12-03
---
# Night Shift - Protagonist Model

Scene plan: [[projects/roblox/design-docs/Night Shift - Opening Cutscene Plan|Opening Cutscene Plan]]

## Source
- Character sheet "MAIN CHARACTER - NIGHT SHIFT" (front, 3/4, back). Sent 2026-12-03.
- Decided: built as a **young adult (20-24)**, not the kid on the sheet, to match the story and voice script. Same clothes, face and colours.

## Build
- Roblox AI avatar generator (`generate_avatar`, npc pipeline, dynamic head, standard R15, not R15+). Generated twice.
- **Use `ServerStorage.AssetStaging.Protagonist`**: V2's body (plain vest back) with V1's head (the better, tired face). The head was swapped by re-pointing the Neck joint, NeckBallSocket and the head's NoCollisionConstraints to the new head. Seam hides under the collar.
- Kept for reference: `Protagonist_V1_Generated` (good face, garbled lettering on the vest back), `Protagonist_V2_Generated` (clean back, weaker face: blocky brows, not tired).
- Used in both intro sets (see Open). Keep the root anchored if you place him for cutscenes: unanchored, he falls out of the world.
- 6 studs tall, 15 MeshParts, 15 SurfaceAppearances (textures).

## Why this is easy to animate
- Standard R15 rig: the 15 joint names Roblox animations expect (Root, Waist, Neck, shoulders, elbows, wrists, hips, knees, ankles).
- Joints are AnimationConstraints (Roblox's newer joint type). Animator tracks drive them, and so does our `ActorPose` module (same joint names as the driver).
- Dynamic head with FaceControls (JawDrop, brows, lip corners, eye look): lip sync and expressions work the same way as the taxi driver.
- Clothes are baked into the body meshes, so nothing flaps loose or clips when he moves.
- Tested 2026-12-03 on `Protagonist`: Roblox's default R15 walk (507777826) plays cleanly, head follows the body; FaceControls JawDrop and brows work on the swapped head.

## Matches the sheet
- Messy black hair, tired droopy eyes, dark circles, flushed cheeks and nose.
- Grey collar under a navy/rust striped sweater, olive-brown vest with chest and lower flap pockets and a reflective stripe front and back.
- Belt, fingerless gloves, faded jeans with rolled cuffs, black work boots.

## Open
- ~~Garbled lettering on the vest back~~: fixed by V2's body (2026-12-03). V2's back has three plain reflective stripes instead of one.
- Missing: chest flashlight, hip flashlight holster, keys, belt pouch. Better as separate props anyway: the flashlight is a gameplay item, so it should be a Tool/accessory on `RightGripAttachment`, not baked in.
- ~~Not yet swapped in~~: swapped into the intro sets 2026-12-04. Bedroom `Workspace.IntroSets.BedroomSet.Protagonist` (scale 1.013), taxi `TaxiSet.Passenger` (scale 0.729), roots anchored, no collisions. Every pose in `IntroConfig.Poses` was converted to his joints: same look, max error about 1.2 deg. Base pose lowers the arms a little (shoulders 6 / -8 deg) so they don't float.
- Face softened 2026-12-04 (both copies): head `SurfaceAppearance.Color` tinted warm (255, 236, 222), `FaceControls` Left/RightInnerBrowRaiser 0.3 (tired, not scowling; the taxi scene only animates the jaw, so it stays). Taxi face fill light was tried, then removed (made him glow once the cab got brighter). Checked in Play on the "You know it?" close-up.
- Still open: the brow *shape* is ragged in the texture itself. Fixing it means editing the head texture and uploading it as a new image (permanent asset).
- StarterCharacter: not needed, the game is first-person.
