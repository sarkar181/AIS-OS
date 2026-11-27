# Porcelain Line M5: finish for TJ's test tonight (2026-11-17)

> Executed inline (superpowers:executing-plans). TJ: "finish the entire game before tonight", no questions.

**Goal:** everything in the spec a player can reach in a test works and shows: the lobby gallery, locker and Line
Pass; cosmetics seen in the run; emotes; the Night Shift daily token; a phone performance pass; a thumbnail and icon.

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md` §3, §8, §9, §10, §11 (performance), §13 M5.

## Global Constraints
- Ids stay 0/"" until TJ fills them in; an id of 0 never prompts. No prompts during a run; nothing buys past a mistake.
- Original content only. Studio MCP only (no desktop clicks).

## Tasks
| # | Task | Files | Test |
|---|---|---|---|
| 1 | Pure locker, looks and daily token | `Shared/Cosmetics`, `Shared/Locker`, `Shared/NightShift`, `Shop` (emote keys) | `tests/unit/locker.spec.luau` |
| 2 | Lobby server: Equip, Claim, Emote remotes; one `LobbyView` JSON attribute; pass ownership; daily token | `LobbyManager.server.luau`, `Profiles` | Studio Play (lobby mode) |
| 3 | Lobby screen v2: tabs Ride / Gallery / Locker / Line Pass, emote button, phone fit | `LobbyClient.luau` | Play screenshots |
| 4 | Cosmetics in the run: gun skin, a visible phone in the left hand (case colour, light colour), the kill effect burst | `GunClient`, `FlashlightClient`, `RunManager`, `RunSession`, `PassengerVisuals` or `Fx` | Play screenshots |
| 5 | Phone performance pass: light shadows, triangle and part counts in both modes | `build_lobby.luau`, Studio | numbers in notes |
| 6 | Thumbnail (1920x1080) and icon (512x512) from real in-game captures | `marketing/` | files exist |
| 7 | Full Play run, final review, save | | e2e + all specs |

## Review Focus
1. Equip of a cosmetic you don't own is refused by the server (client can send anything).
2. Claiming the same Line Pass tier twice gives nothing the second time; the paid track needs the pass.
3. An emote can't be spammed or played in a run server.
4. The daily token is given once per UTC day, never twice across servers on the same day.
5. A run with nothing equipped looks exactly as before.
