"""Independent nearest-surface distances based on real OBJ triangulations in metres. Does not infer frame time or native pixels."""
from pathlib import Path
import json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
def mesh(path):
 vs=[];ff=[]
 for l in path.read_text().splitlines():
  if l.startswith('v '):vs.append(Vector([float(n) for n in l[2:].split()]))
  if l.startswith('f '):ff.append(tuple(int(x.split('/')[0])-1 for x in l[2:].split()))
 return vs,ff,BVHTree.FromPolygons(vs,ff,all_triangles=True,epsilon=0.0)
def stats(src,dst):
 v,f,_=src;tree=dst[2]
 # Every actual vertex + every actual triangle centroid; sample count and quantiles intentional.
 positions=v+[sum((v[j] for j in tri),Vector())/3 for tri in f]
 x=sorted(1000*tree.find_nearest(p)[3] for p in positions)
 def q(p):return round(x[round((len(x)-1)*p)],6)
 return dict(samples=len(x),min_mm=q(0),median_mm=q(.5),p95_mm=q(.95),p99_mm=q(.99),max_mm=q(1.))
base=P/'production/mesh';r1=Path(__import__('os').environ.get('HALDEN_ORIGINAL',str(P.parent/('r1' if (P.parent/'r1/production').is_dir() else 'Halden')/'production'))) /'mesh'
nm=mesh(r1/'SM_Halden_Near.obj');o=mesh(r1/'SM_Halden_Far.obj');n=mesh(base/'SM_Halden_Far.obj')
out={k:stats(*v) for k,v in {'Near_to_oldFar':(nm,o),'oldFar_to_Near':(o,nm),'Near_to_newFar':(nm,n),'newFar_to_Near':(n,nm)}.items()}
# Positive control: change whole Far pose really by 4 mm. Native depth/illumination not measured here.
m=[p+Vector((0,.004,0)) for p in n[0]]; moved=(m,n[1],BVHTree.FromPolygons(m,n[1],all_triangles=True));out['Near_to_deliberately_float_4mm']=stats(nm,moved)
out['paths_sha256']={str(k.name)+':'+str(label):hashlib.sha256(k.read_bytes()).hexdigest()for k,label in [(r1/'SM_Halden_Near.obj','ref_near'),(r1/'SM_Halden_Far.obj','previous_far'),(base/'SM_Halden_Far.obj','new_far')]}
assert out['Near_to_deliberately_float_4mm']['median_mm']>2.5
(P/'proof'/'actual-lod-surface-distance.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
