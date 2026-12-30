import numpy as np,math,json
from pathlib import Path
r=Path(__file__).resolve().parents[1];j=json.loads((r/'source/registration.json').read_text())
lo=[1e9]*3;hi=[-1e9]*3
for i in range(100):
 a=i/100;b=(i+1)/100
 rx=.24+.43*b;ry=math.hypot(.11+.29*b,.19*rx);rz=math.hypot(.15+.37*b,.27*rx)
 q0=[.16+3.95*a-rx,.12+.90*a-.20*b*b-.08-ry,-.13*b-.19-rz]
 q1=[.16+3.95*b+rx,.12+.90*b-.20*a*a+.08+ry,-.13*a+.19+rz]
 lo=[min(x,v) for x,v in zip(lo,q0)];hi=[max(x,v) for x,v in zip(hi,q1)]
c=j['proxy_center_local_xyz_m'];s=j['proxy_dimensions_m'];neg=[x-(p-w/2) for x,p,w in zip(lo,c,s)];pos=[p+w/2-x for x,p,w in zip(hi,c,s)]
assert min(neg+pos)>.05,(lo,hi,neg,pos)
(r/'evidence/continuous-support.json').write_text(json.dumps({'full_continuous_phase_intervals':100,'conservative_shape_bounds_m':[lo,hi],'full_proxy_face_clearance_m':[neg,pos],'basis':'Conservative norm-projected ellipsoid radii, bounded oscillatory centre terms over covering phase intervals; no endpoint gaps or sampled-only assertion.'},indent=2)+'\n')
