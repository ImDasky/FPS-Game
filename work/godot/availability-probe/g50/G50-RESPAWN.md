# G50: one actor unavailable and returned during the same Relay round

Detached Godot 4.8 authority fixture on exact 18-file G44 source manifest
4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0.
The configured game scene/project and all runtime bytes are copied unchanged.
Only the test scene and three scripts execute extra behavior; no network,
combat, damage, weapon, account, new spawn, packaged game or default change.

- G38/G41 admit and assign Team 1 to StartRight (+0.6, 0, 9) even though its
  peer has G08 slot 0. The other remains Team 2 at StartLeft. Real G08 and
  G19 maintain that same roster. G24 timestep, per-body tables, removal
  and epoch allocation are reused; a local-only shim supplies deterministic
  inputs/registration instead of any network ingress or remote epoch grant.
- An abstract, physics-tick-only event makes only Team 1's tested actor
  unavailable. The existing body remains parked (deliberately inside the
  original objective after a test placement, NOT a new spawn), hidden and
  collisionless, removed from movement ownership with its cache and epoch
  cleared, and omitted from the authority's G12 occupancy input.
- On the return tick, only the other actor gets the ordinary movement
  step, then G13 restores the same accepted actor at the original Team 1
  starting marker. It regains original collision and eligibility, with
  velocity and cached intent zero and a new epoch. No changed team/seat,
  alternate spawn, disconnect, or checkpoint of the other actor.
- Result: 23 native checks passed; 71 consecutive unavailable ticks had
  zero Team 1 occupancy, hold and score. Target epoch 1 became unavailable
  and newly registered as 3; Team 2 epoch 2 and its complete 116-sample
  position/velocity/ground/input trace matched both controls exactly.
  Old local route input was rejected both during absence and after epoch
  reissue, the original G23 wire rejected an earlier genuine objective
  frame, and fresh input moved the returned actor. G08 end removes both.
- Matched no-event run: actual G12 captures Team 1 at tick 77 after 60
  exclusive ticks. With only the availability filter deliberately disabled,
  the unavailable parked body causes the same bad score. That planted
  case fails the two intended occupancy/capture checks; movement of the
  other actor still matches exactly.

Run on the detached copy with Godot 4.8 and Python 3:

    python3 run_g50.py --report evidence/new-replay.json

Actual result is evidence/G50-native-round-local.json. The trace's
older objective frame is a G23 authority presentation rejection, not a
demonstration of stale RPC receipt handling across a networked respawn.
Shipping would need a reviewed authoritative availability policy and
client replication schema: the unmodified receiver currently expects a
two-body position set while this fixture removes one body from its movement
table. Real ENet availability/epoch/respawn receipts, visibility/collision
presentation, failure/abort policy and independent QA remain separate.
No task or formal gameplay mode is accepted from this experiment.
