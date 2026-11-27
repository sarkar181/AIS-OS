# Decisions Log

Append-only record of meaningful decisions and why they were made. `/level-up` Phase 2 (Method interview) writes scoped automation specs here. You can also append manually whenever you decide something worth remembering.

**Format per entry:**

```
## YYYY-MM-DD — Short title

**Decision:** what was decided.

**Why:** the reasoning, constraints, and what would change your mind.

**Alternatives considered:** what else was on the table.

**Owner:** who's accountable.
```

Keep it terse. Future-you will thank present-you for capturing the *why*, not just the *what*.

---

## 2026-09-06 - Audit evidence and routing maintenance

**Decision:** Ship audit rubric v2 and a small /link skill. Audit scores working evidence across the Four Cs, checks operating-manual routing and freshness, and passes one concrete gap into /level-up. A selected repair can improve an existing workflow instead of creating another skill.

**Why:** File counts, configured keys, named rituals, and recent edits do not prove an operational AIOS. Source findability and freshness need explicit checks.

**Alternatives considered:** Keeping presence-based scoring or requiring a hot cache. Neither reliably establishes retrieval quality or successful execution.

## 2026-09-06 - Portable skills and automatic audit history

**Decision:** Ship all four skills for Claude Code and Codex, with bundled resources, matching operating manuals, and a script for regenerating Codex copies. Audit reports are saved automatically, preserve previous runs, and track findings across comparable inspections.

**Why:** Students need the same shared guidance when switching assistants and evidence of actual improvements over time. Intentional runtime adaptations, unknown verification, and confirmed defects are reported separately.

## 2026-09-06 - Portable 3D Brain skill

**Decision:** Add `/3d-brain` for Claude Code and Codex. Ask for a name and categories, map selected local folders, and scaffold a bundled, configurable application with spherical placement, Cinema, and interactive growth replay.

**Why:** Shipping the working renderer preserves the intended appearance and interactions across AIOS installations. A prose-only prompt would produce inconsistent recreations. User config and graph data remain local; the public package includes only code, documentation, dependency notices, and fictional test inputs.

## 2026-09-06 - Add ongoing context interviews

**Decision:** Adapt Herk-2's grill-me skill for the student kit and ship matching Claude/Codex packages. Save every answer to brainstorms/, preserve resumable Q&A history, and update canonical context only with confirmed facts during requested context-building sessions.

**Why:** Onboarding is an initial snapshot. Ongoing interviews capture changing priorities, decisions, and preferences while keeping tentative ideas distinct from current business facts.

## 2026-11-27 - Adopt fwjelaa vault plugin

**Decision:** Move the fwjelaa vault to `C:\Vaults\fwjelaa` and install it as a Claude Code plugin. Use its skills for scaffolding (maps, UI, safety checks) and its notes as reference.

**Why:** Directly targets the top pain: idea to build in Studio. The Luau check hook catches common remote, DataStore and purchase mistakes.

**Guardrail:** Still build one core system per game by hand (90-day priority). Don't let the plugin write everything.

**Alternatives considered:** Keep using notes only in Obsidian. Rely on Roblox Studio MCP alone.

**Owner:** yungpl4to

## 2026-11-27 - Game #1 is Night Shift

**Decision:** Game #1 is Night Shift: single-player forest gas station, job sim plus horror. Threat is the Lamplighter (light-based AI). I build the shift clock myself. Claude builds the rest in 7 milestones, one at a time, with a check-in after each. Target ship Jan 15, 2027.

**Why:** Small map, strong mood, replayable 6-minute nights, fits 7 weeks. Single-player servers keep AI and sync simple.

**Alternatives considered:** Simulator (crowded), obby (weak monetization), tycoon (easy to overscope). Data saving or generator as my system (picked shift clock).

**Owner:** yungpl4to

## 2026-11-27 - Night Shift: daily cash quota

**Decision:** Each night has a cash quota (night 1 $40, +$15 per night; retuned same day to $30 +$12 after playtest: customers too frequent, now 45-65s apart, max 2 waiting). Reaching 6 AM under quota = "FIRED", replay the night. Prices: Chips $5, Soda $4, Coffee $6, Batteries $8, Fuel $15. Quota logic publishes Shift.QuotaMet; the 6 AM result stays in the user's shiftclock script.

**Why:** Gives each night a goal and pressure beyond surviving, and makes serving customers matter. ~8 customers (~$80) per night leaves room for mistakes early, tighter later.

**Alternatives considered:** No quota (cash only for upgrades). Softer penalty (lose cash instead of replay).

**Owner:** yungpl4to

## 2026-11-27 - The Lamplighter design locked

**Decision:** Night Shift's threat is the Lamplighter: the station's old night worker, wants your place behind the counter. Signature mechanic Imperfect Mimicry (rare, delayed, slightly wrong copying). Light is the only defense ("Light is safety, not walls"): can intimidate in light, can only kill in darkness with a 1.5s grab window. No monster sounds, no jumpscare stingers. Death scene "Taking your place". Escalates over nights (N1 watch only).

**Why:** Original identity and motive, built for paranoia instead of a learnable chase pattern; ties generator, flashlight and batteries into one survival loop.

**Alternatives considered:** Ancient forest entity; light-baiting hunter; constant chaser.

**Owner:** yungpl4to (full spec: brainstorms/2026-11-27-lamplighter-design.md)

## 2026-11-27 - Night Shift: paid revive after death

**Decision:** After the death scene the player chooses: CONTINUE for R$ 25 (Developer Product), once per night = revive on the spot behind the counter, same time of night, free generator refuel, Lamplighter pushed back; or START OVER for free = back to night 1, cash kept. Night clock pauses while choosing (30s timeout = start over).

**Why:** First real monetization in game #1 (toward the 1,000 Robux goal). Cheap impulse price; once per night keeps the Lamplighter scary. Free option keeps cash so a death hurts without making players quit.

**Alternatives considered:** Restart same night (current free behaviour), skip to next night (buys past quota/danger), full reset to $0, R$ 49, unlimited revives.

**Owner:** yungpl4to
