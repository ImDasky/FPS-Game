# G12 · Relay objective contact and scoring fixture

**Outcome:** executable Godot support evidence for the first one-zone Relay pilot. G03's measured center path meets G04's actual controller and an authority-only score rule. That is not a completed match, accepted M04/M06, or F01/human approval. No new visual art, collision changes to the source scene, weapons, or combat.

## Use and replay

From a checkout, point the arguments below to the exact G03/G04 inputs. The evidence directory must be unused.

```sh
python3 -B run_probe.py --godot godot4 \
  --slice /path/to/scenes/relay_slice.tscn \
  --player-dir /path/to/player \
  --output /path/to/new-result
```

The runner stages only those exact inputs plus the objective and tests, creates an isolated headless project, runs two separate positive Godot processes and a planted blocker control, and rejects an engine error, unexpected status, missing packet, non-identical positive replays, or control that does not physically stop arrival. `evidence/run-01/result.json` pins each staged input by SHA-256 and retains the complete state timelines. Godot engine: 4.8 stable official Linux, 60 fixed physics ticks/s. No production user hardware or project export exercised.

| Plan question | Checked in this fixture | Still required |
|---|---|---|
| F01 / M01: Can a person read the route? | Reuses the exact G07/G03 `RelaySlice/Markers/StartCenter` (0,0,9) and `EndCenter` (0,0,−3.1). The pilot contact is deliberately not a new mode, map landmark or design choice. | A person must choose and walk both hidden-label routes, observe the planted misleading condition, and review the pilot brief. This automated walk and the older Blender tests do not sign F01, validate an objective cue, or compare alternate starts. |
| M02 / M03: Is contact physically reachable? | Real G04 standing capsule traversed the straight center path twice. Each run 178 ticks to contact, 237 grounded ticks to award with no blocker collisions, finish within 0.22 m of marker. The control collides 202 times at Z=1.70 m, never enters or scores, and correctly fails the route assertion. | Opposing bases, alternate routes, sprint/crouch, selected F05 dimensions and travel/sightline checks remain open. Teams used the same start sequentially; this is no fairness test. |
| M04: Does the score follow objective occupancy? | Empty resets; opponent on the exact closed boundary contests at the last hold tick; reversing entrant order is identical. An entrant outside the boundary or on another elevation does not contest. One team's extra occupants do not speed the hold. Sole takeover resets progress for the incoming team. Only one award per round is emitted. | Approved gameplay parameters, signed F01, accepted N05 team assignment and M02, independent review with a real server driving both clients; only then consider an official M04 receipt. |
| M04 / G08: Can clients hand out points? | No RPC exists here. Offline mutation is disabled by default; a nonauthority node and a remote-owned body failed. Invalid or duplicate occupants, a rogue position field, and same/gapped ticks fail without mutating state. | An adapter must supply the authoritative, alive/connected team-assigned G08 body set and publish a server snapshot only. Test actual opposite entrants, disconnects and clients receiving the same capture result, not merely this guard. |
| M06 / M07 / M12: Do two rounds repeat clearly? | Candidate logs rounds 1 and 2; winner and held counters reset; teams 1/2 score sequentially at server ticks 237 and 474. A duplicate award is rejected. | These rounds reset only a local diagnostic avatar. Server join, spectator/late-join, combat/death, fair respawn, telemetry and accessible client presentation are untested. |
| M08 / M09 / M10: Is one playable match usable at scale? | Nothing claimed. The 20-row guard is not simultaneous-network evidence. | Real packaged clients/server, workload/budgets, 20 active clients, a smaller human playtest, and then human 10v10 side swaps. |

## Integration seam

The exported node `objective/relay_objective.gd` can be mounted under the **server** pilot as a separate component. Set `center_marker_path` to the actual EndCenter marker. Current half extents `(0.65, 0.25, 0.55)` m and 60 exclusive ticks are inspectable pilot controls, **not** final tuning. At 60 Hz this is one second of sole presence. Contested pauses, empty resets, opposite sole team starts its own hold, captured locks until a new round. The complete tick roster is evaluated atomically by body soles in marker-local space.

- G08 owns connected IDs, spawned authority bodies and lifecycle. G08 currently assigns diagnostic spawn slots, **not** team membership. Do not equate slot with team as a shipping rule or infer team from arbitrary peer ID.
- After authoritative spawn/team selection call `begin_round(id, tick_before_first_sample)`. Once per physics tick **after server body movement**, call `sample_tick(tick, [{"peer_id": id, "team": team_id, "body": body}, ...])`. Mix neither client-supplied poses nor client-authored membership into this list. Local-only replay explicitly sets `allow_offline_diagnostic=true`; production and replicas leave it false.
- Record `capture_awarded(round_id, server_tick, team)` once in the G08 authority and publish a mirrored snapshot to clients via its existing read path. This component owns no sockets or UI. It validates connected ID/authority at the mutation boundary but does not invent the peer-to-body/team mapping; only the trusted lifecycle adapter can supply that.
- Do not invoke `begin_round` until actually starting a round. Consecutive monotonic samples, unique bodies/IDs and captured-state lock are intentional. Leaving an objective empty is valid; an empty roster on a missing tick should not be passed off as a complete snapshot.

**Next ready supporting job:** add the G08 authority adapter and exercise real two-client objective agreement on the same G07 center path while preserving the offline unit/walk control. Keep the v7 acceptance dependencies and F01 human review open. Root alone integrates on the review branch.
