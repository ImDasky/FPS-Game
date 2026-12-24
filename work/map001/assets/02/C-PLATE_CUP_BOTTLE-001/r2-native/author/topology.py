"""Independent serialized Wavefront/R3D curve verification, Blender only; never reads generator variables."""
from pathlib import Path
import sys,json,collections
import numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent.parent; result={}
for p in sorted((root/'project/Map001/Props/C-PLATE_CUP_BOTTLE-001/meshes').glob('*.obj')):
 v=[];f=[]
 for line in p.read_text().splitlines():
  if line.startswith('v '):v.append([float(t) for t in line.split()[1:4]])
  elif line.startswith('f '):f.append(tuple(int(t.split('/')[0])-1 for t in line.split()[1:4]))
 tree=BVHTree.FromPolygons(v,f,all_triangles=True)
 overlaps=tree.overlap(tree)
 pairs=set((min(a,b),max(a,b)) for a,b in overlaps if a!=b and set(f[a]).isdisjoint(f[b]))
 e=collections.defaultdict(list)
 for i,face in enumerate(f):
  for a,b in zip(face,(*face[1:],face[0])):e[tuple(sorted((a,b)))].append((i,a<b))
 seen={0};wait=[0]
 while wait:
  a=wait.pop()
  for key in [tuple(sorted(vv)) for vv in zip(f[a],(*f[a][1:],f[a][0]))]:
   for b,_ in e[key]:
    if b not in seen:seen.add(b);wait.append(b)
 area=[];va=np.array(v)
 vol=float(sum(va[a]@np.cross(va[b],va[c])for a,b,c in f))/6
 for a,b,c in f:area.append(float(np.linalg.norm(np.cross(va[b]-va[a],va[c]-va[a]))*.5))
 good={'closed_all_edges_exactly2':all(len(vv)==2 for vv in e.values()),'adjacent_face_orientation_consistent':all(len(vv)==2 and vv[0][1]!=vv[1][1] for vv in e.values()),'single_connected_surface':len(seen)==len(f),'genus_one_handle_aperture':len(v)-len(e)+len(f)==0,'no_nonadjacent_intersections':len(pairs)==0,'nonzero_faces':min(area)>1e-12,'shell_solid_volume_positive':vol>0}
 result[p.name]={'checks':good,'nonadjacent_triangle_pairs':len(pairs),'samples':sorted(pairs)[:12],'faces':len(f),'solid_volume_cc':vol*1e6,'minimum_area_mm2':min(area)*1e6}
(root/'proof/topology-independent.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
