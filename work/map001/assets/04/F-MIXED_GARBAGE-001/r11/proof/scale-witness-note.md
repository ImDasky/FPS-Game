# Full 100 mm rule | authoritative scale frame

Use `scale-witness/scale.jpg` for the complete scale photograph. The earlier perspective `visual/scale.jpg` retains some 10 mm increments and the original framing, but crops the end of the rule and is not the full measurement. This supplementary image is a new genuine overhead source render, not a crop or a fake ruler overlay. It uses the same native donor geometry, original sidewalk arrays and unchanged R1.1 translations.

All ten physical 10 mm cubes and all three original object bounding boxes were projected through the actual 0.55 m-wide orthographic camera. All 104 conservative box corners fit inside the 720 × 485 image, with a 2.5% frame margin. The full 100 mm rule projects to 130.9 px (13.1 px per 10 mm tick). See `scale-witness-metrics.json` and `scale-witness-ledger.json`. Reproduce with the R1 README environment variables and `blender -b -Y --python-exit-code 3 --python author/full_scale_witness.py -- render scale` from R1.1.

The held optical materials and integration status are unchanged.
