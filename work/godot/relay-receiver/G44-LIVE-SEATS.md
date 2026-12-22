# G44: admitted team and seat drive the same Relay receiver

**Source candidate only.** Exact G35 manifest `4b529354…14b73` remains
unchanged, along with the launcher/export already in use on that revision.
G44 uses the same configured Relay default scene, two authored starts,
G04 body, G08 round lifecycle, G12/G19 objective, G24 motion/checkpoint
epochs, G35 intermission behavior and two-client-only loopback ENet scope.
No export/package rebuild, rendering, formal gate, public connection,
reconnect/timeout policy, additional spawn, map or player count.

## Integration

- The existing reliable generation-scoped Ready RPC gets an actual current
  connection's sender ID. Only the host, on the first valid Ready for that
  ID, admits it via the unchanged G38 ledger at capacity **two**. Subsequent
  live duplicate Ready requests cannot allocate another seat or actor. The
  first Ready can publish a waiting roster without constructing a body.
- On the second unique valid Ready, G41 freezes the accepted roster
  revision and configures existing G08 source with the accepted **team's**
  authored spawn: Team 1 right, Team 2 left. G08 still allocates numeric
  slot order for identity. The host binds existing G19 to G41's accepted
  teams-by-slot before either body spawns. Only real G08 spawn/removal
  callbacks allocate/retire actors; motion and checkpoint use those feet.
- Clients require the same authoritative accepted team, slot and spawn
  as the live roster before constructing the two replicas. Local HUD
  team and remote palette/geometry variant derive from the accepted team.
  An active objective snapshot that disagrees with that roster fails
  rather than silently using a slot as team.
- Rounds are fresh G08/G19 instances after ordinary cleanup, with the
  existing live lobby ledger and motion epoch/wire preserved across
  rematch. The same two admitted peers must both Ready again; this does
  not seat them again or reshuffle their teams. Actual peer departure
  releases its lobby seat. Existing G35's normal intermission cancellation
  remains authoritative; active departure ends the two-player round rather
  than replacing a running actor. Both transport exits leave no lobby seats.

## Proof

All four native runs from the same 18-file source manifest
`4901f8f5c66e9c969b442ec3aea746e37d8a96c77caaced5ca68c8c16ab859d0`
used the actual configured default and `[0,0,0]` exits. Dedicated test
readiness gates control the order of ordinary Ready messages only after
all three localhost sockets are audited; no ID or team is injected.

| Run | Verified |
|---|---|
| Lower peer Ready first | Sorted slots received teams `[1,2]`; slot 0 used right and slot 1 left. Both actual client anchor positions, team styles/HUD, and G19 accepted teams agreed with the accepted live roster. |
| Higher peer Ready first | `[2,1]` slot order was exercised separately, with the same team-to-physical-side policy. |
| Both normal arms | Two fresh rounds in one connection, valid owned inputs and marker-bound captures (Team 2 then Team 1), both receipts for each score and reset, stale input/result rejection, no third round, both actual bodies and lobby emptied. |
| G35 ordinary intermission departure | Surviving label preserves Team 2 capture and 0:1, shows the accurate cancellation, no subsequent round or roster. |
| G22 collision-only control | With `[1,2]` accepted teams, the actual permitted route ended against the planted box at z≈1.70012 m, 151+ native contact ticks, no award/reset; normal departure cleared the remaining view. |

`evidence/G44-compact.json` indexes all four raw report hashes. These
are headless engine/socket/scene-tree/Label checks, not human input,
rendered screenshot or public/multiplayer scale validation.

```sh
python3 launcher/launch_relay.py --project game --mode verify --ready-order lower-first --report evidence/new-lower.json
python3 launcher/launch_relay.py --project game --mode verify --ready-order higher-first --report evidence/new-higher.json
python3 g34/intermission_departure.py --project game --launcher launcher --report evidence/new-departure.json
python3 blocked/run_blocked.py --project game --launcher launcher --report evidence/new-blocked.json
```

Runtime delta: `receiving/relay_game.gd`, `authority_prep/relay_round_link.gd`
plus `lobby/admission_ledger.gd` (byte-exact G38) and
`authority_prep/relay_seat_handoff.gd` (G41 with only two authority-owned
read accessors needed by G19). All other 14 baseline runtime bytes, the
default `.tscn`, and the existing native input autoload are unchanged.
Test scripts stay outside the runtime file manifest. The released G35
package must not be relabeled as G44; review and fresh exact-pin export/
replay would be separate actions. Do not mark formal N04 or N05 accepted.

