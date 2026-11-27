# Porcelain Line M2b: Car Events, the Flashlight, Rain and Rule Cars — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:**
- Car-wide moments: a brake lurch that makes everyone sway, and a "next stop" chime that makes every head look up at the LED.
- The phone flashlight.
- The rain story: wet umbrellas dripping by the benches.
- Seven more entries:
  - Unshaken, Announcement and Dry Umbrella;
  - four rule cars: Do Not Fire, Hold On, Quiet Car and Stand Clear.
- That makes 22 of the 29.

**Architecture:**
- A pure `CarEvents.plan(rng, cfg, opts) -> { lurchAt: number?, announceAt: number? }` (seconds into the car) is unit-tested. RunSession starts the events, with every sequence token-held like the rest.
- The server publishes each event as a `workspace.Run` attribute holding the moment in server time (`Lurch`, `Announce`). Fx and PassengerVisuals play it on the client: sway on the activity layer, heads turned to the LED.
- Rule cars are catalog entries with `group = "rule"`. Their server function calls `ctx.setRule({ led = string, noShots = bool })` and later `ctx.passCar()` once the rule has been kept, which unlocks the door the same way a correct shot does.
- In a rule car every passenger is real. A shot at anyone breaks the rule. Breaking it is a fail with `LastFail = "rule"`.
- The flashlight is a client SpotLight on the camera, toggled with F or a phone button. Its state goes to the server (`Remotes.Flashlight`), which only uses it to punish the player in Quiet Car, so trusting the client is safe.
- Stand Clear's stare is a client check that reports to the server (`Remotes.Rule`). It can only hurt the player who sends it.

**Spec:** §4 rule cars ("breaking it is a fail"), §5, §7 (flicker covering anomaly changes, rainy night), §8 (the phone flashlight, phone controls).

## Global Constraints
- Every tell and rule reads at 844 px, and the LED rule text fits the display.
- No HUD beyond the flashlight button on phones.
- Our own rules only (the list in `docs/anomaly-list-draft.md`).

## Review Focus
1. A rule car never has a shootable fake: any hit is a fail ("rule"), and a timeout is still a timeout.
2. The lurch and the announcement stop when the car changes (token), and never play during a fail or the ending.
3. Hold On: holding counts only near a pole, and pressing the prompt early and walking away doesn't count.
4. Quiet Car: the flashlight was already on when you walked in → you get a short grace (the LED rule shows first), not an instant death.
5. Stand Clear: a quick glance at a window (under the stare limit) never fails.

### Task 1: CarEvents (pure) and the events on the client
- Unit tests:
  - 30-60% of cars get a lurch;
  - a forced lurch always comes;
  - the times fall inside the car and before the heartbeat;
  - same seed, same plan.
- RunSession starts the plan.
- The lurch is announced by a brake squeal (ForgeGUI) 1 s before. It shakes the camera, and every seated passenger sways on the activity layer: the waist pitches forward and back over `LURCH_TIME`.
- The announcement plays a chime (ForgeGUI). The LED shows "NEXT STOP" for `ANNOUNCE_TIME`, and every seated head turns up toward the LED.

### Task 2: Unshaken and Announcement
- Unshaken (behaviour, 2): forces a lurch in its car. The fake doesn't sway (attribute `Unshaken`).
- Announcement (behaviour, 2): forces an announcement. The fake's head turns toward you instead of the LED (attribute `AnnounceTurn`).

### Task 3: The flashlight
- `FlashlightClient`: F, or a phone button (`ContextActionService`, a touch button). It's a SpotLight (range 30, angle 40) on a client part that follows the camera, and it clicks on and off.
- The server's player attribute `Flashlight` is set through `Remotes.Flashlight`, with a rate limit.

### Task 4: Rain: umbrellas, drips and Dry Umbrella
- The umbrella prop is a ForgeGUI closed umbrella, leaning at the end of a passenger's bench seat.
- `dress` gives up to two passengers an umbrella.
- On the client, a wet umbrella drips (a ParticleEmitter) onto a dark glossy puddle.
- Dry Umbrella (props, 2): the fake always has an umbrella, and so does at least one real passenger. The fake's is bone dry: no drips, no puddle.

### Task 5: Rule cars
- RunSession supports:
  - `ctx.setRule` (the LED shows the rule);
  - `ctx.passCar()` (phase becomes cleared, the door unlocks, the door clunk plays);
  - in a rule car, any shot fails with "rule";
  - `ctx.fail("rule")` from the rule logic.
- **Do Not Fire:** "NO WEAPONS BEYOND THIS POINT". The car passes at once; walk through the door. Any shot fails.
- **Hold On:** "HOLD THE HANDRAIL WHILE THE TRAIN IS MOVING". The poles get a "Hold" prompt. A lurch comes at 6-15 s. You count as holding if you pressed Hold in the last `HOLD_TIME` s and you're within 3 studs of a pole. Not holding at the lurch is a fail; after the lurch, the car passes.
- **Quiet Car:** "QUIET CAR: PHONES OFF". A forced 3-5 s blackout comes at 8-15 s. Your flashlight on at any moment after a 2 s grace is a fail. After the blackout, the car passes.
- **Stand Clear:** "PLEASE STAND CLEAR OF THE WINDOWS". Something knocks on the glass to draw your eye. On the client, looking at a window (a camera ray that hits a window pane within 12 studs) for `STARE_LIMIT` s reports a stare, and the server fails the car. After `STAND_CLEAR_TIME` s, the car passes.

Tests:
- unit tests for the rule data (LED strings fit 32 characters; group "rule"; difficulty);
- a Studio RunSession.spec with a fake builder: a shot in a rule car is a fail with "rule", and `passCar` makes the door usable.
- Play checks for each rule.

### Task 6: End to end
- Timeout check over all entries. Rule cars may end as "timeout" (Hold On and Quiet Car wait for their event; Do Not Fire passes and then times out if you never walk through) or as "rule".
- Screenshots, the phone sheet, save the place, commit.
