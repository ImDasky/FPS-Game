"""Actual raw OBJ source boundary position identity between retained Near and revised Far: holes/outer body wall contours exact, independent of triangle projection metrics."""
from pathlib import Path
import hashlib,json,numpy as np
p=Path(__file__).resolve().parents[1];a=p.parent/'r1'
def source(q):
 v=[];uv=[];f=[];role_faces=[]
 for l in q.read_text().splitlines():
  if l.startswith('v '):v.append(tuple(float(x)for x in l.split()[1:]))
  if l.startswith('vt '):uv.append(tuple(float(x)for x in l.split()[1:]))
  if l.startswith('f '):
   r=[tuple(map(lambda x:int(x)-1,z.split('/')))for z in l.split()[1:]];f.append(r)
 for r in f:
  if all(uv[k[1]][0]>=.70 for k in r):role_faces.append(tuple(v[k[0]]for k in r))
 return {'wall_positions':set(q for f in role_faces for q in f),'wall_triangles':{tuple(sorted(q))for q in role_faces},'all_vertex_count':len(v),'whole_triangle_count':len(f)}
near=a/'production/meshes/SM_URB_Karswell_Near.obj';prior=a/'production/meshes/SM_URB_Karswell_Far.obj';new=p/'production/meshes/SM_URB_Karswell_Far.obj';n,o,r=map(source,(near,prior,new));assert n['wall_positions']==r['wall_positions'] and n['wall_triangles']==r['wall_triangles'];assert n['wall_positions']!=o['wall_positions'];j={'retained_near_sha256':hashlib.sha256(near.read_bytes()).hexdigest(),'revised_far_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'old_far_wall_positions':len(o['wall_positions']),'near_wall_positions':len(n['wall_positions']),'revised_far_wall_positions':len(r['wall_positions']),'identical_original_near_revised_far_physical_outer_and_aperture_wall_triangles':len(n['wall_triangles']),'exact_positions_pass':True,'exact_wall_triangle_sets_pass':True,'old_far_wrong_boundary_difference_positions':len(n['wall_positions']^o['wall_positions']),'actual_whole_triangle_count':[n['whole_triangle_count'],o['whole_triangle_count'],r['whole_triangle_count']]};(p/'proof/actual-shared-wall-contours.json').write_text(json.dumps(j,indent=2)+'\n');print(j)
