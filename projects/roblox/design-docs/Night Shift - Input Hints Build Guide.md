---
type: build-guide
status: built by Claude 2026-12-10 (yungpl4to handed it over); tested keyboard + touch
created: 2026-12-05
---
# Night Shift - Input Hints Build Guide (Mobile step 3)

> **Built 2026-12-10.** Read `ReplicatedStorage.InputHints` (about 30 lines) to see the finished version of this guide.
> - API: `pick(keyboard, touch, gamepad)` (gamepad falls back to keyboard), `onChanged(callback)`, `isTouch()`, `isGamepad()`.
> - Wired: the 7 hints below, plus the note reader (was `TouchEnabled`), the main menu footer (`TAP TO SELECT` / `[A] SELECT`) and the hotbar slot numbers (keyboard only).
> - Gamepad text uses Xbox names: LB flashlight, X reload and printer, Y note, View skip, B close note, A select.
> - Tested: keyboard text unchanged; Galaxy A06 shows no brackets; pressing a key mid-game flips every hint back live.
> - Not tested: gamepad (Studio can't fake a controller).
> - Backups: `ServerStorage.Backup_InputHints_2026-12-10`.

Part of [[Night Shift - Mobile Plan]]. Your "build one core system yourself" piece.

## Goal
Players on a phone see "[SHIFT]", "[Enter]" and "Hold [X] to skip", which mean nothing on a touchscreen. Show the right hint for the device the player is actually using, and switch live if they change device mid-game (for example, plug in a controller).

**Done when:**
- Keyboard: every hint looks exactly like it does now.
- Touch: no square-bracket key names anywhere.
- Switching input during Play updates the hints without a respawn.

## The seven hints to fix
| # | Where | Line | Now | On touch |
|---|---|---|---|---|
| 1 | `StarterPlayerScripts.ManagerClient` | Ctrl+F `to skip` | `Hold [X] to skip` | `Hold to skip` |
| 2 | `StarterPlayerScripts.ManagerClient` | Ctrl+F `close / reopen` | `[N] close / reopen` | `Tap to close · Note to reopen` (tapping the card closes it since mobile step 5) |
| 3 | `StarterGui.HUD.HUDController` | 78 | `FLASHLIGHT 80% [F]` and `DEAD [R]` | no hint, and `DEAD - tap Reload` |
| 4 | `StarterGui.HUD.HUDController` | 108 | `STAMINA 100% [SHIFT]` | no hint |
| 5 | `StarterGui.POS.POSClient` | 94 | `FINISH CHECKOUT [Enter]` | `FINISH CHECKOUT` |
| 6 | `StarterGui.POS.POSClient` | in `render()`, `finish.Text = ...` | same text, reset after a sale | same as 5 |
| 7 | `StarterGui.POS.POSClient` | in `render()`, the receipt rows | `Press E at the printer: hand it over` | `Tap the printer: hand it over` |

Line numbers in POSClient moved after mobile step 4. Find them with Ctrl+F for `[Enter]` and `Press E`.

## The idea
One small ModuleScript knows which input the player is using. Every hint asks it "keyboard text or touch text?" Same pattern as `TouchLayout` from step 2: one owner, many callers.

Put it in **ReplicatedStorage** (not StarterPlayerScripts), because the HUD and POS scripts live in StarterGui and need to reach it too.

## The API you need
- `UserInputService.PreferredInput` is the input Roblox thinks the player is using right now. Its values are `Enum.PreferredInput.KeyboardAndMouse`, `.Touch` and `.Gamepad`.
- `UserInputService:GetPropertyChangedSignal("PreferredInput")` fires when it changes.
- Look both up on create.roblox.com (search "UserInputService PreferredInput") before you start. Read the page, don't trust my summary.

Why not `TouchEnabled`? A touchscreen laptop has `TouchEnabled = true` while the player uses a keyboard. PreferredInput follows what they actually use.

## Steps (test after each one)

1. **Make the module.**
   - In the Explorer, right-click **ReplicatedStorage** > **Insert Object** > **ModuleScript**. Rename it `InputHints`.
   - Give it a function `InputHints.isTouch()` that returns true when PreferredInput is Touch.
   - Test: in Play, open the command bar (View > Command Bar) and run `print(require(game.ReplicatedStorage.InputHints).isTouch())`. You should see false. Then turn on the Device Simulator (Test tab > Device), pick a phone, play again, and you should see true.

2. **Add a pick function.**
   - `InputHints.pick(keyboardText, touchText)` returns one of the two strings. Gamepad can use the keyboard text for now.
   - Test it from the command bar the same way.

3. **Add a change signal.**
   - `InputHints.onChanged(callback)` connects to the PreferredInput changed signal and calls `callback()`.
   - Why: hints 1, 2, 5 and 6 are set once, so they need a nudge to redraw. Hints 3 and 4 are already redrawn every HUD update, so `pick` alone covers them.

4. **Wire the hints, one script at a time.**
   - Start with HUDController (hints 3 and 4), the easiest. Change only the bracket parts, for example `(if running then "RUNNING" else InputHints.pick("[SHIFT]", ""))`.
   - Then POSClient (5 and 6), then ManagerClient (1 and 2).
   - For 1 and 2, keep a reference to the TextLabel or TextButton you create, and set its `.Text` again inside `onChanged`.
   - Play-test after each script.

5. **Final test.**
   - Play on keyboard: all hints look like before.
   - Play on the Galaxy A06 in the Device Simulator: no brackets anywhere. Check the manager skip button, the rules note, the HUD and the POS.
   - Important: don't press a keyboard key while testing touch. In Studio that switches you back to keyboard input (useful for testing hint switching, though).

## Before you edit
- Back up the three scripts: right-click > Duplicate, drag the copies into a new folder in ServerStorage, and set each copy's `Enabled` to false. Same as the other backups.
- Don't touch `IntroClient`.

## Stretch (only after it all works)
- Gamepad text: Flashlight is `ButtonL1`, Reload is `ButtonX`. `UserInputService:GetStringForKeyCode` and `GetImageForKeyCode` can give you the right glyph.

## Stuck?
Paste your module and the error here. I'll point to the line and explain the cause, and I won't rewrite it unless you ask.
