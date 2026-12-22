# Freight A · Ground trial

[Compare full-scene renders](Review.html). Approach and stripe show matched cameras and settings in the original depot. The plan view uses the reopened mesh coordinates. Left is the original quad footprint and right shows the clipped footprint over it. Each grid cell is 10 mm. The comparison includes both a material change and a geometry change.

The original grid selected every cell with a wet corner. The trial uses the saved Blender triangle diagonals, clips each triangle by interpolated water depth and basin mask, and welds shared intersections. It retains the six authored levels. It joins adjacent wet edges at equal levels and covers a four-way crossing only when all four corners are wet. A dark, reflective joint material approximates deeper water. Mineral fragments are positioned by ray casts against the evaluated slabs in columns 3–4 and rows 1–3. This is a static visual study.

Across all panels, 2.6782 m² of original projected water became 2.4836 m² on the slabs plus 0.0282 m² over joints. Much of the trim was buried. The measured area is different from visible pixel coverage. See [per-panel data](records/installed.json) and [saved geometry probes](records/verified.json). The scene keeps the old water hidden. There is no approved collision or frame-time result.

## Reproduce in a working copy

Run from the project root. The first command creates the candidate from v7 and replaces the trial file and its four full-scene renders. The next two can be used alone to recheck the existing trial. They write only trial records. Use Blender 4.3.2.

```sh
BLENDER=.tools/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b -t 8 --factory-startup --disable-autoexec Freight-Repaired-A.blend --python-exit-code 1 -P Forecourt/integrate.py
"$BLENDER" -b -t 8 --factory-startup --disable-autoexec Forecourt/Freight-A-Contact.blend --python-exit-code 1 -P Forecourt/verify.py -P DOT-FPS-Production-v7/remediation/measured.py -- "$PWD/Forecourt/records/full"
.venv/bin/python -B Forecourt/check_installed.py
.venv/bin/python -B Forecourt/map.py
```

Ground.py (lowercase filename) and studio.py are the earlier isolated fixture built from the recovered terrain and material source. Its test lighting and provisional joints differ from the installed trial. The final scene uses integrate.py, contact.py, detail.py and terrain.py with v7 packed materials. The original v7 planner remains pinned to its own source.
