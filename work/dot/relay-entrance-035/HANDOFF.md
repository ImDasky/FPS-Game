# Relay 05 entrance junction • 03.5

**Decision: HOLD. Baseline confirmed; no candidate integrated.**
Pinned source and rollback: `be942a2dde57232413cd92770fc3d3f1032d11c0`. Work stays on `work/relay-entrance-035`; main, the original scene, stock, and approval records are unchanged.

> Engine decision, Dec 22: **Godot 4**, not Unreal. Follow [the Godot task queue](GODOT-QUEUE.md) and [updated pilot track](PILOT-TRACK.md) for live work. Unreal-specific evidence and gates mentioned below are historical and not actionable. The Relay visual HOLD remains.

## Main is read-only until Ben approves

All six lanes work in isolated scratch or local worktrees. The integrator records reviewable progress only on `work/relay-entrance-035`. Do not push, merge, or apply anything to `main` unless Ben has personally verified the proposed changes and explicitly approved integrating that revision. A passing test or a review by another worker is not permission.

## First checkpoint
- Receiver: the concrete panel beside the two-button control box, between the ribbed door jamb and first barred window. Initial candidate scope: one short edge at the existing 6 mm panel joint; keep control hardware, opening, route and surrounding scene fixed.
- Use [Relay Entry](../../../Range/contact/plates/relay-Entry.png) for the approach, [the original brick](../../../DOT-FPS-Production-v7/examples/relief-main.png) for physical quality, and [the placement proof](../../../Range/contact/proof.json) as the regression baseline. Relay Edge is the screen test, not this wall.
- Archived placement proof: both offset placements blocked 0/84 rays; intentional central failure blocked 56/84. These are saved Blender ray checks, not a player capsule, gameplay validation, or an independently rerun result.
- Exact receiver: `Range/contact/Relay.blend`, LFS object `743011fcb08f5f1fdfa29b46cb4f8208c77b4e48cd01fdf02faa5f79de92e526`, 157392147 bytes. The pointer is verified; live scene checkout and candidate replay are pending. A source-derived diagnostic, if used, does not replace the exact receiving scene.

## Integration gate
Keep reference, form, material, capture, QA and integration separate. Capture untouched and candidate from the same near player view, then compare textureless clay with reversed/raking light and a deliberately flat failure. Verify the wall join and retained hardware in section; repeat placement and visibility guards on the exact receiving scene. Test the finish separately from form. Do not multiply variants or promote the HOLD automatically. No cooked, gameplay, performance, or visual approval is implied by this record.
