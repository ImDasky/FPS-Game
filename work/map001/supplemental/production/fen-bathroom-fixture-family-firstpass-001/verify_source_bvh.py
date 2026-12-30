"""Read actual written OBJ per-component BVH source checks. No renders."""
import bpy,pathlib,json,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=pathlib.Path(__file__).resolve().parent;rows=[];t=__import__('time').monotonic()
for file in sorted((p/'host/Map001/Props').glob('C-BATHROOM_FIXTURE-00[234]/meshes/*.obj')):
 v=[];groups={}
 for l in file.read_text().splitlines():
  s=l.split()
  if not s:continue
  if s[0]=='o':group=s[1];groups[group]=[]
  if l.startswith('# component: '):group=l[13:];groups[group]=[]
  if s[0]=='v':v.append(Vector(tuple(map(float,s[1:]))))
  if s[0]=='f':groups[group].append(tuple(int(x.split('/')[0])-1 for x in s[1:]))
 for key,faces in groups.items():
  if not faces:continue
  tree=BVHTree.FromPolygons(v,faces,all_triangles=True,epsilon=0)
  pairs=set(tuple(sorted((a,b))) for a,b in tree.overlap(tree) if a!=b and not set(faces[a])&set(faces[b]))
  rows.append({'file':file.name,'component':key,'triangles':len(faces),'per_closed_component_nonadjacent_BVH_pairs':len(pairs),'examples':sorted(pairs)[:4]})
(p/'source-bvh-proof.json').write_text(json.dumps({'scope':'Actual original OBJ editable source per-solid only; intended separate dependent component contacts excluded; no render or artwork grade.','version':bpy.app.version_string,'records':rows},indent=2)+'\n')
print('BVH',len(rows),'component records, failures',sum(r['per_closed_component_nonadjacent_BVH_pairs']>0 for r in rows),'time',time.monotonic()-t)
for r in rows:
 if r['per_closed_component_nonadjacent_BVH_pairs']:print(r)

assert all(r['per_closed_component_nonadjacent_BVH_pairs']==0 for r in rows), 'Nonadjacent component geometry crossing'
