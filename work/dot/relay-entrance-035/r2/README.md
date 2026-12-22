# Relay 05 shoulder refinement · R2 (HOLD)

Baseline held R1 is unchanged. This probe reshapes only the central 61 mm along the seam (Z 1145–1206 mm). It reduces R1's dominant triangular face but still looks stepped in the opposing clay light. Do not adopt it, widen the cut, or author another variation without the physical reference described in [REFERENCE-NEXT](REFERENCE-NEXT.md) or an owner decision.

**Independent geometry:** 160,800 front/side/back witness probes; maximum measured difference outside the authorized band 0.000089 mm and zero on the rear. Volume removed changes from 10.905 to 10.493 cm³. All 31 base object signatures, 12 protected neighboring components, and the original stock slot remain intact.

**Independent reopened receiving check:** All 252 stock/R2 rays and first-hit results match; the center obstruction behaves as intended. Original Detail camera sees no edit behind the hardware. The new right reach view detects changed concrete depth on 11/28 witness rays, up to 7.123 mm. Those are geometry checks on a source-reconstructed Blender receiver; not archived binary parity, a cooked game, player movement, or visual acceptance.

Using the fixture from the [R1 instructions](../r1/README.md), run Blender 4.3.2 with automatic script execution disabled and pass `-P work/dot/relay-entrance-035/r1/r2_profile.py -- --out PATH_TO_NEW_R2.blend`. The script imports its pinned companion R1 code. Keep R1 and R2 as separate files and use the exact same stock camera, material settings and light poses for comparison. Review actual held renders with the paired source SHA records in `evidence/form-figure-sources.json`.
