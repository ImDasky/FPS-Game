# G19 · Objective authority composition, frozen native replay

**Result:** G08 owns both actual G04 bodies and lifecycle. A host-provided two-seat configuration assigns teams; G12 scores only those server-owned bodies. G19 produces copied, typed-by-contract objective snapshots and one scoring event. This run used frozen positions inside a local headless Godot process, **not live remote objective play** or approval of M04, F01, production team selection, balance or capacity.

## Implementation and hook points

`authority/relay_objective_authority.gd` is a small composition node. In a private diagnostic authority scene:

1. Configure the existing **G08** server session with the existing **G07** authored starts. Add a **G12** objective node whose center marker is `RelaySlice/Markers/EndCenter`. Both G12 and G19 default to **no offline scoring**.
2. Bind the G19 node while G08 is waiting: `bind_session(session, objective, round_id, PackedInt32Array([2,1]))`. The two team entries are an explicit host-authored diagnostic choice; reversing them is an intentional control, not a team algorithm. Only distinct teams 1/2 are accepted for this two-seat trial. There is no change to G08's seat selection.
3. In the existing authority `player_spawned` handler, after placing each G04 body, call `register_body(peer_id, actor)`. It validates an existing native session seat, body ownership, membership and spawn origin. No client RPC or pose dictionary enters this API.
4. After `G16.step_authority(delta)`, call `sample_after_movement(tick)` once for the complete physics frame. Only the G19 owner reads those bodies into G12. It won't sample if the G08 active roster is incomplete or after an objective award. It doesn't move bodies or spawn anything.
5. Mirror meaningful `frame_committed` states and one `score_committed` record from the authority to recipients using the private diagnostic's normal authority-to-client path. The scores contain primitive fields and team entries only. Decide when to finish the G08 session outside this node; it clears its binding entries and preserves the result after G08's terminal signal. No transport or UI behavior is part of the frozen replay.

## Replay command

From the team workspace, or substitute equivalent exact source paths in a worktree:

```sh
python3 -B godot-plan/g19/run_frozen.py \
  --pilot godot-integration \
  --session godot-boot/authority_prep/relay_session.gd \
  --objective godot-plan/g12/objective/relay_objective.gd \
  --output /path/to/new-G19-evidence
```

The actual G03/G04/G07 scene/player files, G08 session and G12 score owner are copied read-only into a clean project; the manifest pins their exact SHA-256 hashes. Run twice from separate headless Godot 4.8 processes plus a planted comparison. Planned evidence, primary result and logs: `evidence/frozen-01/`.

| Predicate | Actual frozen observation |
|---|---|
| Waiting cannot score; host identity and complete body roster required | One ready never sampled; nonauthority replica declined; a deliberately omitted active body could not sample or fabricate an initial score. |
| Team mapping is server-configured and copied | Active sorted IDs 17, 41 received teams 2, 1; altering the caller's policy array or a returned frame did not change the host mapping. |
| Same-tick battle for the zone pauses capture | At tick 103, both entered the sampled zone, team 2 stayed at 2/3 held ticks and score remained 0–0. Removing both witnesses at tick 103 produced a neutral sample and exactly the intended contest assertion failure. |
| Scoring and end sequencing are exact | Team 1's exclusive hold began at 104; one award at 106, score 1–0. Duplicated or skipped ticks left the last snapshot unchanged. After capture, next sample refused. G08 ended with no live objective roster and retained the winner. |
| Disconnect while contested is not free capture | Separate G08 round produced 1+1 occupants at tick 880. Removing an active contender closed the round, removed both bodies/seat rows and conferred no score. |

**Next runtime proof before any claim:** run G16 client-axis input through a clear Relay approach until EndCenter while the second client retains its authored start. Check both clients actually receive the same authoritative single award; repeat a planted no-arrival case. Use a separately planned genuine physical paired route before claiming contested *live*, since the current right straight path clips the screen. G21 owns interactive presentation separately. No formal graph receipts are created here.
