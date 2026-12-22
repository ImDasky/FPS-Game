# G31 · Same Relay receiver, route cues concealed

**Ready for supervised review, not for F01 acceptance.** This tool targets the exact `97372bca362328a010de239895db37ef713ea768` receiver. It does not change any of the 15 runtime files, the default scene, or the gameplay objective. The default launcher and driver bytes are pinned too. There is no new map, geometry, art, blocker, objective logic, network command or player-facing toggle.

## Check and use

```sh
# No display or human input: two full loopback proof rounds.
python3 -B run_f01_control.py --receiver /path/to/relay-receiver \
  --output /path/to/new-private-check

# On an authorized graphical Linux host only. Use a fresh output per arm.
python3 -B run_f01_control.py --receiver /path/to/relay-receiver \
  --mode review --arm concealed --output /path/to/private-review-B
```

The default G25 receiver launches in all cases. The supervisor wrapper stages a disposable copy and adds only a private presentation autoload. In graphical `review` mode it does not include the scripted input driver. The authoritative process never receives the supervisor control path. Investigators should give the player the usual controls and the neutral task prompt, not the terminal or condition label. The output retains separate authority and client logs.

In the private trial directory the file `<output>/<arm>/supervisor/conceal-cues` exists for concealed, is absent for guided. The supervisor can create/remove **that file only** during a technical check or relaunch a fresh run for the other review condition. This changes the visibility of exactly four already-authored EndCenter floor-corner meshes (none has collision), and replaces only `Reach the marked zone beyond the doors.` with `Find and hold the objective.` on the neutral HUD. Existing camera, HUD chrome/team/score, geometry, body controls, destination, later status text, and scores are retained. Wait for the corresponding private `G31_CUES` record on both clients before inviting the reviewer. The normal project needs no override or supervisor flag.

## Native proof

- In a fresh guided match and fresh concealed match, actual G25 headless authority and two client processes bound only to audited IPv4 loopback addresses. Both rounds followed the same pinned default scene. Native synthetic movement walked the original left lane, held the same zone for 60 ticks, yielded one 0–1 capture with two exact peer receipts and the same checkpoint/terminal behavior.
- The concealed run performed guided → concealed → guided → concealed on both clients before moving. Every switch kept the four cue instance IDs, active camera instance/pose/projection, goal identity and authoritative objective frame identical within its process. The only changed presentation fields were the four flags and one line, and they restored correctly.
- The protected hashes on **23 collision shapes** and **93 mesh placements/AABBs** match across both trials and clients. The zone is still centered at (0, 0, −3.1). The result file pins all runtime hashes and includes the exact pre/post snapshots. Headless capture timestamps may vary between real sockets; the hold count and scores match.

Use `evidence/run-01/result.json` and six raw Godot logs. This is a viable **presentation-only negative**: it stays mechanically winnable, unlike the separate G23/G22 wall. No image was rendered for this check, and no person judged whether it is genuinely harder to find the objective. The G27 matched in-game human trial still has to establish that difference; if a reviewer navigates both conditions equally well, do not mark the readability control passed.
