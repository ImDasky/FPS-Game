# G38 · Twenty-seat Godot admission prototype

**Supporting evidence only.** The actual v7 Godot profile on the private review branch reports `dispatch:false` for both N03 and N05. Only F01/F02 are ready at the unapproved state. This isolated fixture does not alter the two-player Relay release, admit a formal checklist gate, or claim a playable 10v10.

## Method

- The headless Godot server and each independent client bind an explicit, distinct IPv4 loopback UDP port. The test audits every actual Linux process's sockets before releasing ordinary Godot ready traffic. There is no remote-host option, malformed packet, external service or attack workflow.
- The detached model stores at most 20 admitted peer IDs. It chooses the smaller team; ties choose Team 1. This membership is independent of the number of ENet transport handshakes. The authority permits one extra transport connection only so the candidate can receive a clear application-level full response instead of timing out.
- At the tested final-seat boundary the fixture collects two real pending ready requests, then runs the same synchronous admission method for both in the same physics callback. This is an explicit test scheduling barrier, **not** a requirement for a real server to wait for two applicants. The ledger doesn't wait between checking capacity and writing admission. Each normal client receives the actual decision and acknowledges it; each admitted native client also observes the authoritative full roster.
- A separate four-process planted control allows three admissions where the oracle expects two. Both normal boundary contenders get through; the same oracle rejects this specifically for failing to produce one accepted and one rejected result. No oversized production settings or attack traffic involved.

## Reproduce

Linux x86_64, Python 3.10+ and exact Godot `4.8.stable.official.6b1d9928d`:

```sh
python3 -B run_admission.py --arm both --report /tmp/new-g38-replay.json
```

Use a new report path and do not run two 22-process candidate arms concurrently. The runner first performs the small control, then warms one authority plus two clients before any full-size fill. It stages up to four clients at a time, enforces a warm-stage conservative RSS projection, a 3,200 MiB summed engine RSS ceiling, a 1,536 MiB minimum reported available-memory floor, at most 22 engine processes, a maximum of one worker-pool thread per native process, 25 FPS cap, and an 85-second deadline per arm. These are local tester protections, **not** a performance result. The budget deliberately aborts the test rather than replacing missing processes with fixtures or growing the budget.

## Authored evidence

The full native trace is `G38-native-source-admission.json`, SHA-256 `18204a37d6ea2cd3e36b0574403d4e19965ef4c1ebce1fdebe1cdb57a802e517`. The compact evidence preserves process/peer IDs and bindings, authority attempt and decision traces, the refusal, matched full-roster receipts, team departures, detector control and cleanup.

- 19 existing players reached `10+9`; the next two live clients were both pending in physics callback 753. One accepted; the other got and acknowledged **“Match full. 20 of 20 seats are occupied.”** No published roster contained the rejected ID. Closing that client's normal transport changed no seat.
- All 20 accepted clients received the exact same `10+10` roster. An ordinary Team 2 departure led to `10+9`, then an ordinary departure from the larger Team 1 led to `9+9`. Remaining participants were not switched or reallocated. This is lobby membership only; there was no live round, respawn, team equity test or gameplay simulation.
- 22 simultaneous Godot processes reached approximately 1,815.9 MiB conservative summed RSS within the local budget; all processes exited 0 and the authority saw an empty lobby in 16.68 seconds. No CPU/GPU, bandwidth, WAN, performance, packaged play or human conclusion follows.

**Next integration question:** after the authority/map/export path is formally ready, what constitutes a reserved seat between lobby acceptance and actor spawn, and when does it release across reconnect/timeout? Keep the application-level capacity decision separate from the two-seat Relay scene/respawn logic. Next review is independent native replay. Dot alone integrates; no writes to shared code or any remote branch are part of this fixture.
