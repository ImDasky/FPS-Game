# G06 · Independent Godot Relay pilot review

Run the unmodified G03/G04 player and scene together from a fresh, disposable project. This is an editor/source-project **offline movement prototype** in Godot 4.8. It is not an exported game, multiplayer gameplay, proof of human readability, final player sizing or visual acceptance. Parent-held Blender / v7 evidence stays distinct. No main writes. 

## Reproduction

Place the reviewed scene under `scenes/relay_slice.tscn` and player under `player/relay_player.tscn` (and its script), with `project.godot` at the project root. With Python 3 and Godot on PATH:

```sh
python3 qa/replay.py --scene-project /path/to/godot-project --report /tmp/new-g06.json
```

For separate source roots, add `--player-project /path/to/player-project`. No external packages, renderer or network connection needed. The script tests headless project copies, not a pre-exported binary. Use a fresh report path. It refuses to treat a missing screen fixture as success.

- `evidence/g06-reviewed.json` pins exact source hashes and full numerical results. 30 checks pass per clean run; three fresh clean process reports match, including after restoring the deliberate break. The 12.1 m centerline and left stripe are traversable both directions (186 ticks at fixed 60 Hz, same controller). On the right +0.6 m stripe a .30 m radius controller touches the screen and slides sideways by 0.1166 m, **yet still reaches the end**. Centerline travel is not proof of broad route clearance. The fixed-space .18 m gauge clears that same stripe. Measured source-side screen/bolt x=.793 m reproduced by the Godot proxy; this is not a 1:1 import of the full original scene. No flat-floor proof is generalized to elsewhere.
- A centered screen blocks the controller. Disabling floor collision makes the character fall; restoring it restores movement. A separate independent mutation in a temporary file preserves the screen visuals and disables collision only; the harness rejects it with exactly five failures and exit 2. Stocks are unchanged. SHA, parameters, and reading distinctions are in the report.
- `evidence/g02-independent.json`: replayed the G02 import in separate temporary projects. The detached control and the correctly oriented chip pass; wrong units and a reversed chip fail. The G02 report is identical to the original saved fixture. It does not establish that a full Relay art package imports.
- `evidence/g05-independent.json`: repeated the G05 smoke from an isolated copy. Three actual processes were individually bound to Linux loopback UDP. Two distinct clients acknowledged the authority's roster, and all exited 0. The deliberate negative is an offline data mutation, not a network or security test. No scene replication or human match is implied.
- `qa/corroborate.py`: independent from the G02/G05 authors' verdict logic; checks native importer volumes against column integrals over both watertight, oriented source OBJ meshes; separately checks actual client/server events and kernel-observed bindings, then deliberately falsifies one roster. To regenerate `evidence/independent-source-and-roster.json` use `python3 qa/corroborate.py /path/to/generated-obj-dir evidence/g02-independent.json evidence/g05-independent.json`.

**Next:** verify the combined playable main scene from a clean checkout using real controls, then repeat authority/client checks inside that scene rather than treating standalone fixtures as an integrated session. Human route readability and performance at the full 20-player target remain open.
