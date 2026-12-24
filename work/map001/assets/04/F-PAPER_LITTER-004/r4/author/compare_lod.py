"""Sampled symmetric Hausdorff-style distance between actual native OBJ tier surfaces.
Actual Godot metre coordinates; sample every vertex and triangle centroid; not a bound
between samples and not a GPU perf measurement. Also measures a flattened negative.
"""
import json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def read(t):
 vs=[];fs=[]
 for row in next((D/'production/meshes').glob('*'+t+'.obj')).open():
  sl=row.split()
  if sl[0]=='v':vs.append(Vector([float(q) for q in sl[1:4]]))
  elif sl[0]=='f':fs.append([int(z.split('/')[0])-1 for z in sl[1:]])
 return vs,fs
def measure(origin,other):
 vs,fs=origin; ts,tf=other; b=BVHTree.FromPolygons(ts,tf,all_triangles=True)
 pts=vs+[sum((vs[i] for i in f),Vector())/3 for f in fs]
 ds=sorted(b.find_nearest(v)[3]*1000 for v in pts)
 return {'samples':len(pts),'mean_mm':sum(ds)/len(ds),'rms_mm':math.sqrt(sum(x*x for x in ds)/len(ds)),'p95_mm':ds[int(.95*(len(ds)-1))],'max_sample_mm':ds[-1]}
n,f=read('Near'),read('Far'); fv,ff=n; fl=([Vector((v.x,.00001+.00015*v.y/.01602,v.z)) for v in fv],ff)
out={'asset':'F-PAPER_LITTER-004','method':'all original points and polygon centroids; nearest surface on triangles, sampled not analytic maximum','near_to_far':measure(n,f),'far_to_near':measure(f,n),'near_to_flat_control':measure(n,fl)}
(D/'proof/lod-fit.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
