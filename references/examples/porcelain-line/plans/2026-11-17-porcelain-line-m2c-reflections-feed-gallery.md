# Porcelain Line M2c: reflections, Live Feed, special cars, gallery and hints

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.
> Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Finish the M2 roster and its saved systems: the 4 reflection anomalies, Live Feed, two special cars, the
saved gallery and the free hint.

**Architecture:** Reflection anomalies are attributes on the fake that `ReflectionClient` reads every frame
(`NoReflection`, `ReflectionLag`, `LookingBack`, `WindowOnly`). Window Only hides the fake's body on the server and
the reflection copies the hidden parts' saved transparency. Live Feed turns the fake's phone screen out and shows a
ViewportFrame view of the local player. Special cars are anomaly modules in a new group "special". The gallery and
hint counts live in a session-locked profile (`ProfileStore`), which M4 extends.

**Tech Stack:** Luau, Lune unit tests (`bash tools/test.sh`), Studio specs (`ServerStorage._Tools.run_specs`).

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md` (§4 hints and selection, §5 reflection group,
§10 saved gallery, §13 M2).

## Global Constraints

- Every tell reads at phone size (844 px wide); audio-only tells also get a visual cue.
- Original content only: no Metro Anomaly clerk, name, anomalies, mustard carriage or black-dripping-eyes face.
- A hint names the anomaly type, never the passenger; free after dying twice to the same anomaly; can be turned off.
- One profile save path, session-locked; a DataStore error never breaks a run (play on unsaved, warn once).
- Studio MCP only; never publish the place; never touch `Workspace._LookTest`.

## Review Focus

1. Window Only: the hidden fake must be visible again for the death spasm and the fail lunge (cleanup restores it).
2. A reflection effect must not leak to the next car (attributes cleared by the anomaly's cleanup; clones rebuilt).
3. Profile: a second server holding the lock, a DataStore error, and a player leaving mid-save.
4. Hints never name or point at the passenger, and never show when hints are off.
5. Live Feed's viewport copies the local character every frame: it must stop when the car changes.

---

### Task 1: Reflection anomalies (No Reflection, Lag, Looking Back, Window Only)

**Files:**
- Create: `src/shared/LagBuffer.luau`, `tests/lagbuffer.spec.luau`
- Create: `src/shared/Anomalies/NoReflection.luau`, `ReflectionLag.luau`, `LookingBack.luau`, `WindowOnly.luau`
- Modify: `src/client/ReflectionClient.luau`, `src/server/CarBuilder.luau` (`setHidden`, `removeUmbrella`),
  `src/server/AnomalyHost.luau` (`ctx.setHidden`, `ctx.removeUmbrella`), `src/shared/Config.luau`
  (`REFLECTION.lag`, `REFLECTION.lookLimit`), `tests/anomalies.spec.luau`, `tests/studio/CarBuilder.spec.luau`

**Interfaces:**
- `LagBuffer.new(span: number)`, `:push(t: number, v: any)`, `:at(t: number): any?` (newest sample at or before t,
  else the oldest; samples older than `span` are dropped).
- `CarBuilder:setHidden(model, hidden: boolean)`: every BasePart and Decal goes to Transparency 1 with its old value
  in attribute `WasTransparency`, CastShadow off (old value in `WasShadow`); unhide restores both.
- `CarBuilder:removeUmbrella(model)`.
- Fake attributes read by ReflectionClient: `NoReflection` (bool), `ReflectionLag` (seconds), `LookingBack` (bool).
  The clone's part transparency is `max(WasTransparency or Transparency, REFLECTION.transparency)`.

Steps (TDD): LagBuffer tests first (push/at order, span drop, before-first sample); anomaly defs in anomalies.spec
(group "reflection", soloOk, cleanup returned); CarBuilder.spec for setHidden round trip and removeUmbrella; then
ReflectionClient: hide the clone for NoReflection, delayed joints and root for ReflectionLag, neck look-at the camera
(clamped to `lookLimit`) for LookingBack. Play check each tell with a screenshot.

### Task 2: Live Feed

**Files:** Create `src/shared/Anomalies/LiveFeed.luau`, `src/client/LiveFeedClient.luau`; modify
`src/client/PassengerVisuals.luau` (attribute `PropFacingOut` turns the prop's screen to the aisle),
`src/client/Main.client.luau`, `tests/anomalies.spec.luau`.

The fake does "phone", its phone turned out; LiveFeedClient puts a SurfaceGui with a ViewportFrame on the screen face,
holding an anchored copy of the local character updated every frame and a camera at the phone looking at the player's
head. It tears down when the attribute or the prop goes.

### Task 3: Special cars (Outside, Overhead)

**Files:** Create `src/shared/Anomalies/Outside.luau`, `src/shared/Anomalies/Overhead.luau`; modify
`src/server/CarBuilder.luau` (`placeOutside`, `placeCeiling`), `src/server/AnomalyHost.luau`, `tests/anomalies.spec.luau`,
`tests/studio/CarBuilder.spec.luau`.

- Outside: the fake stands in the tunnel pressed against a side window, keeping pace with the car; every passenger
  on the benches is real. The window glass between gets a crack decal when the fake is shot (cosmetic).
- Overhead: the fake hangs face-down from the ceiling above the aisle, creeping toward the player; its seat is empty
  but its open book lies on the bench (the clue to look up). It catches the player if it reaches them.

### Task 4: Profile, gallery and hints

**Files:** Create `src/shared/ProfileData.luau` (pure: default, migrate, lock decision, merge), `tests/profiledata.spec.luau`,
`src/server/ProfileStore.luau` (DataStore wrapper with session lock, autosave, release), `tests/studio/ProfileStore.spec.luau`
(mock store), `src/shared/Hints.luau` (pure: `shouldHint(deaths, id, enabled)`), `tests/hints.spec.luau`; modify every
anomaly def (`hint` text, upper case, ≤ 34 characters), `src/server/RunSession.luau` (found from the profile, deaths
counted per anomaly, the hint on the LED at car start), `src/server/RunManager.server.luau`.

### Task 5: Play check, save, commit

Timeout check over every entry; screenshots of each new tell; save the place; commit.
