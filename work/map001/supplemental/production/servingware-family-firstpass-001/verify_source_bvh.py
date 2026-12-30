"""Independent mechanical topology sanity check; reads actual original OBJ triangles only.
No render/output images. Blender's BVHTree detects candidate intersections; adjacent
vertices are excluded because boundaries of a single closed shell are deliberately shared.
"""
import bpy,math,os,pathlib,json
import collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=pathlib.Path(__file__).resolve().parent
records=[]
for p in sorted((root/'host/Map001/Props').glob('C-PLATE_CUP_BOTTLE-00[234]/meshes/*.obj')):
 v=[];f=[]
 for l in p.read_text().splitlines():
  x=l.split()
  if not x:continue
  if x[0]=='v': v.append(Vector(map(float,x[1:])))
  if x[0]=='f':f.append(tuple(int(a.split('/')[0])-1 for a in x[1:]))
 t=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0)
 over=t.overlap(t)
 nonadj=sorted(set(tuple(sorted((a,b))) for a,b in over if a!=b and not set(f[a])&set(f[b])))
 rec={'mesh':p.name,'triangles':len(f),'nonadjacent_bvh_overlap_pairs':len(nonadj),'example':nonadj[:5]}
 records.append(rec)
(root/'source-bvh-proof.json').write_text(json.dumps({'version':bpy.app.version_string,'records':records,'scope':'Actual editable triangulated source surface only; no image, no engine acceptance.'},indent=2)+'\n')
print('SOURCE BVH: '+json.dumps(records))
assert all(r['nonadjacent_bvh_overlap_pairs']==0 for r in records)
