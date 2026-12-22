# G40 · Ordinary seat replacement

Detached N04-support evidence only. This uses the exact G39-reviewed G38 Godot source and two-seat fixture, with unchanged admission and team policy. It does not alter the playable Relay source, produce an export, or clear any planner gate.

```sh
python3 -B run_replacement.py --report /tmp/new-g40-replay.json
```

The localhost authority fills two seats. A third legitimate peer gets the explicit full response and closes without entering the roster. One of the admitted peers then leaves normally. The surviving peer receives the actual one-seat roster and observes its membership held stable for 1.2652 seconds while the other seat is vacant. A new headless client process, different Godot peer ID and own audited 127.0.0.1 UDP port joins only after that real vacancy. The original survivor and new client receive the same replacement roster, with unchanged survivor team and the departed/refused IDs absent. An offline copy of the evidence with the departed ID substituted for the replacement was rejected by the independent snapshot check; no invalid network input was sent.

The roster revisions were 2 → 3 → 4; teams 1+1 → 1+0 → 1+1. All five actual processes exited zero and authority emptied its ledger. Only four native roles ran at once, with 330.1 MiB summed-RSS observation, well below the additional G40 800 MiB/4-concurrent/50-second cap; there was no full-size wave. `G40-ordinary-seat-replacement.json` SHA-256 `67bc8cc6cef31dc32b10293c1bfb9112e95b5f54d90f46a0d4aed8e922bc9a39`.

Open: timeouts, same-account grace/rejoin semantics, occupied seats during a real respawn, integration with Relay/player authority, and formal N04 review. This ordinary vacancy test is not timed-out or reconnect evidence.
