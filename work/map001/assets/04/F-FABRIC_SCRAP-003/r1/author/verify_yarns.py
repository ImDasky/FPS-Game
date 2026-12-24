"""Independent topology/clearance validation on serialized editable OBJ, every triangle and individual yarn pair, not source generator statements."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np,collections,hashlib,json,sys
D=Path(__file__).resolve().parents[1]
def validate(p):
 v=[];vt=[];n=[];roles=collections.defaultdict(list);uv=[];nr=[];role=None
 for line in p.read_text().splitlines():
  a=line.split()
  if not a:continue
  if a[0]=='v':v.append(tuple(map(float,a[1:4])))
  elif a[0]=='vt':vt.append(tuple(map(float,a[1:3])))
  elif a[0]=='vn':n.append(tuple(map(float,a[1:4])))
  elif a[0]=='#' and len(a)>2 and a[1]=='yarn':role=a[2]
  elif a[0]=='f':
   b=[[int(c)-1 for c in t.split('/')] for t in a[1:]];roles[role].append(tuple(x[0] for x in b));uv.append([x[1] for x in b]);nr.append([x[2] for x in b])
 v=np.array(v)*1000.;vt=np.array(vt);n=np.array(n);f=np.array([t for g in roles.values() for t in g]); vs=[Vector(x) for x in v]; uv=vt[np.array(uv)];l=v[f];cr=np.cross(l[:,1]-l[:,0],l[:,2]-l[:,0]);area=np.linalg.norm(cr,axis=1);face_normal=cr/np.maximum(1e-12,area[:,None]);nr=n[np.array(nr)];align=(nr*face_normal[:,None,:]).sum(axis=-1)
 uv_area=np.abs((uv[:,1,0]-uv[:,0,0])*(uv[:,2,1]-uv[:,0,1])-(uv[:,2,0]-uv[:,0,0])*(uv[:,1,1]-uv[:,0,1]));bvh={g:BVHTree.FromPolygons(vs,ts,all_triangles=True,epsilon=0) for g,ts in roles.items()};bad={};selfs={};tops={};seams=[]
 for i,(g,ts) in enumerate(roles.items()):
  E=collections.Counter();und=set();vertices=set()
  for t in ts:
   vertices.update(t)
   for a,b in zip(t,(t[1],t[2],t[0])):E[(a,b)]+=1;und.add(tuple(sorted((a,b))))
  badedge=[(a,b) for a,b in und if E[(a,b)]!=1 or E[(b,a)]!=1];vol=float(np.einsum('ij,ij->i',v[np.array(ts)[:,0]],np.cross(v[np.array(ts)[:,1]],v[np.array(ts)[:,2]])).sum()/6);tops[g]={'faces':len(ts),'edge_pair_fail':len(badedge),'euler':len(vertices)-len(und)+len(ts),'volume_mm3':round(vol,6)}
  oo=set((x,y) for x,y in bvh[g].overlap(bvh[g]) if x<y and not set(ts[x]).intersection(ts[y])); 
  if oo:selfs[g]=len(oo)
  for h in list(roles)[i+1:]:
   ov=bvh[g].overlap(bvh[h])
   if ov:bad[g+':'+h]=len(ov)
 ranks=sorted(bad,key=bad.get,reverse=True)
 return {'asset_file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'triangles':len(f),'separate_closed_yarns':len(tops),'each_shell_topology':tops,'wrong_edge_or_winding_shells':sum(x['edge_pair_fail']>0 or x['euler']!=2 or x['volume_mm3']<=0 for x in tops.values()),'self_intersections_by_yarn':selfs,'intersecting_yarn_pairs_count':len(bad),'intersecting_yarn_pairs':{k:bad[k] for k in ranks},'degenerate_triangles':int(np.sum(area<1e-8)),'degenerate_uv_triangles':int(np.sum(uv_area<1e-12)),'bad_corner_normals':int(np.sum(align<.02)),'min_corner_alignment':float(align.min()),'bbox_mm':list(np.ptp(v,axis=0))}
items=[validate(p) for p in [*sorted((D/'production/meshes').glob('*.obj')),D/'proof/UnturnedWeaveControl.obj']];out=D/'proof/actual-separate-yarn-audit.json';out.write_text(json.dumps(items,indent=2)+'\n');print([(i['asset_file'],i['triangles'],i['wrong_edge_or_winding_shells'],len(i['self_intersections_by_yarn']),i['intersecting_yarn_pairs_count'],list(i['intersecting_yarn_pairs'])[:8],i['bad_corner_normals'],i['degenerate_uv_triangles']) for i in items])
