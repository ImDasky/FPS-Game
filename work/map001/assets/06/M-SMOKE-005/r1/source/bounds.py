from pathlib import Path
import math,json
r=Path(__file__).resolve().parents[1];j=json.loads((r/'source/registration.json').read_text())
lo=[1e9]*3;hi=[-1e9]*3
for i in range(100):
 a=i/100;b=(i+1)/100
 rz=.045+.16*b;rx=math.hypot(.09+.16*b,.28*rz);ry=math.hypot(.07+.08*b,.07*rz)
 q0=[.08+.85*a-rx,.12+.24*a-.07*b*b-.023-ry,.05+.85*a-.03-rz]
 q1=[.08+.85*b+rx,.12+.24*b-.07*a*a+.023+ry,.05+.85*b+.03+rz]
 lo=[min(x,v) for x,v in zip(lo,q0)];hi=[max(x,v) for x,v in zip(hi,q1)]
c=j['proxy_center_local_m'];s=j['proxy_size_m'];neg=[x-(p-w/2) for x,p,w in zip(lo,c,s)];pos=[p+w/2-x for x,p,w in zip(hi,c,s)]
assert min(neg+pos)>.045,(lo,hi,neg,pos)
assert hi[1]+j['pivot_xyz_m'][1]<3.028
(r/'evidence/continuous-support.json').write_text(json.dumps({'all_continuous_phase_intervals':100,'shape_local_bounds_m':[lo,hi],'minimum_proxy_face_gaps_m':[neg,pos],'uppermost_source_world_y_m':hi[1]+j['pivot_xyz_m'][1],'actual_original_lintel_minimum_y_m':3.028,'scope':'Conservative continuous phase interval/norm support, not real fluid dynamics.'},indent=2)+'\n')
