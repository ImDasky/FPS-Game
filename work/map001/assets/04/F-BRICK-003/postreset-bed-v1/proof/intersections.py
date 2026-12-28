"""Read-only analysis of both exact source checkpoints, not a diagnosis of a live game's renderer."""
from pathlib import Path
import hashlib,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
def mesh(p):
 v=[];f=[]
 for row in p.read_text().splitlines():
  if row.startswith('v '):v.append(Vector(tuple(float(x)for x in row[2:].split())))
  if row.startswith('f '):f.append(tuple(int(x.split('/')[0])-1 for x in row[2:].split()))
 return v,f,BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.0),hashlib.sha256(p.read_bytes()).hexdigest()
out={}
for k,d in [('candidate',P)]:
 rec={}
 for t in ('Near','Far'):
  rr={}
  l={name:mesh(d/'production/meshes'/(t+'_'+name+'.obj')) for name in ('Body','Glaze')}
  for name,(v,f,b,sha) in l.items():
   r={(a,c)for a,c in b.overlap(b) if a<c and not(set(f[a])&set(f[c]))}
   rr[name]={'self_crossing_nonadjacent':len(r),'first_vertices_6_pairs':[tuple(f[i] for i in z) for z in sorted(r)[:6]],'sha256':sha}
  pairs=l['Body'][2].overlap(l['Glaze'][2]);rr['body_glaze_crossing_pairs']=len(pairs);rr['crossing_examples']=[{'body_index':a,'glaze_index':b,'centroid_XYZ_m':list(sum((l['Glaze'][0][i] for i in l['Glaze'][1][b]),Vector())/3)}for a,b in pairs[:8]]
  rec[t]=rr
 out[k]=rec
v=[Vector(p)for p in [(0,0,0),(1,0,0),(0,1,0),(.2,.2,-.3),(.4,.3,.5),(.5,.4,-.2)]];f=[(0,1,2),(3,4,5)];b=BVHTree.FromPolygons(v,f,all_triangles=True);out['true_cross_positive_control']=(0,1)in b.overlap(b)
(P/'proof/correlated-bvh-crossings.json').write_text(json.dumps(out,indent=2)+'\n')
for k in ('candidate',): print(k,[(t,a['Body']['self_crossing_nonadjacent'],a['Glaze']['self_crossing_nonadjacent'],a['body_glaze_crossing_pairs'])for t,a in out[k].items()])
