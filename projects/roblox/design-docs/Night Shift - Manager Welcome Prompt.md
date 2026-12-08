# Night Shift - Manager Welcome Prompt

Copy everything in the block below into a new build session. Placeholder model first, real model later.
Related: [[Night Shift - Story (The Failed Ritual)]], [[Night Shift - Opening Cutscene Plan]].

```text
Build the "Manager Welcome" in my Roblox game Night Shift (first-person, single-player horror at a gas station). Use Roblox Studio MCP.

READ FIRST
- design-docs: "Night Shift - Story (The Failed Ritual)" and "Night Shift - Opening Cutscene Plan".
- In the game: ReplicatedStorage.Intro (IntroConfig, IntroDirector, Scene5_Arrival), StarterPlayerScripts.IntroClient, ServerScriptService.Systems.IntroGate, and whatever starts the shift clock.
- Tell me your plan before changing anything.

WHAT HAPPENS (Night 1 only)
1. The cab drops the player off. The player gets control. The manager is standing in the lit front door.
2. "Talk" prompt on the manager. Dialogue shows as subtitles.
3. The manager walks the player to the register, one fuel pump and the generator shed. At each stop the player does the action once.
4. Back at the door the manager hands over a rules note, the flashlight and a name tag. The name tag date is weeks before the player applied. Nobody comments on it.
5. The manager checks their watch, looks at the treeline, hurries to their car and drives off. The 11 PM shift starts as the taillights disappear.

RULES ON THE NOTE
- Don't let the generator die.
- If someone knocks from under the counter, don't answer.
- Don't look away from the trees for too long.
The player can reopen the note during the shift.

MANAGER'S CHARACTER
Friendly on top, scared underneath. Short lines. Never stands behind the counter. Keeps glancing at the trees. Never explains the cult. Draft the dialogue and show it to me before putting it in the game.

PLACEHOLDER MODEL (I will replace it)
- Simple blocky R15 rig in one model: ServerStorage.ManagerModel, with Humanoid, Animator and HumanoidRootPart.
- No code may depend on body part looks, accessories or size. Scripts use only the model name, PrimaryPart and Humanoid.
- Default walk and idle animations.
- Swapping the model later must need zero script changes. Tell me the swap steps.

TECHNICAL
- All dialogue, positions, timings and speeds in one ModuleScript config.
- The server owns the tour step and the shift hold. Validate every remote.
- The shift clock, customers, fuel cars and night events stay paused until the manager has left.
- Skippable with a held key and a touch button. Skipping still gives the flashlight, note and name tag, and starts the shift cleanly.
- Safety net: if the manager gets stuck or errors, move to the next step or start the shift. Never softlock.
- Death, retry and Night 2+ never replay it.
- Keep IntroClient enabled. To skip the intro for testing use IntroConfig.PlayInStudio = false, and restore it afterwards.
- Works on mobile.
- Back up every script you edit into ServerStorage first.

BUILD ONE STEP AT A TIME, TEST EACH, STOP FOR MY OK
A. Placeholder manager in the door + Talk + subtitles.
B. Shift held until the talk ends.
C. Walking tour.
D. Handover + rules note.
E. Leaving by car.

DONE WHEN
A fresh Night 1 plays from cutscene to shift start with no console errors, skip works at every step, and Night 2 skips the manager.
```

## Manager model: what to send later
- R15 rig with `HumanoidRootPart` and `Humanoid`, about the player's height (5.4 studs).
- `.rbxm`, or `.fbx` if it comes from Blender (rigged).
- Name it `ManagerModel`.
