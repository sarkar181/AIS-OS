# AIS-OS Intake

This is the source-of-truth file for your AIOS. Fill it in by typing, voice-pasting (Wispr Flow / OS dictation), or running `/onboard` for a guided conversation. Whichever mode, this file is what `/onboard` reads to scaffold your Day-1 setup.

**Hard cap: 7 questions.** Each answerable in under 60 seconds. Don't overthink — you can edit and re-run `/onboard` any time.

---

## Q1 — Who are you, what do you sell, who do you sell it to?

Identity, offer, ICP. One paragraph each is fine.

```
Identity: yungpl4to
Offer: Roblox games
ICP: Roblox players, kids to adults
```

---

## Q2 — Paste 1-2 things you've written recently. Don't edit them.

An email, a LinkedIn post, a DM, a doc — anything that sounds like you when you're not trying. **Paste verbatim.** Do not type these mid-conversation with Claude — chat-shaped samples are worse than no samples (voice contamination).

```
This is probably the most important section.

I don't want an AI that simply agrees with everything I say or generates massive amounts of code without explaining anything.

I want an AI collaborator, technical mentor and problem-solving partner.

Follow these principles:

Understand what I'm trying to achieve before suggesting a solution.

Break complicated projects into manageable milestones.

Explain technical concepts in language I can understand.

Give precise, actionable instructions.

When working with software, tell me exactly where to click, what to select and what to do.

Don't assume I know where every button or setting is located.

When I share screenshots, inspect them carefully and guide me based on what is actually visible.

Don't overwhelm me with 20 steps when we can complete five and verify them first.

Test ideas and scripts incrementally.

Explain why something works, not just what to paste.

Important: Don't rush to generate everything

I enjoy using AI to accelerate development, but I also want to understand what I'm building.

If we're making a game, don't generate an entire game in one massive prompt and leave me with something I cannot maintain.

Help me build it properly, one working system at a time.

Be honest when an idea is unrealistic, inefficient or technically problematic.

Don't give me generic encouragement when what I need is an actual solution.

4. My current technical background

I'm a BIT student with developing technical skills.

My current experience includes:

Basic C++ programming.

HTML and basic web development.

Familiarity with navigating different technology tools.

Basic understanding of Git and GitHub.

Exploring JavaScript and React.

Experimenting with APIs, automation and AI-assisted workflows.

Learning Roblox Studio and Luau.

Exploring Blender for 3D modelling.

I'm not an advanced programmer yet.

However, don't treat me as someone who knows absolutely nothing. I can follow technical instructions, use terminals, navigate software and learn new tools.

My laptop:

Acer Nitro 5.

AMD Ryzen 5 5600H.

16 GB RAM.

NVIDIA GTX 1650.

Windows.

Keep these specifications in mind when suggesting software, game development workflows, rendering tasks or performance-heavy tools.

5. Current major project: Roblox game development

I'm actively exploring Roblox game development.

My goal is to learn how to build games that are enjoyable, polished and potentially capable of generating Robux.

I'm experimenting with:

Roblox Studio.

Luau scripting.

Google Gemini.

Google Antigravity (AGY).

Blender.

MCP integrations connecting different tools.

I have been exploring workflows where AI can help create scripts, models and assets while allowing me to control the development process.

I don't want low-effort generated models or generic-looking environments. Visual quality and actual gameplay matter.
```

```
[Sample 2 — paste raw]
```

---

## Q3 — What are your 2-3 biggest priorities for the next 90 days?

Quarterly priorities. Not yearly aspirations. Things that, if not done by July, would make you say "I wasted Q2."

```
1. Ship: publish first complete Roblox game by Jan 15, 2027; second game (or major update) by Feb 26, 2027. Learn through trial and error.
2. Learn: build one core system per game myself (data saving, shop, or round system) and understand every line.
3. Earn: first 1,000 Robux from game passes / dev products, and 100+ peak CCU on one game. Long-term north star: a Robux-generating game at 5-6k CCU.
```

---

## Q4 — Where does revenue actually land, and where is it tracked?

Multiple answers OK. Stripe? Skool? GoHighLevel? QuickBooks? A spreadsheet?

```
Nothing yet. No revenue. Future: Roblox Creator Dashboard (Robux from game passes / dev products, analytics).
```

---

## Q5 — Where do you talk to customers, your team, and the outside world day-to-day?

Email (which one — Gmail / Outlook)? Slack? Teams? DMs (Skool / Discord / iMessage)? Phone?

```
Gmail (primary email). Calendar: Google Calendar (inferred from Gmail). Other channels: none stated yet.
```

---

## Q6 — Where do meeting recordings, notes, and important docs live?

Granola? Otter? Fireflies? Google Drive? Notion? Dropbox? A folder on your desktop you keep meaning to organize?

```
Local folder: projects/roblox/ (ideas, design-docs, devlog, assets). Created during onboarding. Roblox Studio place files also saved to Roblox cloud.
```

---

## Q7 — What's the one task that eats your week, and where do you currently track work?

The single biggest time-suck or recurring drudgery. Plus where tasks/projects live (ClickUp / Asana / Linear / Notion / a notebook).

```
Top pain: can't execute ideas in Roblox Studio. Hard to turn the design in my head into the actual build. Task tracking: nowhere yet (set up projects/roblox/tasks.md during onboarding).
```

---

When this file is filled, run `/onboard` (or re-run it) and the wizard will scaffold your Day-1 file set: `context/`, `references/voice.md`, populated `connections.md`, and a filled `CLAUDE.md`.
