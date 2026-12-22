# Rebuild the masonry control

The original 58 IDs and 12 chip records come from the shared opening in the tools example. The generator imports the shared chip primitive. Read the parent README before running. Use this folder as the working directory. Choose an unused output directory, or work in a fresh copy.

```sh
python skin.py relief
python diagnose.py relief > geometry-report.json
python transfer.py relief transfer
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- relief 1440 48 plates save main clay clay-right grazing clay-raking
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- old 1440 48 plates main clay
blender -b --factory-startup -t 8 --python-exit-code 1 -P views.py -- transfer 1440 48 plates main
```

The first Blender command creates the full packed relief study. The second renders the earlier boxes as a deliberate failure. The third verifies counts, maps and scale after reopening the GLB. The original master and reduced face are single-sided. A view from behind, an exposed reveal or a broken corner requires new geometry. This front cannot certify any of those cases.

The prebuilt GLB, source height grid, diagnostic report and captures are in the examples directory. The older brick chapter is preserved in documentation. Its file layout came from the previous kit. The current meshes, images and instructions above take precedence.
