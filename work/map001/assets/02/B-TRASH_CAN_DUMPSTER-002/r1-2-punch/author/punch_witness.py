"""Compare actual Near/Far positions to an independent ideal developed 22.4×87mm punch, preserving tilted pattern and bevel depth. Source vertices only, not a spline substituted for actual rendered geometry."""
import numpy as np,math,json,sys,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def rows(p,rad=222.8):
 pts=[]
 for line in p.open():
  if not line.startswith('v '):continue
  X,Y,Z=np.array([float(x)for x in line.split()[1:]])*1000;r=np.hypot(X,Z)
  theta=np.arctan2(X,Z);y=Y-702.;x=theta*222.8-.095*y
  if abs(r-rad)>.00025 or abs(theta)>.17:continue
  rx=11.92;ry=44.22;rr=10.72;X2=abs(x)-rx+rr;Y2=abs(y)-ry+rr;sdf=np.hypot(max(0,X2),max(0,Y2))+min(max(X2,Y2),0)-rr
  if abs(sdf)<.0025:pts.append([x,y])
 q=np.array(pts);return q[np.argsort(np.arctan2(q[:,1],q[:,0]))]
def ideal():
 out=[]
 for corner,(cx,cy) in enumerate([(1.2,33.5),(-1.2,33.5),(-1.2,-33.5),(1.2,-33.5)]):
  for a in np.linspace(corner*math.pi/2,(corner+1)*math.pi/2,1025):
   out.append((cx+10.72*math.cos(a),cy+10.72*math.sin(a)))
 return np.asarray(out)
def err(poly):
 q=ideal();n=np.roll(poly,-1,axis=0);d=n-poly;v=q[:,None,:]-poly[None,:,:];alpha=np.clip(np.sum(v*d[None,:,:],axis=2)/np.sum(d*d,axis=1),0,1);dist=np.linalg.norm(v-d*alpha[:,:,None],axis=2).min(1)
 return dict(outer_compared_points=len(q),inner_actual_vertices=len(poly),max_chord_error_mm=float(dist.max()),p95_chord_error_mm=float(np.percentile(dist,95)))
q={}
for name,path in [('old',Path(sys.argv[1])),('corrected',R)]:
 q[name]={}
 for tier in ['Near','Far']:
  p=path/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-002/meshes'/('SM_Fenwick_enamel_'+tier+'.obj');q[name][tier]=err(rows(p));q[name][tier]['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
(R/'proof/punch-radius.json').write_text(json.dumps(q,indent=2)+'\n');print(q)
