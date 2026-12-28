# Atley + Elsen + Rowan: bounded office receiver witness

This is a first native compatibility test for three existing assets, **not** a new room, game feature or asset-count increment. In a clean Godot 4.8 host the real 0.735m Elsen desk, Atley R1.1 visitor chair and individual real Rowan wood staves are brought together on the 2m square receiver. Art/LOD review and whole-map performance are separate.

Use `python assemble.py /path/to/FPS-Game /empty/fixture` from this evidence directory. Then run:

    godot --headless --editor --path /empty/fixture --import --quit
    godot --headless --path /empty/fixture --script res://verify_desk_fit.gd -- /absolute/path/result.json

The fixture only requires paths pinned in `proof/actual-reachable-files.json`; 89 actual resources, including the test scene and script. No working project files are overwritten.

The original strict per-ray comparison is preserved in `proof/initial-75-of-76.json`: every Near-floor vertical probe on all four real soles met timber, but one of 76 Far-floor probes is above a legitimate open joint. The refined test preserves every original probe; immediately surrounding rays witness real board and real sole at a quarter-millimetre offset. All four actual glides retain at least 18/19 direct contacts, and the worst wood–sole height difference observed across all four Near/Far pairings is 0.653mm. Independent 4mm uplift controls fail as expected. The arm-top to desktop underside stays 124.49–128.27mm over fourteen physical points. The real chair collision stays clear across 21 positions along a 0.49m pullout path underneath the real 1.12m Elsen desk. Deliberately shifting it across a trestle contacts the real chair pan and a spoke. Not a seated character simulation.
