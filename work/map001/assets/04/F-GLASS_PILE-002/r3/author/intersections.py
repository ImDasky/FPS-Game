"""Independent BVH overlap + positive crossing control on immutable actual OBJ bytes from both LODs; exclude faces sharing a topological vertex."""
from pathlib import Path
import json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
def mesh(n):
 vs=[];ff=[]
 for row in n.read_text().splitlines():
  if row.startswith('v '):vs.append(Vector(tuple(float(x)for x in row[2:].split())))
  if row.startswith('f '):ff.append(tuple(int(x.split('/')[0])-1 for x in row[2:].split()))
 return vs,ff,BVHTree.FromPolygons(vs,ff,all_triangles=True,epsilon=0.0)
ans={}
for t in ['Near','Far']:
 L={p.stem.removeprefix(t+'_'):mesh(p)for p in sorted((P/'production/meshes').glob(t+'_*.obj'))};info={}
 for name,(vs,fs,tr) in L.items():
  selfx=set()
  for a,b in tr.overlap(tr):
   if a<b and not(set(fs[a])&set(fs[b])):selfx.add((a,b))
  info[name]={'nonadjacent_surface_crossing_pairs':len(selfx),'first_12':sorted(selfx)[:12],'interpenetration_other_pieces':{k:len(tr.overlap(q[2]))for k,q in L.items() if k>name}}
 ans[t]=info
v=[Vector(p)for p in [(0,0,0),(1,0,0),(0,1,0),(.2,.2,-.3),(.4,.3,.5),(.5,.4,-.2)]];f=[(0,1,2),(3,4,5)];tr=BVHTree.FromPolygons(v,f,all_triangles=True);assert (0,1)in tr.overlap(tr);ans['deliberate_crossing_detected']=True;(P/'proof/actual-intersections.json').write_text(json.dumps(ans,indent=2)+'\n');print([(t,k,v['nonadjacent_surface_crossing_pairs'],sum(v['interpenetration_other_pieces'].values()))for t in ['Near','Far']for k,v in ans[t].items()])
