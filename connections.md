# Connections

Registry of every system your AIOS can reach. Filled by `/onboard` from Q4-Q7 answers; expanded over time as you wire new tools. `/audit` checks this file for domain coverage and freshness.

| # | Domain | Tool | Mechanism | Auth | Last checked |
|---|---|---|---|---|---|
| 1 | Revenue / Financials | Roblox Creator Dashboard. Night Shift dev product "Continue Your Shift" (id 3736941373, R$ 25) | mcp (Roblox Studio MCP, Open Cloud: developer-product read/write) | Studio MCP token | 2026-11-27 |
| 2 | Customer interactions | None yet (future: Roblox group / game page, Discord) | not yet connected | — | — |
| 3 | Calendar | Google Calendar (inferred from Gmail) | not yet connected | — | — |
| 4 | Communication | Gmail | not yet connected | — | — |
| 5 | Project / task tracking | `projects/roblox/tasks.md` (local file) | local file | — | 2026-11-26 |
| 6 | Meeting intelligence | None | not yet connected | — | — |
| 7 | Knowledge / files | `projects/roblox/` (ideas, design-docs, devlog, assets) | local file | — | 2026-11-26 |
| 8 | 3D modeling | Blender 5.3 (MCP for Blender addon v2.0; asset libraries + generators off) | mcp | local | 2026-11-27 |
| 9 | Roblox knowledge + skills | fwjelaa vault plugin at `C:\Vaults\fwjelaa` (1,400+ notes, Roblox skills, Luau check hook) | plugin | local | 2026-11-27 |

**Mechanism options:** `mcp` (MCP server), `script` (Python/Bash hitting an API, in `scripts/`), `export` (CSV/JSON dump pipeline), `key+ref` (`.env` key + `references/{tool}-api.md` guide), `not yet connected`.

When you wire a new tool, also save `references/{tool}-api.md` capturing endpoints, auth flow, and common queries — researched-once-saved-forever.

**Candidate for Day 2:** Roblox Studio MCP (lets the AIOS read and edit your open place in Studio). High leverage for the top pain: turning ideas into builds.
