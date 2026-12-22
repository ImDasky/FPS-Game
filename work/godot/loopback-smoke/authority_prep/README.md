# G08: moving a real Relay receiver from ready to an orderly close

`relay_session.gd` owns the two-seat pilot lifecycle. Configure it on the server with the StartLeft/StartRight **global transforms**, then bind `relay_session_link.gd` on the same node path in each process. Only the authority decides who spawns and where. A client sends the link's parameterless `signal_client_ready()`; the server reads the Godot sender ID. Two distinct readiness declarations atomically convert pending peers into two stable slots (ascending ID). Listen to `player_spawned(peer_id,slot,spawn)`, `player_removed(peer_id)`, and `round_finished(reason)` on the server. Clients receive a snapshot through `state_observed`. Explicit end or loss of either active participant closes the two-seat round; a lobby dropout frees that seat. Ended nodes cannot be reset: create a fresh session and link for a new pilot round. This is deliberately not a team, respawn, account, reconnect or 20-seat policy.

Linux source-receiver test: from this artifact's parent run:

```sh
python3 run_relay_round.py --pilot /path/to/Godot-G07-pilot --report /tmp/G08.json
```

The wrapper stages clean, isolated copies of the 3 named Godot scene/controller files, hashes their exact bytes, runs 19 state/unit checks, starts three headless Godot processes and inspects every UDP binding in Linux `/proc`. Both clients must see the exact two IDs, distinct source markers and then an empty terminal snapshot. The authority instantiates the actual two G04 CharacterBody3D controllers in G03 collision geometry and checks both contacts for 10 consecutive physics ticks before orderly removal. Clients in this probe display/passively hold transforms, **not** playable networked movement, and the test is run from source rather than packaged exports.
