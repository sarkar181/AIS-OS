---
type: design-doc
status: steps 1, 2, 4, 5 done 2026-12-05; step 7 (new screens) done 2026-12-10; step 3 (hints) done 2026-12-10; step 6 (full test pass) next; main menu fixed 2026-12-10 (see 7)
created: 2026-12-05
---
# Night Shift - Mobile Plan

From [[Night Shift - Roblox Standards Gaps]] ("Mobile controls", must have before Jan 15).

## What I tested (2026-12-05)
- Studio Device Simulator, landscape, in Play during a real shift: iPhone 17 Pro (viewport 750x381) and Samsung Galaxy A06 (705x338, the small budget phone).
- Game settings: `StarterGui.ScreenOrientation = Sensor` (portrait allowed). HUD and POS use `CoreUISafeInsets`.

## What already works
- Touch buttons exist (ContextActionService) for Light, Reload, Crouch, Sprint and the rules Note.
- Thumbstick and camera drag work (default Roblox touch controls).
- Item, scanner, receipt and door prompts are tappable (ProximityPrompt does this by itself).
- Manager skip has a tap-and-hold button.

## What is broken on a phone
| # | Problem | Where |
|---|---|---|
| 1 | Action buttons overlap each other and the jump button. On the A06 the Light button is hidden completely, Sprint sits on top of Jump, "Crouch" wraps to two lines | `FlashlightClient`, `CrouchClient`, `SprintClient`, `ManagerClient` (fixed pixel `SetPosition` values) |
| 2 | POS panel: bill buttons are 29x16 px (minimum for a thumb is about 44x44). Text is 5-7 px, unreadable. Jump and action buttons sit on top of the panel | `StarterGui.POS.POSClient` |
| 3 | Keyboard hints shown on touch: "Hold [X] to skip", "STAMINA [SHIFT]", "[N] close / reopen", "FINISH CHECKOUT [Enter]" | ManagerClient, HUD, POSClient |
| 4 | Rules note opens over the middle of the screen and only says "[N]" to close. On the A06 it covers most of the view | `ManagerClient` |
| 5 | Portrait is allowed. A first-person horror game in portrait is cramped and the HUD was never laid out for it | `StarterGui.ScreenOrientation` |

## Plan (one step at a time, test each, stop for your OK)
1. **Landscape only.** `ScreenOrientation = LandscapeSensor`. One property, removes a whole class of layout bugs.
   - **Done 2026-12-05.** `StarterGui.ScreenOrientation = LandscapeSensor`. Also the jump button is removed: `StarterPlayer.CharacterJumpHeight = 0` (was 7.2; characters use JumpHeight, not JumpPower). Checked first: no game script needs jumping (the Lamplighter death scenes save and restore the jump value, which still works). Pathfinding with jumping off reaches all 16 interaction spots. On the Galaxy A06 the jump button is gone and the Light button is visible again. To undo: set JumpHeight back to 7.2 and ScreenOrientation to Sensor.
2. **One touch layout.** A small shared module places every action button in an arc around the jump button, sized from the screen height, so nothing overlaps on any phone. Short labels (Light, Reload, Crouch, Run, Note). The four scripts keep their own logic and only ask the module where their button goes.
   - **Done 2026-12-05.** New ModuleScript `StarterPlayerScripts.TouchLayout` with `TouchLayout.place(action, slot)`. Light sits in the old jump spot (Main). Reload, Run and Crouch sit on an inner arc (Left, UpLeft, Up), and Note sits on an outer arc (Outer).
   - Unit size = 20% of the usable screen height, clamped to 52-88 px. Ring buttons are 0.8x, Note is 0.7x.
   - Labels scale to fit on one line. The layout re-applies when the screen size changes or a button is re-bound. It does nothing on keyboard or gamepad.
   - The scripts changed only their `SetPosition` lines, and Sprint's title is now "Run". Backups: `ServerStorage.MobileBackups_2026-12-05_TouchLayout`.
   - Tested in Play with no overlaps and every label fitting:

     | Device | Light | Other buttons |
     |---|---|---|
     | Galaxy A06 | 56 px | 45 px, Note 39 px |
     | iPhone 17 Pro | 65 px | 52 px |
     | iPad 10th gen | 88 px | 70 px |

   - Still open, for step 5: on the iPhone the rules note covers the centre of the screen.
   - **Revised 2026-12-05 after your feedback** ("controls block the screen", "checkout blocked"):
     - Smaller cluster: unit is now 17% of height, clamped to 48-76 px, and no button goes under 40 px. The buttons are 35% see-through.
     - Note moved out of the cluster to a new `Corner` slot at the top right. The cluster is now 2 rows instead of 3.
     - New `TouchLayout.setHidden(bool)`. POSClient calls it, so every touch button hides while the checkout is open.
     - POSClient `fit()` was rewritten. On short screens the panel uses 8 px margins and has no 50% size floor. Before, on the A06 the bill buttons and GIVE CHANGE ran off the bottom of the screen.
     - Tested on the A06: cluster Light 48 px and the others 40 px, no overlap. At the till, all touch buttons are hidden and the whole panel fits (bottom at 272 of 280).
     - Bill buttons are still 32x17 px, which step 4 fixes.
     - Backups: `TouchLayout_v1` and `POSClient` in `ServerStorage.MobileBackups_2026-12-05_TouchLayout`.
3. **Right hints for the device.** **Done 2026-12-10** (Claude built it; summary at the top of the guide). Was: yungpl4to building it, see [[Night Shift - Input Hints Build Guide]]. Show "[X]" on keyboard, "Hold to skip" on touch, controller glyph name on gamepad. Switches live when the player changes input.
4. **(Replaced 2026-12-12: the POS is now one button, with a 250x138 card bottom right on phones. The notes below describe the old panel.)** **POS on phones.** Scale the panel up on small screens, bill buttons at least 44 px tall, readable text. While the POS is open, hide Run and Crouch (useless at the till) and move the panel clear of the jump button.
   - **Done 2026-12-05.**
     - Short screens (usable height under 624 px) get a phone layout at real size, not a shrunk panel. It runs full height on the right and is 42% of the width, up to 320 px. Buttons are pinned to the bottom and the item list gets the leftover height.
     - Once you're taking payment (Cash or Receipt), the list and the scanned count hide, and the cash buttons or the receipt use that space.
     - The column titles and the subtotal line are hidden on phones.
     - Big screens use the original 340x470 panel, unchanged (checked on the iPad).
     - Code: in `POSClient`, the new `layout()` and `fit()` sit after the receipt. `render()` calls `layout()` first. The `UIScale` was removed.
     - Galaxy A06 results:

       | State | Sizes |
       |---|---|
       | Scanning | list 4 rows, scrolls; FINISH 272x44 |
       | Cash | bills 49x44, GIVE CHANGE 272x40, text 11-22 px |
       | Receipt | 9-item receipt fits (146 px tall) |

     - All touch buttons hide while the POS is open (done in the step 2 revision).
     - Backup: `POSClient_beforeStep4` in `ServerStorage.MobileBackups_2026-12-05_TouchLayout`.
     - Not tested: tapping a bill on a real phone. The click handlers didn't change, only sizes and positions.
5. **Rules note on phones.** Smaller card, tap anywhere to close, Note button reopens it.
   - **Done 2026-12-05.** In `ManagerClient`:
     - The note card (`paper`) is now a TextButton with no text, so it looks the same. Tapping or clicking it closes the note, and the Note button or N brings it back. This works on every device.
     - Short screens (usable height under 400 px) get a smaller card: 36% x 72% of the screen, minimum 230x190 (was 42% x 58%, minimum 260x230).
     - Tested on the Galaxy A06: card 254x202 (was 296x230). A simulated touch tap on the card closed it, and a tap on the Note button reopened it.
     - Tested on the iPhone 17 Pro: card 270x233 (was 315x230), text readable. The iPad keeps the original size.
     - The footer text "[N] close / reopen" is left for your hint swap (step 3, hint 2).
     - Backup: `ManagerClient_beforeStep5` in `ServerStorage.MobileBackups_2026-12-05_TouchLayout`.
     - Test-tool note: Studio MCP mouse clicks land 47 px left of the target in the A06 simulator. Aim at x+47 when scripting taps.
7. **Screens built after Dec 5** (checked 2026-12-10 on the Galaxy A06, 705x338).
   - **Fine as built:** hotbar (64 px slots, clear of the touch buttons, tap switches), death choice (41 px buttons), hide label and his lines (scale-sized), note reader (fits), CCTV < EXIT > (48 px).
   - **Fixed: CCTV camera list.** Rows were 31 px with 8 px text after the phone UIScale. On touch screens, rows are now 72 px before scaling (44 px on the A06) and the text is bigger. PC is unchanged. Tapping CAM 02 switched the feed. In `CCTVClient` `loadFeeds()`.
   - **Fixed: tree menu "Walk away".** Was 25 px. It is now a fixed 44 px button pinned to the card bottom, and the answer list ends above it and scrolls. In `OfferingClient`.
   - Backups: `ServerStorage.MobileBackups_2026-12-10`.
   - **Fixed: main menu on phones** (was 14 px rows on the A06, Options/Credits rows about 12 px).
     - Screens under 500 px tall: rows 34 px, title smaller (0.24 of height), no hint line (a tap starts straight away). Options/Credits panel rows 30 px, panel moves up if it's too tall to fit.
     - Re-applies when the screen size changes. At startup ViewportSize isn't the real size yet, which first put PCs on the phone layout.
     - Settings in `MenuConfig` `C.Menu.Short`; code in `MenuUIBuilder` (`layoutForScreen`, `panel`).
     - NEW GAME now asks twice ("NEW GAME - WIPES SAVE"), like EXIT. Moving off it cancels. In `MenuController` (`armed` / `CONFIRM`).
     - Tested: A06 main menu, Options and Credits; PC layout unchanged (23 px rows, hint shown); confirm arms and cancels. Backups: `*_beforeMenuRows` in `ServerStorage.MobileBackups_2026-12-10`.
   - Left alone: Roblox's own thumbstick ring shows faintly over POWER on the cameras. Not ours, harmless.
6. **Full test pass.** iPhone 17 Pro, Galaxy A06, iPad: intro (name form + on-screen keyboard), manager talk and skip, a full night with a cash sale, generator refuel, death screen. Screenshots of each.

## Decisions for you
1. ~~**Jump button.**~~ Decided 2026-12-05: removed. Keep it, or remove it? The game never needs a jump, and removing it frees the best thumb spot for Light. Recommended: remove (a jump height of 0 makes Roblox hide the button on phones; I'd check first that nothing in the game relies on jumping).
2. ~~**Landscape only.**~~ Decided 2026-12-05: yes.
3. **Want to build one piece yourself?** Step 3 (the hint swap) is small, about 30 lines, and teaches `UserInputService.PreferredInput`. Good fit for "build one core system yourself".
