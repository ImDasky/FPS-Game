# G20: two-body authority checkpoint composition

**Native, local fixture only.** Unchanged G08 Session drives two original G04
bodies from G03 left/right markers through its real signals. The host uses
`OfflineMultiplayerPeer` and locally generated command axes; it has no socket,
external clients, or RPCs. G13 placement is unmodified. This is not proof of
client resets, network authority security, concurrent occupancy, snapshots to
clients, or a 20-player run. The command ownership loop is fixture content, not
another production owner.

## Verified in Godot 4.8

- Admit 29 before 11. The real session assigns 11 to the authored left marker
  and 29 to the right independent of arrival order. The corresponding
  characters have no automatic input or physics processing.
- Queue 11 once from `_process` at tick 53. Duplicate and unknown IDs are
  rejected. The request leaves pose and intent alone until physics tick 54.
  Tick 54 resets only actor 11, clears only 11's cached command and substitutes
  placement for 11's ordinary motion step. Actor 29 still steps the expected
  50 mm that tick. No reset touches the roster.
- The reset actor stays at its checkpoint until fresh input, with zero
  measured forward drift; its new 0.5-axis command drives it another 0.700 m.
  Actor 29 moves 1.250 m over the reset owner's idle window. Every trace value
  for 29 (position, velocity, pitch, ground state, intent) matches the no-reset
  control for all 102 ticks.
- Two planted counterexamples: holding 11's cached command re-drives it
  1.367 m without fresh intent; blanket-clearing commands stops 29 despite no
  change to its pose at the reset moment, diverges at tick 54 and ends 2.333 m
  away from its control path. Both arms fail their intended checks.
- Queue a checkpoint for 29 and then remove it through G08 before the next
  physics tick. The session ends because a participant left, removes both
  bodies, and clears both slots' fixture commands and pending work. The
  departing actor never resets.

## Replay and integration boundary

Use an isolated copy of `tests/g20_authority_reset_probe.gd`,
`tests/g20_authority_reset_probe.tscn` and `tests/run_g20_probe.py` with G03
`scenes/relay_slice.tscn`, G04 `player/relay_player.{gd,tscn}`, G08
`authority_prep/relay_session.gd` and G13 `player/relay_checkpoint.gd` in a
Godot project. Exact unchanged inputs are pinned in the Python runner.
Use the test project settings (60 Hz) if making a new detached fixture; do not
replace an existing Godot project configuration.

```sh
python3 tests/run_g20_probe.py --project . --output evidence/g20_authority_reset_result.json
```

This fixture's peer-ID queue is not a new production subsystem. Later network
integration should compose the existing G13 helper with G16's authoritative
`clear_input_for(peer_id)` and a per-body skip (not `step_authority` over all
actors on the reset tick). Clearing the last applied axes does not handle an
old command already in transit; add and verify per-actor command epoch/fencing
as part of the real network lifecycle. G19 may observe lawful post-step bodies;
this fixture does not define reset eligibility for objective scoring.

