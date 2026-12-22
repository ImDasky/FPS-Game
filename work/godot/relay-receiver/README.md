# Relay: Godot local source pilot

This is the single receiving project for the Godot Relay pilot, rather than a collection of separate demos. It combines the original-derived graybox, first-person input, two authority-owned avatars, one capture result and one checkpoint reset. Godot 4.8 official and Python 3 on Linux are the runner baseline. Localhost only; no hosted play, combat, second round, AAA art approval, or 20-player claim.

From this directory:

```sh
python3 launcher/launch_relay.py --project game --mode verify --report /tmp/relay-source-verification.json
# For two local windows on a graphical Linux host:
python3 launcher/launch_relay.py --project game --mode play
```

The launcher stages 15 separately pinned runtime files to clean scratch. Verification runs the default game from project.godot in three native processes; a test-only input driver goes in the clean verify copy, never into the normal project. The Linux runner also checks the actual local UDP binds. Graphical play is a locally runnable review candidate, not verified display proof: the development runner could not create its graphical display sockets. Two native receipts show a single capture and checkpoint reset before terminal teardown; this does not prove a live rematch. No Linux export template was installed.

The optional transferred Relay façade remains separate from collision, the G03 graybox, and this gameplay build. See the branch's Dot-owned queue for remaining evidence and approval gates.
