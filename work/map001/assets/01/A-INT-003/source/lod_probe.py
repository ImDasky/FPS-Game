"""Source-native step-transfer sample, not an exhaustive continuous Hausdorff bound or a GPU measurement. Blender 4.3 CPU."""
import sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[sys.argv.index('--')+1]); out={'algorithm':'Unique native vertices, all triangle centroids and all edge midpoints; nearest point on opposite native triangle mesh. Tested both directions.','switch_m':11.0,'projects_to':'Perspective pixel estimate only: 1920px wide, horizontal FOV 90deg, central ray.'}
for which in ('FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels'):
 meshes={};original={}
 for level in ('Near','Far'):
  d=json.loads((p/(level+'-'+which+'.readback.json')).read_text());original[level]=(d['p'],d['idx']);pts=[Vector(t) for t in d['p']];idx=d['idx'];faces=[idx[i:i+3] for i in range(0,len(idx),3)]
  ss=set(tuple(v) for v in pts)
  for ia,ib,ic in faces:
   a,b,c=pts[ia],pts[ib],pts[ic]
   ss.update(tuple(v) for v in ((a+b+c)/3,(a+b)*.5,(a+c)*.5,(b+c)*.5))
  meshes[level]=(BVHTree.FromPolygons(pts,faces,all_triangles=True),ss)
 r={'identical_source_position_and_index_streams':original['Near']==original['Far']}
 for a,b in (('Near','Far'),('Far','Near')):
  ds=([0.]*len(meshes[a][1])) if r['identical_source_position_and_index_streams'] else sorted(1000.0*meshes[b][0].find_nearest(Vector(v))[3] for v in meshes[a][1])
  r[a+'→'+b]={'n':len(ds),'p95_mm':ds[int(.95*(len(ds)-1))],'worst_mm':max(ds)}
 r['max_projected_distance_px_at_switch']=max(r[k]['worst_mm'] for k in ('Near→Far','Far→Near'))*(.960/11.)
 out[which]=r
(p/'lod-sampling.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(json.dumps(out,ensure_ascii=False))
