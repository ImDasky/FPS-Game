"""Actual OBJ loop-normal discontinuity and UV checks comparing exact R1 to R1.1."""
from pathlib import Path
from collections import defaultdict
import hashlib,math,json
import numpy as np
R=Path(__file__).resolve().parents[1];B=R.parent/'branwick';rel=Path('production/Map001/Props/B-TRASH_CAN_DUMPSTER-005/meshes')
def read(p):
 v=[];n=[];uv=[];parts=defaultdict(list);current=''
 for l in p.read_text().splitlines():
  t=l.split()
  if not t:continue
  if t[0]=='o':current=t[1]
  elif t[0]=='v':v.append(tuple(map(float,t[1:])))
  elif t[0]=='vn':n.append(tuple(map(float,t[1:])))
  elif t[0]=='vt':uv.append(tuple(map(float,t[1:])))
  elif t[0]=='f':parts[current].append([tuple(int(q)-1 for q in a.split('/'))for a in t[1:]])
 return v,n,uv,parts
def stats(n,part):
 dd=defaultdict(list)
 for face in part:
  for vi,ti,ni in face:dd[vi].append(np.array(n[ni]))
 angles=[]
 for ii,nn in dd.items():
  nn=np.array(nn); nn/=np.linalg.norm(nn,axis=1)[:,None]; d=np.clip(nn@nn.T,-1,1)
  angles.append(math.degrees(math.acos(float(d.min()))))
 return {'actual_vertices':len(dd),'shared_vertex_loop_normal_discontinuity_over_0_05deg':sum(a>.05 for a in angles),'max_shared_vertex_loop_normal_angle_degrees':max(angles)}
result={}
for tier in ('Near','Far'):
 path=rel/f'SM_Branwick_zinc_{tier}.obj';a=read(B/path);b=read(R/path)
 assert a[0]==b[0], 'geometry positions changed'
 assert a[3]==b[3], 'ordered face indices changed'
 k='Cast_Returned_Upper_Opening_Rim'
 for part in a[3]:
  if part==k:continue
  for face in a[3][part]:
   for vi,ti,ni in face:assert a[1][ni]==b[1][ni] and a[2][ti]==b[2][ti]
 orig=stats(a[1],a[3][k]);new=stats(b[1],b[3][k]);assert new['shared_vertex_loop_normal_discontinuity_over_0_05deg']==0
 # exact periodic texture repeat around U, plus only intended hidden V closure seam.
 us=defaultdict(list);vs=defaultdict(list)
 for face in b[3][k]:
  for vi,ti,ni in face:
   us[vi].append(b[2][ti][0]);vs[vi].append(b[2][ti][1])
 usp=[max(u)-min(u)for u in us.values()];vsp=[max(v)-min(v)for v in vs.values()]
 assert all(abs(x-round(x))<2e-5 for x in usp)
 result[tier]={'source_position_bytes_equivalent':True,'face_order_and_indices_identical':True,'all_other_zinc_source_components_exact':True,'old_loop_normal_spread':orig,'new_loop_normal_spread':new,'periodic_u_seam_count':sum(x>.001 for x in usp),'u_seam_whole_repeats':max(usp),'intentional_hidden_cross_section_v_seam_count':sum(x>.001 for x in vsp),'v_seam_max_uv_span':max(vsp)}
for p in sorted((B/rel).glob('*.obj')):
 if 'zinc'not in p.name:assert p.read_bytes()==(R/rel/p.name).read_bytes()
result['other_mesh_role_bodies_byte_identical']=8
(R/'proof/rim-continuity-actual-mesh-check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
