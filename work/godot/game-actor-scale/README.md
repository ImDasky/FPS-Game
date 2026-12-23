# G92 — real Relay actors on a synthetic floor

This is one detached Godot headless process. Its staged inputs are the exact G63 Relay prefab, controller and stateless checkpoint helper plus three fixture files. No game map or authored spawn marker enters the fixture, no ENet or other networking is started, and the engine process opened no sampled socket handle. It is a small bridge from previously verified detached lobby membership to basic actor lifecycle, not product acceptance.

Four successive cohorts (2, 4, 8, then 20) execute the actual player controller on a single synthetic collision floor for 96 grounded physics callbacks each. All bodies walk bounded short paths. The actual checkpoint helper returns them to their synthetic feet positions with zero observed error after settling. Each gets a new monotonically tagged **fixture** generation, not a production network epoch. All 34 genuine actor object handles die after their cohort; 68 fixture generation tags were observed through spawn and checkpoint. A genuine extra untracked prefab was planted after the last accepted cohort, the inventory detector rejected it, and it too was freed. Final native counts: zero tracked, zero physical, no leaked handle. One PID, exit 0, observed wall 8.186 s.

| Actors | Active frames | Median fixture controller loop | Empirical p95 | Max active-slice RSS, entire process |
| --- | ---: | ---: | ---: | ---: |
| 2 | 96 | 86 µs | 251 µs | 84.14 MiB |
| 4 | 96 | 120 µs | 927 µs | 84.18 MiB |
| 8 | 96 | 181 µs | 995 µs | 84.29 MiB |
| 20 | 96 | 375 µs | 1,313 µs | 84.28 MiB |

100 passive Linux RSS samples, 84.56 MiB overall sampled peak. One 20.597 ms loop was observed in the eight-actor slice. These timings include fixture dispatch and native calls; they do not measure complete engine workload, rendering, networking, server bottlenecks or production tick guarantees. These are sequential phases in one process, so memory includes reused allocation/caches and cannot be taken as a per-actor footprint. None of this establishes approved spawn points, 20 connections, gameplay or scale performance.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B godot-boot/g92/verify_synthetic_body_grid.py \
  --godot /usr/local/bin/godot --report /tmp/g92-fresh-body-run.json
```

Use a fresh report path with the existing pinned editor. The one bounded run has a 19-second wall cap, 600 native fixture-frame cap and sampled 600 MiB RSS cap. Raw evidence `G92-native-synthetic-body-count.json` preserves all native events and timed OS reads. `G92-compact.json` is a review extract. No game, package or repository was altered.
