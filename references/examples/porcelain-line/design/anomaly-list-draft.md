# Anomaly list: draft 1 (2026-11-16)

Our own list, written from scratch for **our** setting: a modern late-night metro on a rainy night, faceless porcelain
mannequin commuters, an LED route display, windows that reflect, and solo or duo play. A few entries are common
genre tropes (marked *trope*); everything else is built from our setting. One fake commuter per car.

**Action column:** **Shoot** = shoot the fake. **Rule** = obey the car's rule; shooting or breaking it kills you.
**Act** = do something specific in time.

**Phone check:** every tell must read at phone size (844 px wide). No tiny text, no one-pixel details.

## Body (the fake gets its body wrong)
| # | Name | Tell | Action | Notes |
|---|---|---|---|---|
| 1 | Hairline | A thin crack runs across one porcelain face: it's already breaking. | Shoot | Ties into our crack reveal. Easy, so it's a good first anomaly. |
| 2 | Warm Porcelain | One head has a faint flesh blush under the white, like skin under paint. | Shoot | Medium. Colour shift on the head material. |
| 3 | Over-Turn | The head rests turned all the way round, facing the window. *trope* | Shoot | Easy. Neck joint at 180°. |
| 4 | Long Reach | A seated commuter's arms hang down to the floor. *trope* | Shoot | Medium. Move the elbow and wrist joints apart. |
| 5 | Backwards | Jacket buttons and bag strap are on the back; the toes point the other way. | Shoot | Hard. Body yawed 180° on the hips. |
| 6 | Shadowless | One commuter casts no shadow under the strip lights. | Shoot | Hard. `CastShadow = false` on that rig. |
| 7 | Featherweight | The seat cushion doesn't dip under them; there's a hair-thin gap of light under the legs. | Shoot | Hard. Late-run only. |

## Behaviour (the fake moves wrong)
| # | Name | Tell | Action | Notes |
|---|---|---|---|---|
| 8 | Unshaken | When the train brakes, everyone sways except one, who stays perfectly still. | Shoot | Medium. The brake lurch is a scripted car event. |
| 9 | Late Copy | Two commuters do the same idle motion; one is half a second behind the other. | Shoot the late one | Medium. |
| 10 | Announcement | The LED chimes "next stop" and every head tilts up to it, except one that tilts toward you. | Shoot | Medium. Doubles as a reveal-timing tell. |
| 11 | Seat Shuffle | The lights flicker off for a moment; when they come back, one commuter sits one seat closer. *trope* | Shoot | Medium. Moves only when unobserved. |
| 12 | Tracker | One faceless head follows you as you walk past. *trope* | Shoot | Easy. Look-at on the neck. |

## Props (what they carry or wear is wrong)
| # | Name | Tell | Action | Notes |
|---|---|---|---|---|
| 13 | Dry Umbrella | It's raining tonight. Every umbrella drips onto the floor except one, which is bone dry. | Shoot | Medium. Builds the rain story. |
| 14 | Wrong Season | One commuter has snow melting on their shoulders. | Shoot | Easy-medium. |
| 15 | Live Feed | One phone screen shows a live view of **you**, from where they sit. | Shoot | Medium. ViewportFrame on the phone prop. |
| 16 | Twins | Two commuters wear the exact same outfit and bag. The fake has its bag on the wrong shoulder. | Shoot the mirrored one | Hard. |
| 17 | Your Steps | Sound leaking from one commuter's earbuds is your own footsteps, in time with you. | Shoot | Medium. Audio only, so also give it a visual cue for players with sound off. |

## Reflection (the window tells the truth)
| # | Name | Tell | Action | Notes |
|---|---|---|---|---|
| 18 | Window Only | An empty seat; in the window reflection someone sits in it. | Shoot the empty seat | TJ's idea. Mirror-world copy only. |
| 19 | No Reflection | One commuter has no reflection. *trope* | Shoot | Easy-medium. |
| 20 | Looking Back | A commuter faces away from you, but their reflection faces you. | Shoot | Medium. |
| 21 | Lag | A reflection moves a beat after its commuter. | Shoot | Hard. |

## Rule cars (the LED display or the ads announce a rule)
| # | Name | Rule shown | What happens | Notes |
|---|---|---|---|---|
| 22 | Stand Clear | "PLEASE STAND CLEAR OF THE WINDOWS" | Looking at a window for more than 2 s lets the fake reach out of the glass. Find the fake without staring. | Our own rule. |
| 23 | Hold On | "HOLD THE HANDRAIL WHILE THE TRAIN IS MOVING" | When the train lurches, hold the rail (interact) or you fall into the fake's reach. | Act. |
| 24 | Do Not Fire | "NO WEAPONS BEYOND THIS POINT" | The fake is in the car but can't be shot; shooting kills you. Walk through calmly. | Trap. |
| 25 | Quiet Car | "QUIET CAR: PHONES OFF" | Your flashlight or phone light must stay off; turning it on wakes the fake. | Our own rule. The flashlight mechanic is still open. |

## Duo-only (2 players)
| # | Name | Tell | Action | Notes |
|---|---|---|---|---|
| 26 | Split Sight | Only the spotter can see the fake; to the gun holder its seat looks empty. The spotter must guide the shot. | Shoot (talk it out) | Solo version: visible only in the window. |
| 27 | Copycat | One commuter copies your partner's movements and emotes. | Shoot | Uses the partner's live motion. |

## Attackers (act fast)
| # | Name | Tell | Action | Notes |
|---|---|---|---|---|
| 28 | Stand Up | A commuter rises and walks toward you as the timer runs. | Shoot before it reaches you | Easy, loud. Good early scare. |
| 29 | Door Hold | The fake waits by the next door; walking past it without shooting kills you. | Shoot | Medium. |

## Open questions for TJ
1. How many anomalies at launch (this draft has 29), and do we add easter eggs?
2. Flashlight: in or out? It decides whether "Quiet Car" and darkness tricks exist.
3. Should the rain outside (dripping umbrellas, wet floors) be part of the setting?
