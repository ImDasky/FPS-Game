"""Independent double-precision direct intersections of exact original imported frame buffer triangle arrays and actual candidate leaf arrays.
Godot ray API and Geometry3D segment API original thin-geometry misses retained, not reinterpreted as passes.
All discrete test thresholds defined before reading candidate arrays. Actual native body not modified."""
from pathlib import Path
import hashlib,sys,json
import numpy as np
C=Path(sys.argv[1]);raw=C/'original-frame-buffer-native-export.json';leaf=C/'native-leaf-arrays-final.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# at measured native pad center and offset points, actual buffer surfaces vs leaf front; minimum physical gap no overlap and 0.8mm max at sampled curve;
# independent direct source-tip witness, not collision proxy; intentionally advancing leaf by .5mm at center must overlap.
max_gap=.0008;min_gap=.000005;tol=1e-8
def points(mesh,xy):
 v=np.array(mesh['vertices'],np.float64);t=v[np.array(mesh['indices']).reshape(-1,3)]
 a,b,c=t.transpose(1,0,2);u=b-a;w=c-a;den=u[:,0]*w[:,1]-u[:,1]*w[:,0];ok=abs(den)>1e-14
 p=np.asarray(xy)-a[:,:2];h=np.divide(p[:,0]*w[:,1]-p[:,1]*w[:,0],den,out=np.zeros_like(den),where=ok);j=np.divide(u[:,0]*p[:,1]-u[:,1]*p[:,0],den,out=np.zeros_like(den),where=ok)
 return (a[:,2]+h*u[:,2]+j*w[:,2])[ok&(h>=-tol)&(j>=-tol)&(h+j<=1+tol)]
r=json.loads(raw.read_text());l=json.loads(leaf.read_text());chk={};bad=[];summary={}
for id,d in l.items():
 summary[id]={}
 for tier in ['Near','Far']:
  gaps=[]
  for y in [.315,1.1,1.895]:
   for dx,dy in [(0.,0.),(.0008,.0004),(.0021,.0017),(-.0012,.0013),(.0013,-.0023)]:
    p=(1.2325+dx,y+dy)
    orig=points(r[tier],p);body=points(d[tier],p);key=f'{id} {tier} {y:.3f} {dx:.4f} {dy:.4f}'
    if len(orig)==0 or len(body)==0:val={'pass':False,'reason':'missing exact source triangle hit'}
    else:
     gap=float(min(orig)-max(body));gaps.append(gap*1000);val={'pass':min_gap<=gap<=max_gap,'actual_original_buffer_z':float(min(orig)),'actual_leaf_face_z':float(max(body)),'gap_mm':gap*1000}
     if dx==dy==0:
      val['deliberate_wrong_forward_half_mm_actual_overlap_mm']=(.0005-gap)*1000
      val['pass']=val['pass'] and gap-.0005<-.0002
    chk[key]=val
    if not val['pass']:bad.append(key)
  summary[id][tier]={'gap_min_max_mm':[min(gaps),max(gaps)],'measurements':len(gaps)}
report={'scope':__doc__,'input_sha256':{raw.name:sha(raw),leaf.name:sha(leaf)},'limits_mm':[min_gap*1000,max_gap*1000],'checks':chk,'failed':bad,'summary':summary,'pass':not bad}
(C/'actual-direct-native-buffer-seat.json').write_text(json.dumps(report,indent=2)+'\n')
print(len(chk)-len(bad),len(chk),summary,bad);sys.exit(6 if bad else 0)
