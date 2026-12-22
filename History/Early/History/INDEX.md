# Original delivery archive

All 26 saved deliverables from this project can be restored under their original filenames. The current Project/ folder is already the complete unpacked v3 release. History subfolders contain only the older files that differ, so use the restore command if you need a full earlier release. The standalone viewers are ready to open.

## Optional exact recovery

Run these commands at the top of the extracted handoff. Use Python 3.11 or later. The checker needs only the standard library. The first command writes nothing. The other two examples each create a new directory and refuse to overwrite an existing one.

```sh
python restore.py
python restore.py --output ../Saved-26
python restore.py --output ../Brick-only --only DOT-Brick-Relief-031.zip Brick-Comparison.html
```

Restoring the entire original set takes about 727 MB of additional disk space. To open the standalone brick project, extract its restored ZIP and use plates/relief-patch.blend with the other files in that extracted package. The integrated v3 folder includes the master field, model, GLB and diagnostic evidence.

## Saved files

| Original file | Size in bytes | Exact content available at |
|---|---:|---|
| Brick-Comparison.html | 28,366,480 | [Viewers/Brick-Comparison.html](../Viewers/Brick-Comparison.html) |
| Brick-Relief.png | 2,581,040 | [Project/examples/relief-main.png](../Project/examples/relief-main.png) |
| DOT-Brick-Relief-031.zip | 213,851,906 | Recreate with restore.py • 33 files |
| DOT-Brick-Workflow-031.md | 15,025 | [History/Originals/DOT-Brick-Workflow-031.md](../History/Originals/DOT-Brick-Workflow-031.md) |
| DOT-FPS-Production-v2.zip | 133,982,479 | Recreate with restore.py • 182 files |
| DOT-FPS-Production-v3.zip | 242,834,272 | [Project/](../Project/README.md) • complete tree, 258 files |
| DOT-Primitives-02.zip | 7,660,991 | Recreate with restore.py • 58 files |
| DOT-Procedural-Tools-03.zip | 3,599,378 | Recreate with restore.py • 49 files |
| DOT-Reference-01.zip | 45,699 | Recreate with restore.py • 8 files |
| DOT-Surface-Review.html | 30,262,886 | [Viewers/DOT-Surface-Review.html](../Viewers/DOT-Surface-Review.html) |
| Depot-Relief.glb | 27,025,276 | [Project/examples/Depot-Relief.glb](../Project/examples/Depot-Relief.glb) |
| FPS-Depot-03.png | 2,721,111 | [History/DOT-Procedural-Tools-03/example/Depot-03.png](../History/DOT-Procedural-Tools-03/example/Depot-03.png) |
| FPS-Pilot.json | 37,996 | [History/Originals/FPS-Pilot.json](../History/Originals/FPS-Pilot.json) |
| FPS-Primitive-Fields.png | 434,532 | [Project/primitives/bench/Field-study.png](../Project/primitives/bench/Field-study.png) |
| FPS-Primitives-02.md | 60,595 | [History/Originals/FPS-Primitives-02.md](../History/Originals/FPS-Primitives-02.md) |
| FPS-Procedural-Tools-03.md | 62,855 | [History/Originals/FPS-Procedural-Tools-03.md](../History/Originals/FPS-Procedural-Tools-03.md) |
| FPS-Production-Research.md | 31,872 | [History/Originals/FPS-Production-Research.md](../History/Originals/FPS-Production-Research.md) |
| FPS-Reference-01.md | 59,313 | [History/Originals/FPS-Reference-01.md](../History/Originals/FPS-Reference-01.md) |
| FPS-Source-Asset-Workshop.md | 14,355 | [History/Originals/FPS-Source-Asset-Workshop.md](../History/Originals/FPS-Source-Asset-Workshop.md) |
| Material-Response-032.md | 85,669 | [Project/Material-Response-032.md](../Project/Material-Response-032.md) |
| Original-Clay.png | 1,526,270 | [Project/examples/old-clay.png](../Project/examples/old-clay.png) |
| Physical-Surfaces-031.md | 43,336 | [History/Originals/Physical-Surfaces-031.md](../History/Originals/Physical-Surfaces-031.md) |
| Response-Lab-032.html | 24,368,486 | [Viewers/Response-Lab-032.html](../Viewers/Response-Lab-032.html) |
| Response-Study-032.png | 1,866,101 | [Viewers/Response-Study-032.png](../Viewers/Response-Study-032.png) |
| Revised-Clay.png | 1,800,587 | [Project/examples/relief-clay.png](../Project/examples/relief-clay.png) |
| Surface-Studies.png | 3,194,513 | [Project/studies/Surfaces.png](../Project/studies/Surfaces.png) |

## How exact recovery works

- Originals.json lists each original filename, length, SHA-256 digest and location or sequence of pieces. Members.json maps all 588 ZIP member records to their unpacked files with checksums.
- Shared payloads such as Blender files are stored once where possible. ZipData.bin preserves ZIP headers, directory records and original compressed streams. A pair of numbers in an archive recipe means byte offset and length in that file. A string refers to an exact file from this handoff.
- The restore tool joins those bytes and checks each result against the original digest. It does not need a particular compression implementation, network access or an account. Preserve the whole extraction, including the original Project tree, if you want exact recovery after future edits.
- The ZIP contains the project deliverables and the new handoff material. Temporary caches, intermediate experiments outside those deliveries, unrelated saved files, credentials and copies of third-party reference websites are outside its scope.
