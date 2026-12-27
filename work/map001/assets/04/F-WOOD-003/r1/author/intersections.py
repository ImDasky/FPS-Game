from pathlib import Path
import json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
ans={}
for p in sorted((P/'production/meshes').glob('*.obj')):
 v=[];f=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append(Vector(tuple(map(float,l[2:].split()))))
  if l.startswith('f '):f.append(tuple(int(x.split('/')[0])-1 for x in l[2:].split()))
 tr=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.0);selfx={(a,b)for a,b in tr.overlap(tr)if a<b and not(set(f[a])&set(f[b]))};ans[p.stem]={'nonadjacent_crossing_count':len(selfx),'sample':sorted(selfx)[:8]}
v=[Vector(p)for p in [(0,0,0),(1,0,0),(0,1,0),(.2,.2,-.3),(.4,.3,.5),(.5,.4,-.2)]];f=[(0,1,2),(3,4,5)];tr=BVHTree.FromPolygons(v,f,all_triangles=True);assert (0,1)in tr.overlap(tr);ans['deliberate_crossing_detected']=True
(P/'proof/intersections.json').write_text(json.dumps(ans,indent=2)+'\n');print(ans)
assert all(v['nonadjacent_crossing_count']==0 for v in ans.values()if isinstance(v,dict))
