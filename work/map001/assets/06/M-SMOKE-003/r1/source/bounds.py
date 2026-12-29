import json,math
from pathlib import Path
r=Path(__file__).resolve().parents[1];j=json.loads((r/'source/registration.json').read_text())
# Conservative support of all possible continuous phases/seed values, including shear.
mins=[.15-.12,.07-.037-math.hypot(.147,.33*.29),.055-.034-math.hypot(.155,.215*.29)]
maxs=[.15+.87+.29,.07+.29+.037+math.hypot(.147,.33*.29),.055+.31+.034+math.hypot(.155,.215*.29)]
c=j['proxy_center_local_m'];s=j['proxy_size_m']
neg=[m-(x-w/2) for m,x,w in zip(mins,c,s)];pos=[x+w/2-m for m,x,w in zip(maxs,c,s)]
assert min(neg+pos)>.06
out={'entire_continuous_support_box_local_m':[mins,maxs],'min_face_clearances_m':neg,'max_face_clearances_m':pos,'approx_absolute_distance_from_entry_plane_m':-(j['pivot_xyz_m'][2]+maxs[2]),'scope':'Bounding norm/max trigonometric amplitudes on each shear transformed unit sphere for every age. Not a rendered depth test.'}
(r/'evidence/analytic-support.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
