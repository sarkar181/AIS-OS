# Night Shift - Blackout Hunt

How the Lamplighter hunts and kills in a blackout and after the basement. Rules settled with yungpl4to on 2026-12-23.
Related: [[Night Shift - Story Bible]], [[Night Shift - Six-Night Offering Plan]]

## The rule in one line
He always warns you, then chases you. You always have a chance to reach the counter or the shed.

## The loop
1. **Generator dies.** Lights stutter, then go out. Text: "He's coming."
2. **Warning.** A black shape with a glowing lantern stands outside. Text: "I see you."
3. **Chase.** He comes for you. Caught = you die, on every night. Night 1 too.
4. **Safe spot.** Counter booth or generator shed. He can't get in.
5. **Banging.** 10 to 20 s at the counter, 20 to 30 s at the shed. He asks to be let in and reaches through the gaps.
6. **He gives up** and walks off. The lights are still out.
7. **Your run.** Leave the counter and he comes back. Get to the shed, fill the can, refuel.
8. **Lights on.** He leaves. The loop starts over.

## Rules
| What | Rule |
|---|---|
| First grab | Hurts |
| Second grab, same visit | Kills |
| Dodge a grab | Step back from the gap |
| Pour or pull the cord while he is outside | He hears it and breaks in |
| Fill the can while he is outside | Fine, it is quiet |
| Open the door while he is outside | He comes in |
| Stay hidden too long after he left | He comes back and bangs again |
| Flashlight on him, Nights 1 to 3 | Slows him, never stops him |
| Flashlight on him, Nights 4 to 6 | Old rule: he jumps to a dark perch |
| Ceiling runs, tentacle, lunge | Night 4 and up |
| Instant kill from behind | Gone. The fake one (scare only) stays |

## Speeds (studs per second)
You: chase jog 12.5, sprint 22 for about 7 s, out of breath 11.5.

| Night | He runs | Head start when you leave a safe spot |
|---|---|---|
| 1 | 16.5 | 1 s |
| 2 | 18 | 1 s |
| 3 | 19.5 | 1 s |
| 4 | 22.5 | 2 s |
| 5 | 23.5 | 2 s |
| 6 | 24 | 2 s |

## Basement
Climb out with the stair light off: "He's coming.", 1.5 s later "I see you." and he stands outside, 1.6 s later the same chase. After he gives up it is over, because the power is on.
Stair light on = he doesn't come.

## Not changed
- Envelope visits: crouch to hide, he may walk into the booth. They never start in a blackout. He brings the envelopes about 12 s after the lights are back.
- Story deaths (Night 6, endings).

## His lines and the notes on screen
- Lights out: "He's coming." Shows up: "I see you."
- At the door: "Let me in.", "Open the door.", "It's cold out here.", "I can hear you breathing."
- From Night 3 also: "Let me in. I'm your friend Dan.", "It's me, Dan. Open the door.", "You left me here. Let me in."
- Gives up: "I can wait.", "You have to come out." Breaks in: "There you are."
- Notes: "Get behind the counter or into the generator shed" (Nights 1 and 2), "Don't start the generator now. He'll hear it" (first 2 shed sieges), "He's gone. Start the generator, quick" (Nights 1 to 3)

## Pictures
![[warning-shape.jpg]]
![[counter-grab.jpg]]
![[shed-grab.jpg]]

## Where it lives
- `ServerScriptService.Lamplighter.BlackoutHunt`: the whole loop
- `ReplicatedStorage.Lamplighter.ChasePacingConfig`, block `Pace.Hunt`: every number
- `StarterPlayerScripts.BlackoutHuntClient`: black shape, banging, the reaching arm
- Backup: `ServerStorage.Backup_BlackoutHunt_20261223`
