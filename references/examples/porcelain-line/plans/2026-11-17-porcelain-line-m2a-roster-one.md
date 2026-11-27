# Porcelain Line M2a: Roster One — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Nine more anomalies from `docs/anomaly-list-draft.md`, built on the systems we already have (pose layers, activities, props, the server ctx): Hairline, Warm Porcelain, Backwards, Shadowless, Featherweight, Late Copy, Mirror Image, Door Hold and Your Steps. That makes 15 of the 29.

**Architecture:**
- Each anomaly is one module in `src/shared/Anomalies`, with `server(ctx)` and/or `client(ctx)`.
- Shared behaviour goes into tested helpers:
  - `ctx.copyPartnerActivity(lag)` on the server, which In Sync and Late Copy both use;
  - `Activity.mirror(frame)`, a pure function;
  - `DoorHold.canCatch(dist, nearFor, cfg)`, a pure function.
- The client reads two new attributes: `ActivityLag` (Late Copy) and `Mirrored` (Mirror Image).

**Tech Stack:** Luau, Lune, Studio specs, ForgeGUI (the footstep sound), PIL (the crack decal).

**Spec:** `docs/superpowers/specs/2026-11-16-porcelain-line-design.md` §5 (29 anomalies, phone-size tells, an audio tell also needs a visual cue) and §13 M2.

## Global Constraints

- Every tell reads at 844 px. An audio-only tell gets a visual cue.
- Our own designs only. None of Metro Anomaly's named anomalies.
- Difficulty caps per car come from `Config.MAX_DIFFICULTY_BY_CAR`. Hard anomalies (3) only appear from car 4 down.
- A client anomaly's cleanup must restore everything it changed.

## Review Focus

1. Every client anomaly's cleanup restores the rig: decal gone, tint back, shadows back, knee override cleared.
2. Late Copy and In Sync must not pick the fake itself as the partner.
3. Door Hold must never catch you during its grace window, and it must die like any standing fake.
4. Your Steps must play only while you are actually walking, and only for a living fake in a running car.
5. Mirror Image must keep the prop in the left hand and never break the two-handed activities.

### Task 1: Assets and config
- The crack decal is drawn with PIL (`tools/assets/make_crack.py`, which gets a unit test) and uploaded with `upload_images.py`.
- The footstep is ForgeGUI job `pl-m2a-sfx-footstep-1`, sent through `upload_audio.py` and then `grant_asset_use.py`.
- New config:
  - `Config.IMAGES = { hairline = <id> }`;
  - `SOUNDS.footstep`;
  - `WARM_TINT = { 255, 170, 150 }`;
  - `FEATHER_LIFT = 0.35`;
  - `LATE_COPY_LAG = 0.5`;
  - `DOOR_HOLD = { reach = 3.5, warn = 7, grace = 1 }`;
  - `STEP_INTERVAL = 0.42`;
  - `BACKWARDS_KNEE = 70` (degrees).
- Each config entry gets a test in `config.spec`.

### Task 2: Pure helpers
- `Activity.mirror(frame)`: swaps the arms, negates each arm's `dir.x`, and negates the neck's yaw and roll.
- `DoorHold.canCatch`: true once you have stood within `reach` for at least `grace` seconds.
- Unit tests come first.

### Task 3: The nine modules, plus the client and server hooks
- **Hairline** (body, 1, client): a "Hairline" decal on the head's front face.
- **Warm Porcelain** (body, 2, client): the head and hands' SurfaceAppearance `Color` becomes `WARM_TINT`.
- **Backwards** (body, 2, client): each knee's override is `CFrame.Angles(rad(BACKWARDS_KNEE), 0, 0)`, so the shins point up.
- **Shadowless** (body, 3, client): `CastShadow = false` on all the fake's parts.
- **Featherweight** (body, 3, server): the fake is lifted by `FEATHER_LIFT`.
- **Late Copy** (behaviour, 2, server): `ctx.copyPartnerActivity(LATE_COPY_LAG)`.
- **Mirror Image** (props, 3, server and client): the server deals the fake a one-handed activity (phone or cup) and sets `Mirrored`. The client mirrors the frame and holds the prop in the left hand.
- **Door Hold** (attacker, 2, server): the fake stands by the exit door from the start, warns, and catches you if you stand near it too long.
- **Your Steps** (props, 2, client): while you walk, every `STEP_INTERVAL` a 3D footstep plays at the fake's head, and its right foot taps.

Tests:
- `anomalies.spec` lists all 15 anomalies, with each one's group and side.
- `AnomalyHost.spec` checks `copyPartnerActivity` (never the fake; seed copied; lag set) and Door Hold's stand-by-the-door position.

### Task 4: Play checks and end to end
- Force each new anomaly and take a screenshot. Run the timeout check (15 anomalies × 2 rounds). Save the place and commit.
