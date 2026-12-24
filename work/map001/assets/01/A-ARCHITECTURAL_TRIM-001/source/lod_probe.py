"""Blender BVH bidirectional native-LOD sample; not a certified Hausdorff bound."""
import bpy,sys,json,statistics,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);meshes={}
for k in ('Near','Distant'):
    d=json.loads((p/(k+'.mesh.json')).read_text());vs=[Vector(v) for v in d['verts']];ii=d['indices'];faces=[tuple(ii[i:i+3]) for i in range(0,len(ii),3)]
    samples={tuple(v) for v in vs}
    for ia,ib,ic in faces:
        a,b,c=vs[ia],vs[ib],vs[ic];samples.update(tuple(v) for v in ((a+b+c)/3,(a+b)*.5,(a+c)*.5,(b+c)*.5))
    meshes[k]=(BVHTree.FromPolygons(vs,faces,all_triangles=True),samples)
r={'sampling':'All native vertices, triangle centroids and edge midpoints, both directions. Not an exhaustive continuous Hausdorff proof.'}
for k,other in [('Near','Distant'),('Distant','Near')]:
    tree=meshes[other][0]; ds=sorted(tree.find_nearest(Vector(v))[3] for v in meshes[k][1])
    r[k+'_to_'+other]={'sample_count':len(ds),'p95_m':ds[int(.95*(len(ds)-1))],'worst_m':max(ds)}
r['both_under_5mm']=max(r[k]['worst_m'] for k in ('Near_to_Distant','Distant_to_Near'))<.005
(p/'lod-distance.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
if not r['both_under_5mm']:raise SystemExit(1)
