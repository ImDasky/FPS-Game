# G41: two-seat admission-to-actor handoff

**Detached support only.** Uses G38/G40's exact, read-only Godot lobby ledger
and the existing two-player Relay G08 session, G04 body, and authored G03
receiving scene. Does not modify the default scene, package, source branch,
score owner, player controller, or transport. This test creates no sockets
or clients; it uses a Godot `OfflineMultiplayerPeer` authority and explicit
fixture permission in a headless process.

## Interface and ownership

1. An owner admits/disconnects participants using the existing G38 ledger.
   The adapter reads that actual ledger and freezes one full two-seat
   `revision`, assigned team per ID, and the two existing markers. Team 1
   stays at `StartRight`; Team 2 stays at `StartLeft`, matching the
   established two-player Relay side policy. G08's sorted seat ordinal is
   a separate field and **cannot** be used as the team. Configure the
   real G08 session with the appropriate marker for each sorted ID.
2. Use one authoritative adapter per round. `present_accepted_peer` takes
   only an owning server's resolved peer ID and the frozen revision, not
   any client-provided team, world coordinates, claims, or authentication.
   No allocation occurs until both unique accepted peers are ready. The
   controller is instantiated passively only from the real G08 spawn
   callback, at the frozen transform. The adapter exposes immutable seat
   snapshots, actual actor signals, and peer-to-body lookup.
3. The owner observes a lobby release by calling `release_departure` after
   the ledger has actually released that ID. In `WAITING`, a changed revision
   prevents new actors; retiring it discards the staged ready list. In
   `ACTIVE`, G08 closes the whole two-player round and removes both bodies.
   A surviving lobby membership retains its side (not its old body). A
   fresh adapter/round after admission of a new peer uses the now-current
   roster. There is no live seat substitution.

## Observed

- Revisions 2 → 3 → 4 → 6: full first pair, one ordinary release, one fresh
  admission, and empty lobby at the end. The lower peer ID was Team 1 and
  occupied the right marker **despite numerical slot 0**. Team 2 occupied
  the left. Both actual Godot bodies grounded at the supplied marker within
  2 mm. Second pair used only the same two authored markers.
- Duplicated ready, refused peer, stale revision, swapped marker inputs and
  release without a confirmed lobby vacancy did not allocate another body.
  A changed roster while waiting could not transfer its old ready into an
  actor. Real G08 release emptied both prior bodies before the fresh round.
  The survivor remained on its accepted side, and only the newly accepted
  replacement got the vacated side. Total allocations/releases: 4/4 across
  two detached G08 sessions, never more than two actors at a time.
- Pin and compact report: `evidence/G41-two-seat-handoff.json`. Thirty-three
  native engine checks passed. Two offline copies of the observed report
  planted a left/right swap inferred from numeric slot and a departed ID
  reused as a replacement; the readback oracle rejected both. These are
  detector checks, not network traffic or failures in the unmodified host.

Replay with Godot 4.8 and Python 3.10+ from this detached directory:

```sh
python3 scripts/run_g41.py --report evidence/new-review.json
```

## Still required

Wire admission and authoritative READY to the reviewed default receiver;
pass accepted seat teams to scoring instead of assuming `TEAM_POLICY` aligns
with sorted peer IDs; exercise the unified actor/reservation lifecycle over
ordinary loopback; define timeout, session identity/grace and reconnect
semantics before choosing a durable reservation key. Any larger match needs
approved additional spawn sites and verified scale, not duplicated markers.
Formal gates, human/visual play, live peers and packaging remain outside
this fixture. Do not promote N04/N05 or claim integration.

