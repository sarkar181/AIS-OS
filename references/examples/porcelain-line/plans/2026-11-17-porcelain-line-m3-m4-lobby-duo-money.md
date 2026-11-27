# Porcelain Line M3 + M4: lobby, duo and money

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Solo or duo parties board from a station lobby into their own reserved run server; the duo gun hand-off;
saved profiles carry the shop, receipts, hint tokens, prank scares, the Line Pass and badges.

**Architecture:** One place, two jobs. `ServerKind` decides from `PrivateServerId`/`PrivateServerOwnerId`: a public or
VIP server is the lobby (`LobbyManager`, `LobbyClient`), a reserved server runs the train (`RunManager`). The lobby
teleports a party with `TeleportAsync` + `TeleportOptions.ReservedServerId` (a new GUID) and `TeleportData.party`.
The run server waits for the party (`DuoRules.arrival`, `Config.DUO_ARRIVAL_TIMEOUT`), seats it in order and starts a
`RunSession` over a player list; the gun holder changes at every door (`DuoRules.holder`). `RunGuard` keeps a finished
reserved run from being rejoined (DataStore `Runs_v1`). `Profiles` (shared by both jobs) loads and saves with
`ProfileStore`'s session lock; `ShopServer` owns `ProcessReceipt`; `BadgeServer` awards badges.

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md` (§3, §4, §9, §10, §11, §13 M3-M4).

## Global Constraints

- Teleports don't work in Studio playtests; Studio plays the run unless `Config.DEBUG_MODE = "lobby"`.
- Product, pass, badge and subscription ids stay 0/"" until TJ creates them; an id of 0 never matches or prompts.
- No purchase prompts during a run; nothing buys you past a mistake; no random items.
- Never publish the place; never push.

## Review Focus

1. A receipt for a player whose profile failed to load must not be granted (NotProcessedYet).
2. A duo partner leaving mid-run: the run continues solo; the holder moves if the holder left.
3. A third player or a stranger joining a reserved run server is sent back to the lobby.
4. Studio solo play must behave exactly as before (mode "run", no party data = solo at once).
5. A finished run's reserved id sends late arrivals to the lobby.

## Tasks and status (2026-11-17, overnight)

| Task | Files | Status |
|---|---|---|
| Lobby and duo rules (pure) | `ServerKind`, `Party`, `RunGuard`, `DuoRules`, `tests/unit/lobby.spec.luau` | done, unit-tested |
| Shop, receipts, Line Pass, badges (pure) | `Shop`, `Receipts`, `LinePass`, `Badges`, `ProfileData`, `tests/unit/money.spec.luau` | done, unit-tested |
| Profiles shared by lobby and run | `src/server/Profiles.luau` | written, not run in Studio |
| Duo RunSession (player list, holder per car, broadcasts, every profile updated, addPlayer/removePlayer, useHint) | `RunSession.luau` | written, not run in Studio |
| Run server: mode gate, run guard, party arrival, duo seating, leaver rules, UseHint remote | `RunManager.server.luau` | written, not run in Studio |
| Lobby server and screen | `LobbyManager.server.luau`, `LobbyClient.luau`, gates in `Main.client.luau`, `GunClient.client.luau` | written, not run in Studio |
| The lobby map (a realistic station platform, spec §3) | make-map, Studio | not started: needs Studio |
| Duo-only anomalies Split Sight and Copycat | anomaly modules | not started: need a two-player test |
| Dashboard ids (products, passes, badges, subscription) | `Shop`, `Config.BADGES` | TJ |

When Studio is open again: push (pdiff), run every Studio spec, then Play: solo run unchanged (timeout check),
`DEBUG_MODE = "lobby"` shows the lobby screen, a forced Window Only/Live Feed/Outside/Overhead car each read and die.
