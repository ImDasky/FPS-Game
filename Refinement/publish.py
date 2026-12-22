"""Build a review that opens directly from disk. No network or local server required."""
import json,csv,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
data=json.loads((P/'records/summary.json').read_text())
criteria=json.loads((P.parent/'DOT-FPS-Production-v7/remediation/criteria.json').read_text())
rows=list(csv.reader((P/'Parts.csv').open()))[1:]
frames=[
('load','Case F04','interior','Read the grain across each joint. Look at the fold over the corners and the clearance under the handle.'),
('interior','Freight 03','interior lights','Compare the pale fluorescent guards with the warm wired glass. Watch the boundary between the upper case and the room behind it.'),
('in04','Service 04','interior lining lights','The narrow bay uses a service chest and drawers. Check the runner faces and the opening beside the load.'),
('out04','Leaving service','lining interior reflection','Look past the rear plates, the fasteners on the return and the ceiling fittings toward bay 07.'),
('reverse','Across the yard','reflection context ground','Follow the wet lane to the crossing gantry. The far buildings now appear on direct and reflected rays.'),
('yard','Depot elevation','masonry context signs structure','The brick is the control. Compare the roofline, the service and freight openings and the small fittings at ground level.'),
('service','Threshold','lining structure concrete','Check receiver details at the opening and the base where painted steel meets the yard.'),
('post','Impact and drainage','barriers services structure ground','Post 02 has a deep strike. Compare the scuff position with the curved wall and the opening of the adjacent outlet.'),
('apron','Approach','ground barriers','Check the aggregate near the post against the quieter centre of the slab. The clipped pools are retained from the contact study.'),
('switch','Isolator','switch concrete','Follow the clasp and field seal to the edge of the cabinet. Look for rubbing on the grip and the formed edge of the pier.'),
('meter','Meter','meter concrete','Inspect the gauge visor, service wire, lock ring and the shadows under the louver returns.'),
('grille','Intake screen','vents masonry','Inspect the mesh on top of the folded vanes and the attachment of both lift handles.'),
('office','Dispatch','window room office_trim','Compare transmitted room detail and reflected shapes, then check where the sill brackets seat.'),
('lateral','Dispatch at an angle','window reflection room','Look at the blind cord, the console and the shelving through the reflections from the yard.'),
('corner','Frame and sill','window office_trim','Retained screw seating, corner profile and drain edge. Compare the exposed metal around the original fasteners.'),
('street','Side sheds','context services','Inspect the shutter lights, handle profiles and changing panel finishes on the cabinet row.'),
('steel','Service fascia','signs lights services','Follow the service sign cleats, end fittings and downpipe to the brick return.'),
('fixture','Entry light','lights signs','Compare lens contrast against the surrounding steel. Use the separate power check to see the same lamp switched off.'),
('ribbon','Clerestory','upper_glass roof','Follow the diagonal bracing and overhead feed behind the high panes. Check the gap under the eaves.'),
('roof','Roofline','roof upper_glass','Inspect the high window rhythm and the profiles of the three flue terminals.'),
('plant','Roof plant','roof context','Compare the folded pans, capped flues and pipe entries behind the overhead wires.'),
('fan','Extractors','roof','Inspect blade pitch beneath the concentric guards and the position of the cowl fixings.'),
('load-clay','Case in clay','interior','Neutral material isolates the strap loops, edge plates, bolts and hand grip.'),
('post-clay','Post in clay','barriers services','Check the cap, bead and the bore of the spout without the paint.'),
('plant-clay','Plant in clay','roof','Compare the fan guards and ventilation gaps without the sheet finishes.')]
assert set(' '.join(i[2] for i in frames).replace('office_trim','office_trim').split())=={k.replace(' ','_') for k in criteria}
payload=dict(data=data,views=frames,criteria=criteria,rows=[r[:4] for r in rows])
(P/'Review.html').write_text((P/'template.html').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
