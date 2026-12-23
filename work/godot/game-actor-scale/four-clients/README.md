# G95 — four real local clients with distinct owned Relay bodies

One detached Godot source wave: one native authority and four ordinary native ENet clients, each with its own audited IPv4 127.0.0.1 UDP endpoint and PID. It uses the exact G38 lobby ledger and exact G63 Relay prefab, controller, and ordinary first-person input view. Only a plain synthetic collision floor and four artificial starting coordinates are present; there is no real game map, roster integration, navigation, weapons, scoring or public server.

All four ordinary Ready calls and receipts backed a single 2+2 roster (revision 4). Four distinct native authority bodies spawned only after admission, grounded, and were paired with exactly one authentic Godot owner at each client. The local camera for each client followed only its own replica. In four sequential legs, a genuine native W press/release moved the owner's authority body **0.918 / 1.051 / 0.851 / 1.118 m** along its artificial lane. For every recorded movement frame, the other three actual bodies remained still and grounded. All four clients' applied poses and owned eye positions agreed with the server across **10 / 11 / 9 / 11** frames in those respective legs. This is normal game input, not sending coordinates or choosing a target body from a client.

Each ordinary client departure removed one actual native body, its old object handle became invalid, and all remaining clients pruned the replica and lobby row. Revisions advanced 1 through 8; server ended at zero actors and an empty lobby; all five real processes exited 0. An offline copy with a non-owner shifted by 0.1 m was rejected without sending different traffic.

The single observed wave finished in 5.341 s with at most five live roles and 424.23 MiB sampled summed engine RSS. The harness aborts above five roles, a 31-second wave deadline, 820 MiB sampled summed RSS, or below its reported local memory floor. RSS may double-count shared pages and is not a capacity or production performance result. Previous G92 single-process body and G38 admission results stay separate: none of these is a twenty-client or real match proof. No product, package, remote or map files were changed.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B godot-boot/g95/replay_four_owned.py \
  --godot /usr/local/bin/godot --report /tmp/g95-fresh-four-ownership.json
```

Use a fresh output path. The actual frame, input, socket, body and cleanup traces are in `G95-native-owned-bodies.json`; `G95-compact.json` is the review extract.
