# Relay Godot pilot — review candidate

Run from this folder with Godot 4.8: `godot --headless --path . --editor --import`, then `godot --headless --path . -- --pilot-smoke`. For a local interactive walkthrough run `godot --path .`. The candidate uses a stock-derived collision graybox and provisional 0.30 m-radius controller. It is not the archived art scene, a cooked export, or a finished or accepted game.

Root verified the imported scene opens, the player is grounded at the center start, and the first-person camera is active. Independent G06 tested real 12.1 m traversals in Godot: center/left completed 186 simulation ticks each direction without issue; the screen-side approach still reaches its endpoint but deflects the test body 11.66 cm. Centered obstruction and removed floor failed as intended. See the QA report. Full gameplay, target hardware, and human route review remain open.
