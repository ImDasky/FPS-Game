"""Independent actual native triangle intersections at original strict failed ray and nearby points. No prior native ray gate relabeled, same actual mesh bytes."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
C=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def intersections(tri,point,axis):
 t=np.asarray(tri,np.float64);a,b,c=t.transpose(1,0,2);u=b-a;w=c-a;xy=[i for i in range(3)if i!=axis];u0,u1=u[:,xy].T;w0,w1=w[:,xy].T;P=np.asarray(point)-a[:,xy];det=u0*w1-u1*w0;ok=abs(det)>1e-14
 s=np.divide(P[:,0]*w1-P[:,1]*w0,det,out=np.zeros_like(det),where=ok);r=np.divide(u0*P[:,1]-u1*P[:,0],det,out=np.zeros_like(det),where=ok)
 return(a[:,axis]+s*u[:,axis]+r*w[:,axis])[ok&(s>=-1e-8)&(r>=-1e-8)&(s+r<=1+1e-8)]
p=C/'direct-native-curved-lip-arrays.json';raw=json.loads(p.read_text());checks={};bad=[];summary={}
for tier,d in raw.items():
 rows=[]
 for y,z,frame_ray,body_ray in d['actual_native_ray_observations']:
  f=intersections(d['actual_original_frame_triangles_local'],[y,z],0);l=intersections(d['actual_leaf_triangles_local'],[y,z],0);target=.0115+(.0022-(.0022-.0009)*.00032/.00044 if tier=='Near'else .0022-.0022*.00032/.0018)
  gap=(min(f)-max(l))*1000 if len(f)and len(l)else -10.
  expect=(target-.0085)*1000
  key=f'actual_native_curved_lip_direct_{tier}_{y}';ok=abs(gap-expect)<.06
  checks[key]={'pass':ok,'actual_direct_gap_mm':gap,'expected_exact_profile_gap_mm':expect,'prior_native_frame_hit':frame_ray,'prior_native_body_hit':body_ray,'actual_native_frame_intersections':f.tolist(),'actual_native_body_intersections':l.tolist()}
  if not ok:bad.append(key)
  rows.append(gap)
 summary[tier]=[min(rows),max(rows)]
# Direct receiver buffer and actual new body arrays (all candidate source bodies, exact prior renderer-independent native vertices).
bp=C/'current-original-buffer-native-export.json';lp=C/'actual-native-leaf-arrays.json';buf=json.loads(bp.read_text());leaf=json.loads(lp.read_text())
def tris(m):
 v=np.array(m['vertices'],float);return v[np.array(m['indices']).reshape(-1,3)]
for id,r in leaf.items():
 summary[id]={}
 for tier,m in r.items():
  body=np.concatenate([tris(v)for v in m.values()]);buffer=tris(buf[tier]);gaps=[]
  for y in [.315,1.1,1.895]:
   for dx,dy in [(0.,0.),(.0008,.0004),(.0021,.0017),(-.0012,.0013),(.0013,-.0023)]:
    P=[1.2325+dx,y+dy];a=intersections(buffer,P,2);b=intersections(body,P,2);gap=(min(a)-max(b))*1000 if len(a)and len(b)else -10.;gaps.append(gap)
    ok=.005<=gap<=.8
    if dx==dy==0:ok=ok and gap-.5<-.2
    key=f'{id}_{tier}_actual_direct_buffer_{y}_{dx}_{dy}';checks[key]={'pass':ok,'gap_mm':gap,'wrong_half_mm_forward_overlap_mm':(.5-gap)if dx==dy==0 else None}
    if not ok:bad.append(key)
  summary[id][tier]={'minmax_gap_mm':[min(gaps),max(gaps)],'count':len(gaps)}
out={'scope':__doc__,'source_sha256':{q.name:sha(q)for q in [p,bp,lp]},'checks':checks,'failed':bad,'summary':summary}
(C/'actual-direct-native-special-door-contacts.json').write_text(json.dumps(out,indent=2,default=lambda x:x.item() if hasattr(x,"item")else str(x))+'\n')
print(len(checks)-len(bad),'/',len(checks),summary,bad);sys.exit(6 if bad else 0)
