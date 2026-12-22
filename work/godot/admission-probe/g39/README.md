# G39 · Independent bounded Godot admission replay

Run **only when the earlier producer wave is finished**. In a fresh private copy of the pinned G38 sender/receiver source (runner SHA-256 `f3cc22488c75b5eed192b7d820dc9305faaa42c19aeff61cc9cdbdf81bbcfd69`):

```sh
python3 -B PATH_TO_G38/run_admission.py --arm both --report /tmp/g39-private-new.json
python3 -B check_records.py /tmp/g39-private-new.json
```

The runner starts the 4-process permissive control first and shuts it down. It then stages no more than 22 total headless processes, explicitly bound to individual IPv4 loopback sockets, with ordinary Godot/ENet join and leave. Gates: >=4800 MiB available before full arm, conservative warm RSS projection, sampled summed RSS <=3200 MiB / system floor >=1536 MiB, and 85 seconds per arm excluding bounded cleanup. These are workspace run guards and sampled observations, not OS-level guarantees or a target-client performance benchmark.

G39 independently reconstructed membership and combined event order, rather than accepting a summary banner: two actual contenders each arrived at 19, both requests were recorded before a single physics-tick arbitration, one seat granted while the other received the explicit full message; all 20 admitted clients received the exact 10/10 roster. The denial did not create a ghost and did not change membership on departure. Two ordinary leaves preserved all other owners and moved 10+10 → 10+9 → 9+9. Final transport/roster is clean and empty. The small native control admits three under a permissive cap when a two-seat rule is expected; the verifier also rejects offline changed scheduler frame, duplicate pending ID and a ghost entry.

Review the compact `../evidence/g39-independent-audit.json` and its exact corresponding native raw record. Local **lobby admission fixture only**. No live Relay map gameplay, 10v10 match, external networking, visual artifact, fairness, platform performance, rejoin or planner acceptance.
