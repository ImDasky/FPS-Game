"""Blender actual source triangle BVH topology check; no scene rendering, no editable original modification."""
import os,zipfile,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(os.environ['KILNMERE_CANDIDATE_DIR']);archive=Path(os.environ['KILNMERE_ORIGINAL_ARCHIVE']);assert hashlib.sha256(archive.read_bytes()).hexdigest()=='3550995636f183a868889bc0a3fd2fd9586f804e2f589c8a1c2d2191654eaa6a'
with zipfile.ZipFile(archive)as z:raw=z.read('work/map001/assets/04/F-BRICK-005/r2/production/meshes/SM_URB_Kilnmere_Far.obj')
new=(P/'production/meshes/SM_URB_Kilnmere_Far_BackFacetR21.obj').read_bytes()
def verify(b):
 v=[];f=[]
 for l in b.decode().splitlines():
  if l.startswith('v '):v.append(Vector([float(x)for x in l.split()[1:]]))
  elif l.startswith('f '):f.append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 tree=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.);pairs={(i,j)for i,j in tree.overlap(tree)if i<j and not set(f[i])&set(f[j])}
 # Connected shell independently from actual source geometry vertex indices.
 parent=list(range(len(v)))
 def find(k):
  while parent[k]!=k:parent[k]=parent[parent[k]];k=parent[k]
  return k
 for a,b,c in f:parent[find(b)]=find(a);parent[find(c)]=find(a)
 comps=len(set(find(v)for t in f for v in t));return {'actual_vertices':len(v),'actual_triangle_count':len(f),'actual_nonadjacent_triangle_intersections':len(pairs),'first_pairs':list(sorted(pairs))[:8],'connected_surface_components':comps}
old=verify(raw);candidate=verify(new);ctrl=BVHTree.FromPolygons([Vector(z)for z in[(-1,0,0),(1,0,0),(0,1,0),(0,-1,-1),(0,1,1),(0,1,-1)]],[(0,1,2),(3,4,5)],all_triangles=True);control=any(a!=b for a,b in ctrl.overlap(ctrl));passed=old['actual_nonadjacent_triangle_intersections']==candidate['actual_nonadjacent_triangle_intersections']==0 and old['connected_surface_components']==candidate['connected_surface_components']==1 and control;out={'source_scope':'Actual original and revised raw OBJ triangle BVHs in Blender mathutils, no render.','original':old,'candidate':candidate,'deliberate_crossing_detected':control,'passes':passed};(P/'proof/actual-bvh-topology.json').write_text(json.dumps(out,indent=2)+'\n');print('KILNMERE_R21_BVH',out,flush=True);assert passed
