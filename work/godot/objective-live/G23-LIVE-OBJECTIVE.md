# G23 · One authoritative Relay objective, two real local clients

**Verified:** one Godot authority and two independent clients used the same pinned G07/G08/G12/G16/G19 inputs. A scripted local G16 axis input drove the selected left-seat body into the existing EndCenter volume. The authority recorded one capture and both clients directly observed and echoed the same capture and terminal frames. A planted physical wall stopped the route and neither client saw a hold or a score. This is a source-run headless proof, **not** normal interactive G21/G25 usage, contested live, matched team route balance, packaged export, combat, formal M04 or F01 acceptance, or human/20-player play.

## Shared presentation interface

Re-use only `authority/relay_objective_wire.gd` in the playable receiving scene, along with the existing pinned G12/G19 authority components. `live_probe/` is the deliberately controlled test, not a parallel game.

- Authority and clients mount the same `RelayObjectiveWire` Node name/path. Only the server calls `wire.bind_authority(g19_owner)`. Existing authority controls and body lifecycle still belong to G08/G16. The shared wire has only a server-to-client frame RPC and never accepts an objective command or pose.
- The frame contains `round_id`, `server_tick`, `session_phase`, `objective_phase`, occupancy, holding team, winner, the diagnostic score and the two explicit team rows. Listen to `state_observed(frame)` or read `latest_frame()`; output is copied. `holding` reports a transition, not a continuous progress bar. Terminal closure can share the award's tick. A restart must use a newer round ID and a newly configured G08/G19/G12 owner. Do not overwrite an already-finished round or equate seat labels with final teams.
- On the server bind the G19 owner before G08 receives ready. Configure G12 against `RelaySlice/Markers/EndCenter` (0,0,−3.1) with no offline opt-in. Register actual G08 bodies only after their marker placement, and sample once per tick after G16's motion, until capture or terminal. The tested two-seat host policy explicitly chooses teams `[2,1]`; no client chooses team.
- For the shared test-only G24 checkpoint extension, override `_close_after_objective_fence(reason)`. This hook is after both valid award echoes and after recording the physical walk. Base physics will still step and publish poses while G23 ends its path checks. Invoke the inherited close hook only once after reset receipts. This does not start a second round.

## Reproduce the runner

Use a fresh Linux evidence directory (requires readable per-process `/proc` for the socket audit):

```sh
python3 -B godot-plan/g23/run_live.py \
  --boot godot-boot --pilot godot-integration \
  --g12 godot-plan/g12/objective/relay_objective.gd \
  --g19 godot-plan/g19/authority/relay_objective_authority.gd \
  --output /path/to/fresh-g23
```

Every critical G07/G08/G12/G16/G19 input is pinned in the runner. The prior independent G22 frozen G19 replay matched the original evidence SHA `f70b2c0be5dfa5039e61750e16e2e187f826fe6964a9a0e17014bfe259b0e564`; no change to that implementation is hidden here. The runner copies the pinned files into an isolated source project. For each trial it starts a server and two client processes with distinct IPv4 loopback-only UDP allocations; audits each actual process's sockets before sending ready; and compares raw authority and independent client logs, not just a status banner.

| Predicate | Receiving result |
|---|---|
| Real client intent walked the original authored route | Left actor followed G16 forward and release; began x≈−0.60 m, z=9.0 m and finished z≈−3.251 m with zero blocking contacts. Right actor remained at its original start. |
| One authoritative score / two observations | Neutral → holding → captured → ended. A 60-tick exclusive hold yielded one team-2 capture (0–1). Both clients matched the capture and terminal frames bit-for-data and provided exactly one echo for each. The two clients' motion streams were running during receipt; clients did not author score. |
| The physical route is a causal prerequisite | Exactly one collision obstacle added to the planted server scene (not the branch assets), width 2.20 m, Z=1.30 m. The same left intent stops at Z≈1.700 m. There is no holding, capture, or award echo; clean terminal remains 0–0 and both clients agree. |
| Preserved gameplay scope | No new navigation, art, release, weapons, tactical rules, respawn or modes. The known right straight path is not declared usable. The frozen G19 contest is not passed off as live. |

Primary evidence: `evidence/final/result.json` and its six logs. A pre-repair diagnostic used distance to the center line as the success guard on a lane intentionally offset 0.60 m; it was never accepted. The final predicate checks end progress along that lane plus real G12 zone membership, not distance to the center line. Test inputs, imagery and all remote files remain untouched.
