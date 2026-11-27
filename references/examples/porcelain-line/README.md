# Porcelain Line: the free kit

Everything from the video "I Made a VIRAL Horror Game in Roblox with AI (FREE GAME)".

## What's inside
| File | What it is |
|---|---|
| `Porcelain Line.rbxl` | The whole game. Open it in Roblox Studio and press Play. |
| `claude-sessions-porcelain-line.md` | The Claude Code chat that built it: every prompt and every reply, start to finish (tool output left out). |
| `specs/` | The design document Claude wrote before any code. |
| `plans/` | The build plans, phase by phase (M1 core run to M5 finish). |
| `design/` | The brainstorm decisions and the first anomaly list. |
| `GAME-README.md` | The project's own notes: what's built and how to test it in Studio. |

## Make your own
1. Open the .rbxl in Roblox Studio. Turn on the Studio MCP so Claude Code can build inside the place.
2. Read the spec, then follow the plans one phase at a time. Let Claude write a plan before it builds anything.
3. Characters, props and music in this game come from ForgeGUI: https://forgegui.com/
4. The station and lobby were built with my make-map skill. It's in this Discord too.

## Before you publish your own version
- The shop, Line Pass and badges still point at my product, game pass and badge IDs. Swap in your own in
  `ReplicatedStorage.Shared.Shop` (and wherever the passes and badges are listed) after you create them on the
  Creator Dashboard.
- Roblox only plays audio in experiences it's shared with, so the music and some sounds may stay silent in your copy.
  Upload your own (or make new ones with ForgeGUI) and swap the IDs.

Made by fwjelaa. Built 100% with Claude Code.
