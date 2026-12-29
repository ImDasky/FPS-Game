"""Conservative analytic support over every continuous phase, using norm convexity."""
from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1]
f=json.loads((r/'source/registered-recovery.json').read_text())
r0=math.hypot(.115,.05*.21)
r1=math.hypot(.525,.47*.44)
age=(r1-r0)/1.66
z0=math.hypot(.105,.21*.21)
z1=math.hypot(.415,.21*.44)
mins=[.83*age*age-.095-r0-(r1-r0)*age,-.21,-.19-.14-z1]
maxs=[.83+.095+r1,2.84-.06*min(f['packet_style_seed']),.14+max(z0,z1-.19)]
out={}
for height in (3.2,3.44):
 c=f['physical_box_proxy_center_m']; sizes=[2.18,height,1.52]
 neg=[(m-(x-w/2))*1000 for m,x,w in zip(mins,c,sizes)]
 pos=[(x+w/2-m)*1000 for m,x,w in zip(maxs,c,sizes)]
 out[str(height)]={'min_face_clearance_mm':neg,'max_face_clearance_mm':pos}
assert min(out['3.2']['max_face_clearance_mm']) < -50
assert min(out['3.44']['max_face_clearance_mm']+out['3.44']['min_face_clearance_mm'])>60
out.update(support_m=[mins,maxs],proof='Unit-ball axes transformed by triangular shear; projected extents are Euclidean norms. Convexity bounds each radius by the chord between endpoints. Maxima of centre drift and trigonometric excursions bound all continuous phases. Positive optical density persists arbitrarily near endpoint. Conservative source-only calculation, no framebuffer claim.')
(r/'evidence/continuous-plume-support.json').write_text(json.dumps(out,indent=2)+'\n')
