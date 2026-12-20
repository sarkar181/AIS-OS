---
type: design-doc
status: replaced 2026-12-20 by [[Night Shift - Story Bible]] (was canon from 2026-12-03)
created: 2026-12-03
source: user brief, 2026-12-03
---
# Night Shift - Story: The Failed Ritual

Related: [[projects/roblox/design-docs/Night Shift - Design Doc|Design Doc]], the earlier Lamplighter Legend draft (replaced, now in `archives/`), [[projects/roblox/design-docs/Night Shift - Opening Cutscene Plan|Opening Cutscene Plan]].

Genre: occult horror / psychological survival horror. Setting: an isolated gas station in a dense pine forest.

## 1. Premise
The player takes a night-shift cashier job at an isolated forest gas station. At first it's ordinary: customers, products, fuel, keeping the power on. Then: noises under the floor, figures between the trees, camera feeds showing things that aren't there. The station is built directly above an underground ritual chamber. The player has unknowingly become part of a ritual that began thirty years ago.

## 2. The Order of the Hollow Light
Thirty years ago a cult in a forest settlement believed an ancient entity beyond the physical world could preserve human consciousness forever. Their leader, former preacher **Elias Voss**, found a manuscript under an abandoned chapel and prepared **The Rite of the Last Light**: seven participants, seven black candles, a central vessel, a continuous flame, a human sacrifice. They believed they could summon the entity into a prepared body and control it. They were wrong.

## 3. The failed ritual
Seven members gathered in a chamber under the chapel. The candles went out one by one. Something answered, but it entered the ritual itself instead of the vessel. The chamber distorted, voices came from under the floor, the ritual collapsed. Most members disappeared. Elias escaped carrying the original lantern, but something followed him: his shadow no longer matched his body, his voice sounded like several people at once. The cult called it **the Lamplighter**.

## 4. The gas station
Authorities sealed the chamber. Years later a private company, secretly tied to surviving members and descendants, built the station on top of it to keep the entity contained. The electrical system, generator and lighting are connected to the original containment. Light restricts its manifestation; the generator maintains containment. The cashier counter sits directly above the centre of the ritual circle. The station is a modern replacement for the ritual chamber.

## 5. The Lamplighter
A manifestation created by the failed summoning. No original human identity, can't hold a stable body: it needs human vessels. Watches from the forest, freezes when observed, moves when unobserved or when darkness lets it manifest. Strong light disrupts it. Body: dark humanoid silhouette, elongated limbs, black tendrils with deep red energy pulses. It doesn't just want to kill the player: it wants a replacement vessel. The seven participants' consciousnesses are trapped inside it; their voices sometimes come through.

## 6. The player's connection
The manager deliberately selected the player; their employment was arranged weeks before they applied. Previous employees didn't resign or vanish: they were potential vessels. The manager maintains the station to keep the entity contained and is terrified of what happens if it fails. The player is the human witness the ritual requires.

## 7. Five nights
- **Night 1 - The New Employee:** ordinary duties, then a silhouette in the trees, a camera glitch, knocking under the floor. At the end the generator cuts out briefly; something knocks seven times under the counter.
- **Night 2 - The Seven:** symbols appear around the station; customers mention figures in the forest; an old photo of seven people outside a chapel. Silhouettes gather between the trees.
- **Night 3 - The Summoning:** a hidden maintenance entrance leads underground: manuscripts, recordings, photos of the cult. A recording from Elias Voss reveals the failed summoning.
- **Night 4 - The Vessel:** dangerous power failures; the generator is wired to an old containment mechanism; evidence previous employees were selected. The manager admits the player was never randomly hired: "We needed someone to finish what they started."
- **Night 5 - The Last Light:** containment collapses; the original chamber under the station; the full truth about the seven. The Lamplighter manifests fully. Destroy the containment or complete the ritual differently.

## 8. Twists
1. The manager is connected to the cult, hired the player on purpose, and is terrified of the entity.
2. Previous employees never escaped: failed vessels or consumed.
3. The player was selected before applying (records existed weeks earlier).
4. The seven cultists are still present, trapped inside the Lamplighter.
5. The ritual never ended: the station has been maintaining the summoning for decades.

## 9. Endings
- **A - The Escape:** destroy containment and escape; a final hint the entity survived elsewhere.
- **B - The New Keeper:** the Lamplighter consumes the player with its tendrils and takes their place behind the counter in their uniform and name tag. A customer walks in. It turns toward them. The ritual continues. *(Matches the existing "Taking your place" death scene and DrainKill tendrils.)*
- **C - The Seventh Sin:** reverse the ritual to free the seven; the entity destabilizes, with consequences shown in the final cinematic.

## 10. Creative vision
Start as a fairly normal gas-station sim and slowly turn into occult horror. Atmosphere, mystery, environmental storytelling, psychological tension. The story is found, not told: old recordings, manuscripts, employee photos, strange customers, camera anomalies, hidden symbols, the underground chamber, the Lamplighter's behaviour. Everything the player does on shift (generator, lights, serving, staying) secretly serves the ritual.

## Decisions (2026-12-03) and what's left to change
Canon: this story. Single-player. Shift and job ad: 11 PM - 5 AM. Fixed protagonist; the game is first-person.

Still to update in the game:
| Topic | This story | Currently in the game / docs |
|---|---|---|
| Lamplighter origin | Created by a failed cult summoning | Old lamplighter who traded a girl to the forest thing ([[projects/roblox/design-docs/Night Shift - Lamplighter Legend|Legend]]): opening fireside cutscene, envelope, girl |
| Lamplighter look | Dark silhouette, long limbs, black tendrils, red pulses | Stooped figure, old uniform + cap, name tag, oil lantern (rig built); tendrils already exist in the DrainKill death |
| Shift hours | Midnight-6 AM (story) / 11 PM-6 AM (job ad) | Game clock is 11 PM-5 AM, 9 real minutes (2026-12-03) |
| Players | Single-player | 1-4 co-op decided 2026-11-30 (decisions log) |
| Structure | 5 scripted nights with story beats + 3 endings | Endless nights, harder each night; story via the envelope |
| Night-end lines | (none) | NightTransitionConfig lines reference the girl, the road lamps, the envelope |

## Built: Night 1 story beats (2026-12-09)
Code: `ServerScriptService.Story.StoryDirector` (when) + `StarterPlayerScripts.StoryBeatClient` (look and sound). Scares only, nothing can hurt the player. Times are on the shift clock.

| Time | Beat | What happens | Dev key |
|---|---|---|---|
| 12:30 AM | Silhouette | A black human figure stands 40-55 studs out, at the edge of your view, outdoors. Look straight at it or walk close: gone. | 8 |
| 2:20 AM | Floor knocks | Three slow, muffled knocks under the floor right next to you. Waits until you're inside the store. | 9 |
| 4:40 AM | The Seven | Lights stutter and die (your screen only, the generator hum stops), 7 knocks under the checkout counter, the 7th deeper, then the lights flicker back. | B |
| (later) | Camera glitch | Waits for the CCTV monitor (references coming). | - |

- The silhouette is the manager's model painted black, a stand-in for one of the Seven. Swap `ReplicatedStorage.Story.SilhouetteFigure` (built by StoryDirector from `ServerStorage.ManagerModel`) when the real model exists.
- Known gap: the drinks fridge, its sign and the desk clock are not on the generator, so they stay lit in any blackout (also in real outages).
