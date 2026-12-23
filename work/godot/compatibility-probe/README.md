# G57 · Detached ordinary version/map compatibility proof

This is a headless Godot source fixture, not a replacement game. It uses two synthetic version/map strings, normal 127.0.0.1 ENet calls only, and five G44 source assets copied without changing their bytes or the existing Relay receiver/release. This is compatibility messaging and ordering, not authentication, authorization, replay/hardening, a public protocol, or a formal v7 approval.

Run from the original workspace with Linux and Python 3.11+:

    python3 -B godot-boot/g57/run_compatibility.py --receiver godot-player-live-seats --report /tmp/unique-g57.json

- Real client advertising relay-fixture-v0 (correct map) heard “Build mismatch. Use the Relay v1 test build.” The separate real client advertising the wrong map (current version) heard “Map mismatch. Use Relay test map A.” Both acknowledged their actual answers. Neither issued Ready, joined a lobby roster, nor produced a body.
- Both real compatible clients first received and acknowledged Ready availability while the authority had zero lobby seats and bodies. The first ordinary Ready created one seat with no body, then the second made two actual G44 CharacterBody3D instances at the two unchanged receiving markers. Both clients observed the same active 1+1 roster, then ordinary departures cleared all seats/actors and all five processes exited zero. At most three processes were ever live.
- The separate offline planted trace incorrectly claimed a rejected peer changed the lobby; the oracle rejected that record. Nothing invalid was put on the wire.

Privacy/scope: all five actual UDP binds were independently audited loopback. Scripted role inputs only, no human/graphical play, packaged parity, full match/scale or official acceptance. A future reviewed integration must decide the actual production build and level identifiers and clear the same authority prerequisites; the detached synthetic labels are not shipping IDs.

Raw evidence: G57-native-compatibility.json, SHA-256 cdb9f2154b4833f83f18816cd8b800cdab1a78aa17ed1077bc8a62b99eb3ab38.
