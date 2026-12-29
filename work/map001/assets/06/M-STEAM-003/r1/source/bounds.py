from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1];j=json.loads((r/'source/registration.json').read_text())
# Y at age<=.2 has small radii and bounded monotone descent. Conservative piecewise support bounds.
bounds=[];global_lo=[1e9]*3;global_hi=[-1e9]*3
for i in range(100):
 a=i/100;b=(i+1)/100
 rx=.022+.081*b;ry=.016+.027*b;rz=.018+.043*b
 yr=math.hypot(ry,.11*rx);zr=math.hypot(rz,.27*rx)
 lo=[.015+.34*a-rx,-.020-.095*math.sin(math.pi*b/2)+.045*a*a-yr,.042*a-.037-zr]
 hi=[.015+.34*b+rx,-.020-.095*math.sin(math.pi*a/2)+.045*b*b+yr,.042*b+.037+zr]
 global_lo=[min(o,v) for o,v in zip(global_lo,lo)];global_hi=[max(o,v) for o,v in zip(global_hi,hi)]
c=j['proxy_center_local_m'];s=j['proxy_size_m'];neg=[x-(p-w/2) for x,p,w in zip(global_lo,c,s)];pos=[p+w/2-x for x,p,w in zip(global_hi,c,s)]
assert min(neg+pos)>.025
assert global_hi[1]+j['placement_pivot_world_xyz_m'][1]<3.0
(r/'evidence/continuous-support.json').write_text(json.dumps({'continuous_interval_bounds_local_m':[global_lo,global_hi],'clearance_from_proxy_faces_m':[neg,pos],'uppermost_world_m':global_hi[1]+j['placement_pivot_world_xyz_m'][1],'method':'100 adjacent covering full [0,1] intervals; conservative shear ellipsoid norm and monotonic centre term interval bounds. Entire analytic volume below original y=3.0 ceiling.'},indent=2)+'\n')
