---
type: design-doc
status: draft
created: 2026-11-30
source: https://claude.ai/artifact/7jWixvouQPiMA38tsET95d
---
# Night Shift - The Lamplighter Legend

**Parent:** [[projects/roblox/design-docs/Night Shift - Design Doc|Night Shift Design Doc]]
**Source:** Claude Docs "Night Shift: The Lamplighter Legend" (voice brainstorm, 2026-11-30). Copied 2026-11-30. The local note is the working copy from now on.

## Overview
The Lamplighter gets a folk legend that players hear in the opening cutscene. The envelope at the counter lets them buy pieces of the truth, and those pieces unlock the best ending.
- **Hook:** players should leave the cutscene unsure whether the Lamplighter is a hero or a monster.
- **Fits what's built:** the "Taking your place" death scene, the name tag with your username, and "light is safety" all stay as they are. The legend explains why they happen.
- **Status:** story draft. Nothing here is built yet.

## The legend
A man lit the lamps along this forest road every night. One night a little girl got lost in the woods, and he went in after her with his lamp.

Days later the villagers found the girl safe at the edge of the forest. The Lamplighter never came back.

The girl never spoke again, except once. She said: *"He didn't save me. He traded me."*

**What players should take away:** he went into the woods to help, something happened there, and nobody knows whether he's a hero or a monster.

**The hidden truth (revealed only through the envelopes):**
- The thing that lives where the lamplight ends took his name, his face and his rest in exchange for the girl's life.
- He now keeps the road lit for it, and feeds it night workers. Each one who dies "takes his place" for a while.
- The girl is still alive and has not aged. She is the key to breaking the deal.

## Opening cutscene
30 to 40 seconds, skippable after the first watch, plays before night 1. General folk-tale tone, not tied to one country.
1. **Fireside.** Inside a dim house at night. A grandmother sits by the fire, a kid on the floor. Grandma: "There was a man who lit the lamps along this road every night."
2. **The road, long ago.** A forest path with old lamps, a figure with a lantern lighting them one by one. "One night a little girl got lost in the forest. He went in after her with his lamp."
3. **The forest edge.** Morning fog. Villagers find the girl standing alone at the tree line. "Days later they found her safe. The Lamplighter never came back."
4. **Back to the fire.** "The girl never spoke again, except once. She said, 'He didn't save me. He traded me.'"
5. **The kid asks:** "Traded you for what?" Grandma looks into the fire: "That's what the envelope is for."
6. **Cut to black.** One lamp flickers out.
7. **First shift.** The gas station today, on the same spot as the old road. The manager hands the player the keys: "Don't open the envelope." Camera settles on the envelope on the counter. Gameplay starts at 12:00 AM.

## The envelope
Sits on the front counter. Pay shift cash to ask the Lamplighter questions. Each open shows three questions; you pick one, and the Lamplighter answers **one of the three, its choice, not yours**.

| Envelope | Cost (shift cash) | Unlocks |
|---|---|---|
| First | $190 | Night 1 onward |
| Second | $380 | After the first is used |
| Third | $760 | After the second is used |

- **The risk:** cash spent on the envelope comes out of tonight's quota, so a greedy player can get fired.
- **The answer is true, but rarely the one you wanted.** Different players hear different pieces and compare notes, like a real legend.
- **The moment:** pay, the lights flicker, the answer appears (text in the envelope, or the Lamplighter's voice), then the envelope is empty again.

## Questions and answers

### First envelope ($190)
| Question | The Lamplighter's answer |
|---|---|
| Who are you? | "I lit this road every night, until the night I went into the woods for a little girl. I came back without my face. Now I light it for something else." |
| What happened to the girl? | "She is home. She has been home for a hundred years. Ask her why she never ages." |
| Why do you watch me? | "Because you sit where I sat. You light what I lit. Soon you'll go where I went." |

### Second envelope ($380)
| Question | The Lamplighter's answer |
|---|---|
| What did you trade? | "My name. My face. My rest. The forest takes what you carry, so I carried everything I had." |
| Who did you make the deal with? | "Not who. What. It lives where the lamplight ends. It's hungry, and I keep it fed with workers like you." |
| Can I survive the night? | "Tonight? Yes. But the forest is patient, and you keep coming back." |

### Third envelope ($760), draft (written by Claude, not from the brainstorm: keep or redo)
| Question | The Lamplighter's answer |
|---|---|
| How do I free you? | "Bring her my light. She still has what I gave up for her." |
| How do I stop you? | "You don't stop the lamp. You only decide whose hand holds it." |
| Who takes your place next? | "Look at the name on my chest." |

## Endings
On the final night the thing in the forest comes for you itself, and the Lamplighter offers you his lamp. What you learned from the envelopes decides which endings you can reach.

| Ending | What you do | What happens | Unlock |
|---|---|---|---|
| Dark: Take the lamp | Accept his lamp | He finally rests. You become the new Lamplighter, wearing your own name tag. | Always available |
| Bittersweet: Run for dawn | Refuse, survive to the forest edge at sunrise | You live, but he is still trapped and the cycle goes on. | Always available |
| True: Break the deal | Bring the girl his light (or her name) | The deal breaks. He is freed and the forest goes dark for good. | Secret: needs the key answers from the envelopes |

The true ending is what makes the envelopes worth the risk: spending cash on the truth is the only way to unlock it.

## Characters in the shop

### The girl
Sits still and silent at 3 AM. The girl from the legend, still a child after a hundred years. Ideas to pick from:
- She sits on the curb by the pumps staring at the forest. Look away and she has moved closer.
- Walk up and she hands you a matchstick or a small lamp, the key item for the true ending.
- When the Lamplighter is near, she turns and looks straight at you, as a warning.

### Hint customers
Ordinary walk-ins sometimes drop a line about the legend, using the existing customer system.
- An old trucker: "Don't look at the girl too long."
- A regular: "The last guy on this shift bought the envelope. Never saw him again."
- Rarely, the girl herself comes in and asks for a candle, a hint toward the true ending.

### The Lamplighter in disguise
Sometimes walks in looking like a normal customer, building on Imperfect Mimicry.
- **The main tell: his bill always totals 444.** Attentive players learn to dread it; new players miss it. Later nights could shift to 4.44 or 44.4.
- **The torch test:** flashlight on him and he flinches, the disguise glitches for a second, and he bolts into the dark. Real customers squint, say "Oi, get that out of my face", and may leave annoyed, losing the sale. Every test costs battery, so you can't check everyone.
- **Serve him:** the hunt gets more aggressive that night.
- **Refuse him:** he leaves, for now. Refusing a real customer by mistake loses that sale, so a wrong guess always costs you.
- Optional extra tells: face flickers when the lights dim, pays in old burnt coins, asks for lamp oil the shop doesn't sell.

## Open questions (answer before building)
- [ ] **Which answers count as "key" for the true ending?** One from each envelope, or specific ones like "What happened to the girl?" + "How do I free you?"
- [ ] **Which night is the final night?** The design doc doesn't set one.
- [ ] **Is the Lamplighter's pick random,** or rule-based (e.g. never the question you chose)?
- [ ] **Do answers save between sessions?** If yes, M5 DataStore profile.
- [ ] **Which backstory wins?** Design doc: "the station's old night worker". Legend: a lamplighter from before the station existed. Update the design doc to match.
- [ ] **Is the cutscene in v1,** or after M7? Scope is tight for Jan 15.

**Build order suggestion:** finish M4 night events first, then the envelope (UI, cost, answer pick), then the cutscene, and do the endings with M5 so they can use saved progress.
