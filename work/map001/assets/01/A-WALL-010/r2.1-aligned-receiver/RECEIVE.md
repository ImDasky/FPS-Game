# Fenwick R2.1 actual receiving correction
No changes to R2 authored mesh/collision prefab or texture bytes. The original Ridgemere wall uses local z=0..+0.25,
whereas Fenwick uses z=-0.25..0. Move prior left example -0.25m along its local normal so both complete 250mm
thicknesses coincide at x=0. The distinct brick and plaster material transition is deliberate.
Earlier seam rays were real but only tested hit presence, not full volume. This adds 120 full depth stations and
60 same-position wrong-placement negative controls. Original R2 private source libfile_65c975c28d7081918367ecc1df6be7f9.
Install the new diagnostic fixture/test in the same actual R2 host; no map/layout/gameplay edit.
