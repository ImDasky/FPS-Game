"""Actual whole assembled Near mesh clearance from exact original Wicklow stone, no wall modifications."""
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hashlib,sys,json
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]);H=Path(args[1]);A=R.parent/'brookmere/production/Map001/Props/B-STREET_SIGN-005/meshes';W=H/'assets/map001/architecture/A-WALL-008'
def data(p,shift=(0,0,0)):
 v=[];f=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append(Vector(tuple(map(float,l.split()[1:])))+Vector(shift))
  elif l.startswith('f '):f.append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
 return v,f
reg=json.loads((R/'proof/registered-wall-visual-stock.json').read_text());rows=[]
for q in reg['mesh_bodies'][1:]:
 path=W/q['filename'];assert hashlib.sha256(path.read_bytes()).hexdigest()==q['sha256'];v,f=data(path);bv=BVHTree.FromPolygons(v,f,all_triangles=True)
 for p in sorted(A.glob('*_Near.obj')):
  v,f=data(p,(2,2.70,.25));k=BVHTree.FromPolygons(v,f,all_triangles=True);over=len(k.overlap(bv));dist=min(bv.find_nearest(pos)[3] for pos in v)
  assert over==0 and dist>.010
  rows.append({'actual_blade_mesh':p.name,'actual_original_stone':q['filename'],'actual_crossing_face_pairs':over,'minimum_source_vertex_to_triangle_distance_m':dist})
report={'scope':'The actual selected original stone headcourse is adjacent to the mounted fixture; direct source BVH found zero crossing face pairs across all four original projected blade roles and two original stone components at the demonstrated native mounting station. Minimum is a sampled vertex-to-triangle distance, not guaranteed continuous surface minimum.','rows':rows,'minimum_sampled_distance_m':min(q['minimum_source_vertex_to_triangle_distance_m']for q in rows)}
(R/'proof/actual-stone-clearance.json').write_text(json.dumps(report,indent=2)+'\n');print('HAVENCROSS_STONE_CLEAR',len(rows),report['minimum_sampled_distance_m'],flush=True)
