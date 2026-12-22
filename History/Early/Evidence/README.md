# Verification record

The v3 tree in Project/ is the saved release. The reports here were generated again from those files for this handoff. Test timing and temporary directory names may differ on another run. The tests use Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0 in the packaging environment. See Project/requirements.txt for supported minimums. The render instructions reference Blender 4.3.2.

| Report | Command from Project/ | What passed |
|---|---|---|
| Test-suites.txt | python -B verify.py | 12 references, 18 primitives, 20 tools, 53 integration tests. All 103 passed. |
| Pilot-status.txt | python -B dot.py | 206 planned, 0 accepted and 36 open questions |
| All-status.txt | python -B dot.py all | 454 planned, 0 accepted and 84 open questions |
| Project/plans/Initial-Queue.json | python -B dot.py --json | The output matched the saved file byte for byte |
| Example-water-packet.txt | python -B dot.py brick --inspect brick.r_water | Existing definitions and expected evidence |
| Viewer-check.txt | python -B response/validate_view.py ../Viewers/Response-Lab-032.html | 16 embedded images match source plates and controls match the markup |
| Frame-check.json | python -B response/lab/check.py | Active state comparisons, material checks and mip diagnostics |
| Response-probes.json | python -B response/lab/probes.py | Synthetic angle fit and two filter comparisons reproduced |
| Quality.txt | python -B quality.py | Diagnostics for the physical controls |
| Geometry-check.txt | python -B recheck.py | Decoded GLB positions compared to the saved high-resolution master |

The 03.2 viewer check inspects the HTML structure and embedded image bytes. This packaging run did not interact with a browser, rerender the Blender scenes, validate a cooked game or run a multiplayer match. A passing test count does not establish visual approval.

**Package integrity.** Run python restore.py from the handoff root. It verifies the outer manifest, every member of the saved releases and the byte streams of the original 26 files. The top-level SHA256SUMS covers every payload file except itself. Project/SHA256SUMS remains the untouched v3 manifest. Checksums detect changes. They cannot establish trust in a third-party copy.
