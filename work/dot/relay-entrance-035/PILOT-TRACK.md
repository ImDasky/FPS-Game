# Playable pilot track • draft, unapproved

This is a working draft from the v7 pilot and the pinned repository handoff. It does not change the planner, sign F01, approve F02, or assert a playable build. The latest Relay junction remains a controlled 03.5 candidate, not a map rollout.

## F01 • Define the pilot — draft for human review

- **Player fantasy:** an original present-day infantry game. Make cover, routes and the contested space understandable while moving. The Relay experiment is a candidate reference for close-range physical craft, not approved match content.
- **Working match loop:** join a dedicated match → spawn with a common rifle → move to and contest one infantry objective → respawn as required → present a match result. Scoring, matchmaking, team assignments and objective timing are not yet selected or implemented. Maximum 20 players; up to ten per team is a pilot assumption.
- **Visual bar:** close-range surface depth that reads in neutral and grazing light, while the objective and moving player stay legible in context. Battlefield and Call of Duty are references, not fidelity claims.
- **Pilot boundaries:** PC and Godot 4 are the target, with a headless Godot authority for the pilot. One full graybox and two dressed encounters are pilot assumptions, not a ten-map rollout. No vehicles, systemic destruction, engine or hardware parity claims in the pilot.
- **Reject a build** if players cannot read a route to the objective, the encounter cannot be joined and completed reliably, or measurements miss the approved client/server budgets. The last gate needs thresholds from F04. Test the deliberately misleading but attractive route before approving this brief; no human signature exists.

## F02 → F03 → first executable slice

1. **F02: Verify execution access.** Record the actual model and effort, concurrent runs, checkout, permissions, engine/compiler, GPU and capture. Probe a real import and retrieve its output. Confirmed so far: six concurrent Astra 6.2 Max agents, private GitHub source access, new review branch, Blender 4.3.2. Godot 4.8 stable official is available in the development runner. Outstanding: real Godot import evidence and independent review, exact private LFS provenance if needed, target GPU and exported runtime checks. Historical Unreal probes are archived evidence, not active gates. A Blender import does not substitute for a Godot import.
2. **F03: Pin the toolchain.** After F02, reproduce a clean Godot checkout/import, launch a client and headless authority, and verify their export and startup. Pin engine and export templates plus language/runtime/plugin versions if they become dependencies. No such build has been verified.
3. **F04 (depends on F01 + F02, not F03): Agree how success is measured.** Hardware, resolution, frame and tick times, resource budgets and run conditions need authoring and human review. Do not fill them in from Blender or from another project.
4. Proceed through the live dependency graph to a playable graybox and one repeatable hosted encounter before multiplying art variations. Validate player views and server outcomes separately; a 20-player ceiling is a requirement, not capacity proof.

Keep source revisions, captures, negatives, test logs and rollback with each change. Review experimental results on this branch; never treat committed notes as acceptance.

See [GODOT-QUEUE.md](GODOT-QUEUE.md) for task ownership, next milestones, and completion handoffs.
