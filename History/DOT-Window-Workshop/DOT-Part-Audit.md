# Freight A · Window rebuild and part audit

**03.5 companion to DOT v6**  
**Status — Candidate for inspection. No art or engine approvals.**

Open Depot-Part-Review.html locally and start with the sill. Compare the full frame, the joint, the upper band and the two neutral-clay renders. Use the part browser to look up a Blender name or a shared finish. The archive includes the editable scene in a packed Blender project, original render plates, the audit and the code used to manufacture this candidate.

## 1. Why the previous review missed the frame

The previous study added an occupied room, individual panes and stops. Those changes made the whole opening look better from across the yard. Inspecting the saved objects revealed exactly what remained.

| Component | First detail pass compared with the original kit | Window rebuild |
|---|---|---|
| desk.Window.L, .R, .head, .base | Same geometry, transforms, UVs and Blue zinc shader | Replaced by separate liners, jamb sections, head, bottom member and interfaces |
| desk.Cast sill, desk.Drip, desk.Lintel | Original shapes with changed materials | Sloped cast sill with actual surface loss, underside drip recess, steel beam and folded cover |
| Bar caps, tee posts and rails | Added in the first pass. The window group used 302 noise-based and 60 simple shader assignments. | Shaped sections with per-profile unwrapped finishes, cut lengths, glazing compound and seal lines |
| Upper ribbon | All 164 prior upper-window objects matched the original kit | Four banks, each with nine columns of three panes, separate rails, uprights and a shallow rear pocket |
| Adjacent hardware | Hinge and grip detail in the cabinet could distract from unresolved trim | Meter, isolator, cast piers and brick retained as controls. Dispatch sign housing and finish revised. |

A component needs its own before view, an explicit construction decision and an installed view. Looking through the window and looking at the window frame are separate tests.

## 2. Manufacturing order for DOT

1. **E · Reference and intake.** Gather a straight elevation, a corner, a section through the glass seat, a sill underside, a maintenance repair and an installed view. Record source, rights, units, exposure and which observation each supports. Label uncertain dimensions as estimates. Keep the illustrated profile original.
2. **A · Protect the receiving asset.** Fix the existing rough opening, 2,200 × 1,400 mm clear field, 8 × 4 dispatch grid, blocker and approach cameras. Preserve masonry skins, panel transforms and doorway queries. This window remains closed to traversal.
3. **B · Make the parts used to make the window.** Author the steel table, stem, rear bearing, bedding section, putty slope, screw head halves, driver slot, oxide ring, washer, seal and cast edge separately. Record each local section as millimetre coordinates. Include an undamaged control. See stock.py.
4. **C · Install in section.** Build the receiver, then the uprights. Cut the rails to the adjacent faces. Seat the glazing, tool the perimeter compound, fit the cover and fasteners, slope the sill and cut the drainage openings behind the hoods. Check front, end, oblique and neutral views. Keep joint samples separate from broad material swatches.
5. **D · Register the surfaces.** Unwrap by length and cumulative distance around the section. Locate coating loss from edge distance, local exposure, fastener centers and drainage direction. Manufacture intact paint, earlier coating, exposed metal and oxide as distinct states. Break up repetition longitudinally. Author the cast aggregate, pitting and deposits independently. The color image uses sRGB. The data image stores roughness, metallic weight and bump height in linear R, G and B. The film tiles use the same data atlas for dust and waviness.
6. **F · Challenge individual claims.** Reopen the delivered file before measuring. Check a screw seat, its exposed sides and a drain cavity separately. The earlier test hit the trim over the two outside uprights. Moving the trim behind the flange and recentering the fasteners corrected that. The bottom cover also obscured the center of the lowest rail as designed. The final test samples both the overlap and the exposed rail above it.
7. **DOT · Review each receiving context.** Search for sibling parts on the opposite elevation, at other heights and on the second layout. Require a reason for each preserved surface. Keep a family on hold whenever a part, replacement, view, counterexample or independently reviewed decision is missing. Do not copy the teal color or the amount of corrosion to unrelated materials.

### Reference trail

The [Steel Window Association W20 overview](https://steel-window-association.co.uk/w20-windows/) informed the use of T-shaped glazing bars. The [US National Park Service steel window preservation brief](https://home.nps.gov/orgs/1739/upload/preservation-brief-13-steel-windows.pdf) informed the inspection of failed coatings, glazing compound and sill condition. These are visual and construction references. The profiles, dimensions, repair marker, wear fields and assembled models here are original art decisions. This is a game fixture with no structural or product certification.

## 3. What the scene audit found

The census covers 3,728 render-enabled meshes, curves and text objects in the revised layout A. It includes small fasteners, individual pieces of grit and secondary reflection helpers. It excludes cameras, lights as light objects, hidden cutters and collision objects. The fixture tracks 20 groups including structural backing.

- **1,495** current objects match the original kit by name and the measured shape, transform and finish fields. This includes the 12 protected masonry skins. **1,977** match the first detail pass, including the improved switch and meter groups.
- The previous window review would have missed four unchanged subframe parts even though the family had hundreds of new objects. The new window handoff enumerates 1,720 current objects and 513 old names absent from that scope.
- The count of identical objects is a search filter. It does not express unfinished area or visual quality. Repeated fasteners can inflate totals. A new name is an unknown correspondence. Noise and uniform materials can be appropriate for some parts.

| Priority | Remaining group | Concrete evidence and next task |
|---|---|---|
| 1 | Service opening | Freight L/R core, lip and boot have individual maps. Service uses blue on its cores and lips and guard on the boots. Resolve all six on the narrower opening. Compare both ends and the threshold before propagation. |
| 2 | Ground | 442 matches including 207 cement assignments, 175 iron ribs and 26 wet patches. Make one supported grate, actual depression, joint and worn stripe. Test the wet footprint after changing the grade. |
| 3 | Entry interior | 127 matching parts. Start with the tunnel wall section, column foot, crate corners and floor contact. Compare both bays with the brick hidden. |
| 4 | Services and barriers | 294 service and 38 barrier matches. Review downpipe ends, support brackets, base flanges, cap seams, tape and direction of contact damage. Avoid applying a global replacement to every Blue zinc user. |
| 5 | Roof, vents and lights | 105 roof, 24 vent and 22 fixture matches. Inspect coping ends, vent openings, exposed cable runs, bracket seating and the powered-off fixture. The new upper frame alone cannot establish roof quality. |
| 6 | Inside the revised groups | The dispatch room still uses simplified props. Some hardware has uniform finishes. Check from a moving camera for flat reflections, repeating film, readability, excessive corrosion and abrupt changes at distance. |

Some matching parts are intentional controls. The earlier entry and ground images in the viewer are explicitly labeled as context. Layout B has no new measurements in this pass.

## 4. Use the workshop

Open Freight-Window-A.blend in Blender 4.3.2. The scene is self-contained with packed images. Look in the five Window collections. The comparison viewer embeds compressed copies of twelve plates. Inspect the PNGs in plates for original resolution. The CSV lists current parts. Removed names and sibling differences are in records/audit.json.

Run from the extracted workshop folder with Python 3.11 or newer. Node is needed only for the local interaction test.

```sh
python -B audit.py
python -B test_audit.py
node check.cjs
python -B handoff.py lining --create service-review.json
```

**Evidence protocol.** The included draft-window.json is deliberately on HOLD. The draft groups office trim, the dispatch window and upper glass into one submission. Each current part needs an action, a basis and an evidence group. Unchanged parts can only be retained with a reason. Give every replaced name a list of successors or the single entry retired, plus a reason. Explain each sibling discrepancy in the lining packet. A clean machine check only makes the evidence ready for people to evaluate.

Each evidence group must specify its family, a review_note and a files object. Supply six distinct files with keys before, candidate, neutral, raking, installed and counterexample. Give each file a path relative to the packet and a sha256 content digest. One group can cover many same-family instances visible in its evidence. Keep the examples distinct across groups. Set the author and independent reviewer. Use READY_FOR_ART_REVIEW only when the packet is complete.

```sh
python -B handoff.py lining --check service-review.json
```

The preflight is a local companion. The v6 dispatcher, its release rules and the original scene are unchanged. The script checks structure and selected content. It cannot verify identity, inspect the evidence semantically or grant approval. A trusted coordinator must call the preflight before accepting a review packet.

### Reproduce and challenge the evidence

On a working copy, run the following to refresh measurements from the packed file. The scan rewrites candidate records. The audit compares them with the supplied snapshot. The archive includes frozen records for both source versions.

```sh
bash rescan.sh
python -B audit.py
```

For a rebuild from the first detail scene, install NumPy, SciPy and Pillow. Use a separate working directory. The source digest is pinned in build.py. The original Freight-Detail-A.blend is in Depot-Detail-Workshop.zip.

```sh
python -B coat.py
bash generate.sh /absolute/path/to/Freight-Detail-A.blend
bash rescan.sh
python -B audit.py --write
python -B publish.py
bash board.sh
```

The last two commands use ImageMagick 7. Rebuilding can change file digests. Preserve the original measurements, bind new evidence and generate new drafts before review. The viewer is pinned to the distributed census figures and stops if the total or original-match count changes.

### Limits of the result

- All 352 front-surface probes passed on the reopened assembly. They check the expected first surface and depth at sampled coordinates. They do not certify unseen mating faces, drainage function or free movement. The 1,056 doorway samples, 3,404 seam pairs, 12 brick skins and 34 collision-collection objects retain the measured controls.
- The audit compares local geometry arrays, selected modifiers, object transforms, slot assignments, UVs, selected shader properties, links and packed image content. It does not fully evaluate every possible procedural graph, driver, text attribute or modifier. A rename requires review.
- The new pane shader approximates the opposite shed analytically while retaining a modeled room behind the glass. The upper windows have a shallow back volume. Some grain remains. The render comparison uses fixed camera positions and exterior exposure with varying sample counts. Check the closed opening for misleading visibility in game.
- This is a high-resolution Blender study. The large atlas, individual hardware objects and detailed sill require a separate game representation, mip and movement checks, collision validation and target-platform profiling. No frame-rate or visual parity claim follows from these results.
