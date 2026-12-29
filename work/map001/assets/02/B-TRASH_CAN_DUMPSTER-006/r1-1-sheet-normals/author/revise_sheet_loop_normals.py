"""Kinsley same-slot correction: exact analytic ellipse main sheet loops only.
Retain all actual emitted positions, faces, UV, other meshes and physical bevel/throat normals.
Produces sparse actual normal-stream patch for exact reconstruction without duplicate geometry archive."""
from pathlib import Path
import os,math,hashlib,json,sys
import numpy as np
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006';V=A/'revisions/r1_1/meshes';V.mkdir(parents=True,exist_ok=True);O=R/'r11-proof';O.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
patch={};proof={}
for tier in ('Near','Far'):
 path=A/'meshes'/f'SM_Kinsley_paint_{tier}.obj';raw=path.read_bytes();lines=path.read_text().splitlines(keepends=True);v=[];normal=[];ni=[];faces=[];part=''
 for li,l in enumerate(lines):
  q=l.split()
  if not q:continue
  if q[0]=='o':part=q[1]
  elif q[0]=='v':v.append(tuple(map(float,q[1:])))
  elif q[0]=='vn':normal.append(tuple(map(float,q[1:])));ni.append(li)
  elif q[0]=='f':faces.append((part,[tuple(int(k)-1 for k in token.split('/'))for token in q[1:]]))
 vv=np.array(v);nn=np.array(normal);changes={};counts={'outer_faces':0,'inner_faces':0,'untouched_front_bevel_or_web_closure_faces':0};angles=[]
 for name,face in faces:
  if name!='Continuously_Punched_D_Curved_Front_Skin':continue
  q=vv[[f[0]for f in face]]
  radii=None
  # Actual exported main layers classified by actual parametric ellipse membership, independent of face generation sequence.
  for tag,xr,zr,sgn in [('outer',.207,.193,1.),('inner',.204,.190,-1.)]:
   rho=(q[:,0]/xr)**2+((q[:,2]+.065)/zr)**2
   if max(abs(rho-1.))<2.e-6:radii=(tag,xr,zr,sgn);break
  if radii is None:counts['untouched_front_bevel_or_web_closure_faces']+=1;continue
  tag,xr,zr,sgn=radii;counts[tag+'_faces']+=1
  for vi,ti,n in face:
   pos=vv[vi];p=np.array((pos[0]/xr**2,0.,(pos[2]+.065)/zr**2))*sgn;p/=np.linalg.norm(p)
   angle=math.degrees(math.acos(float(np.clip(np.dot(p,nn[n])/np.linalg.norm(nn[n]),-1,1))))
   angles.append(angle);new='vn %.7f %.7f %.7f\n'%tuple(p);li=ni[n]
   if new!=lines[li]:changes[li]=new
 # Only actual vn line indices replaced. Original exact v/f/vt and all other component streams retained.
 for i,l in changes.items():
  assert lines[i].startswith('vn ')and l.startswith('vn ');lines[i]=l
 data=''.join(lines).encode();dst=V/path.name;dst.write_bytes(data)
 assert raw!=data
 patch[tier]={'base_file':path.name,'base_sha256':sha(raw),'base_bytes':len(raw),'result_file':dst.name,'result_sha256':sha(data),'result_bytes':len(data),'line_replacements':[[i,l.rstrip('\n')]for i,l in sorted(changes.items())]}
 proof[tier]={**counts,'actual_changed_loop_normal_lines':len(changes),'original_loop_normal_to_analytic_med_deg':float(np.median(angles)),'original_loop_normal_to_analytic_max_deg':float(max(angles)),'original_loop_normals_exactly_nonanalytic_over_5deg':sum(x>5 for x in angles)}
 # Compare actual face coordinates and all non-vn lines byte-identical.
 orig=raw.decode().splitlines();dif=data.decode().splitlines();assert len(orig)==len(dif)
 assert all(a==b or (i in changes and a.startswith('vn ')and b.startswith('vn '))for i,(a,b)in enumerate(zip(orig,dif)))
 assert all(orig[i]!=dif[i]for i in changes)
 # Independent sparse reconstruction from exact original bytes.
 ll=raw.decode().splitlines(keepends=True)
 for i,l in patch[tier]['line_replacements']:assert ll[i].startswith('vn ');ll[i]=l+'\n'
 verify=''.join(ll).encode();assert verify==data
 proof[tier].update({'all_positions_uv_indices_and_other_non_normal_lines_exact':True,'all_non_sheet_body_and_bevel_wall_normals_exact':True,'sparse_reconstruction_sha256':sha(verify),'byte_identical_reconstruction':True})
(O/'exact-paint-normal-stream-patch.json').write_text(json.dumps(patch,separators=(',',':'))+'\n')
(O/'actual-mesh-normal-continuity-and-byte-parity.json').write_text(json.dumps(proof,indent=2)+'\n')
# Same native inherited scene, only the two paint mesh resources changed.
r='res://Map001/Props/B-TRASH_CAN_DUMPSTER-006/';scene=['[gd_scene load_steps=4 format=3]','',f'[ext_resource type="PackedScene" path="{r}PF_KinsleyMewsDReceptacle.tscn" id="base"]',f'[ext_resource type="ArrayMesh" path="{r}revisions/r1_1/meshes/SM_Kinsley_paint_Near.obj" id="near"]',f'[ext_resource type="ArrayMesh" path="{r}revisions/r1_1/meshes/SM_Kinsley_paint_Far.obj" id="far"]','','[node name="KinsleyMewsDReceptacleR11" instance=ExtResource("base")]','','[node name="Near_paint" parent="." index="0"]','mesh = ExtResource("near")','','[node name="Far_paint" parent="." index="4"]','mesh = ExtResource("far")','']
(V.parent/'PF_KinsleyMewsDReceptacle_R1_1.tscn').write_text('\n'.join(scene))
print(json.dumps(proof,indent=2))
