"""Assemble preserved inert service panel in newly cut R2 recovery architecture. Godot 4.8.
No reconstruction of historical R1 omitted files or functional service hardware."""
import pathlib,sys,json,math,hashlib,shutil, numpy as np
from scipy.spatial import Delaunay
from PIL import Image
from pathlib import Path
B=Path(__file__).resolve().parent.parent; N=B/'native';F=B/'fixtures'; F.mkdir(exist_ok=True)
old,host=map(Path,sys.argv[1:]); orig=json.loads((old/'original-formed-panel-profile.json').read_text())
for row in orig['mesh_roles'].values():
 p=old/row['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 shutil.copy2(p,N/p.name)
shutil.copy2(old/'original-formed-panel-profile.json',N/'original-formed-panel-profile.json')
# Four inert captive discs; recesses physically modeled. All parts share one small source and fixed poses.
r=.0107;n=48;ang=np.linspace(0,2*np.pi,n,endpoint=False);ring=np.column_stack([r*np.cos(ang),r*np.sin(ang)])
gx,gy=np.meshgrid(np.linspace(-.01,.01,25),np.linspace(-.01,.01,25));grid=np.column_stack([gx.ravel(),gy.ravel()]);grid=grid[np.linalg.norm(grid,axis=1)<r*.94];xy=np.unique(np.round(np.vstack([ring,grid,[[x,y]for x in [-.007,-.006,.006,.007]for y in [-.0021,-.0015,.0015,.0021]]]),9),axis=0)
D=Delaunay(xy);x,y=xy.T;rad=np.hypot(x,y);z=.0023+.0011*np.clip((r-rad)/.002,0,1);slot=np.maximum(abs(x)-.0062,abs(y)-.0014);z-=.0017*np.clip(1-slot/.0005,0,1);v=np.column_stack([xy,z]).tolist();face=D.simplices.tolist();front=len(face);edges={}
for a,b,c in face:
 for i,j in ((a,b),(b,c),(c,a)):
  k=(min(i,j),max(i,j))
  if k in edges:del edges[k]
  else:edges[k]=(i,j)
ri=sorted(set(i for pair in edges.values()for i in pair));rn={i:len(v)+j for j,i in enumerate(ri)};v.extend([(xy[i,0],xy[i,1],0)for i in ri]);c=len(v);v.append((0,0,0))
for i,j in edges.values():face.extend([(j,i,rn[i]),(j,rn[i],rn[j]),(rn[j],rn[i],c)])
v=np.array(v);face=np.array(face);tris=v[face];vol=np.einsum('ij,ij->i',tris[:,0],np.cross(tris[:,1],tris[:,2])).sum()/6;assert vol>0
p=N/'SM_URB_FenwickR2InertDisc_010.obj'
with p.open('w') as w:
 w.write('# New original inert visual fastener, physical face recess.\n')
 for a in v:w.write('v %.9f %.9f %.9f\n'%tuple(a))
 # Independent UVs front/back; cylindrical side mapping.
 for i,t in enumerate(tris):
  if i<front or np.all(t[:,2]==0):uv=t[:,:2]/.05
  else:
   k=np.argmax(abs(np.cross(t[1]-t[0],t[2]-t[0])));uv=t[:,[(2,1),(0,2),(0,1)][k]]/.05
  for a in uv:w.write('vt %.9f %.9f\n'%tuple(a))
 w.write('s 1\n')
 for i,f in enumerate(face):
  if i==front:w.write('s off\n')
  w.write('f '+' '.join(f'{int(a)+1}/{i*3+j+1}'for j,a in enumerate(f))+'\n')
# Actual material resources not re-colored or copied into new project.
M={'brick':'res://MAT_URB_Brick_Aged_001.tres','cast':'res://MAT_URB_Concrete_Cast_001.tres','powder':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres','seal':'res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Buffer.tres','zinc':'res://Map001/Props/C-TABLE-004/MAT_Tressa_R2_zinc.tres'}
rel='res://assets/map001/architecture/A-WALL-010/RecoveryR2/'
roles=json.loads((N/'recovery-socket.json').read_text())['mesh_roles'];mesh={k:(r['file'],'brick' if k.startswith('Masonry') else 'cast',r['triangles'])for k,r in roles.items()}
for k,r in orig['mesh_roles'].items():mesh[k]=(r['file'],'seal' if k=='CompressedStopSeal' else 'powder',r['triangles'])
mesh['Disc']=(p.name,'zinc',len(face))
s='[gd_scene format=3]\n\n';lines=[]
for k,v in M.items():s+=f'[ext_resource type="Material" path="{v}" id="{k}"]\n'
for k,(fn,m,t) in mesh.items():s+=f'[ext_resource type="Mesh" path="{rel+fn}" id="{k}"]\n'
# Four solid masonry boundaries plus seated blind wall and leaf collider. Micro profiles visual only.
cols={
 'Left':((.697,1.5,-.125),(1.394,3,.25)),
 'Right':((3.477,1.5,-.125),(1.046,3,.25)),
 'Low':((2.174,.2475,-.125),(1.560,.495,.25)),
 'Upper':((2.174,2.6925,-.125),(1.560,.615,.25)),
 'Back':((2.174,1.440,-.219),(1.560,1.890,.062)),
 'LeftJamb':((1.4775,1.3935,-.1115),(.194,1.569,.273)),
 'RightJamb':((2.8705,1.3935,-.1115),(.194,1.569,.273)),
 'Sill':((2.174,.561,-.105),(1.598,.162,.280)),
 'Head':((2.174,2.286,-.1065),(1.598,.248,.283)),
 'Leaf':((2.174,1.395,-.095),(1.036,1.388,.006))}
def vec(a):return 'Vector3('+','.join(str(round(v,9))for v in a)+')'
for k,(pos,size) in cols.items():s+=f'\n[sub_resource type="BoxShape3D" id="COL_{k}"]\nsize = {vec(size)}\n'
s+='\n[node name="FenwickR2PhysicalRecovery" type="Node3D"]\n[node name="Visual" type="Node3D" parent="."]\n'
for k,(fn,m,t) in mesh.items():
 if k=='Disc':continue
 s+=f'\n[node name="{k}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("{m}")\n'
 if k in ['MasonryNear','StampedNear']:s+='visibility_range_end = 7.0\n'
 if k in ['MasonryFar','StampedFar']:s+='visibility_range_begin = 7.0\n'
dposes=[]
for i,(x,y) in enumerate([(1.718,.832),(2.630,.832),(1.718,1.958),(2.630,1.958)]):
 # Embedded on the actual dished leaf on flat shoulder beyond stamped channels. Visual-only captive head.
 px,py=x-2.174,y-1.395;z=-.094+.0019*max(0,1-(px/.52)**2)*max(0,1-(py/.695)**2)-.0003
 dposes.append([x,y,z]);s+=f'\n[node name="Disc{i}" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("Disc")\nmaterial_override = ExtResource("zinc")\nposition = {vec((x,y,z))}\nrotation = {vec((0,0,(i-1.5)*.071))}\nvisibility_range_end = 9.0\n'
s+='\n[node name="Structure" type="StaticBody3D" parent="."]\n'
for k,(pos,size) in cols.items():s+=f'\n[node name="{k}" type="CollisionShape3D" parent="Structure"]\nshape = SubResource("COL_{k}")\nposition = {vec(pos)}\n'
scene='PF_URB_FenwickBlindServiceWall_R2_010.tscn';(N/scene).write_text(s)
for a in mesh.values():assert (N/a[0]).is_file()
ff='PF_FenwickRecoveredStreetTest_010.tscn';fixture='[gd_scene format=3]\n[ext_resource type="PackedScene" path="'+rel+scene+'" id="fenwick"]\n[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]\n[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]\n[node name="FenwickTest" type="Node3D"]\n'
for name,inst,pos in [('Fenwick','fenwick',(0,0,0)),('OriginalRidgemere','wall',(-4,0,0)),('RightSide','fenwick',(4,0,0))]+[(f'Walk{i}','walk',(4*i,-.10,-.182))for i in [-1,0,1]]:
 fixture+=f'\n[node name="{name}" parent="." instance=ExtResource("{inst}")]\nposition = {vec(pos)}\n'
 if inst=='walk':fixture+='rotation = Vector3(0,-1.57079632679,0)\n'
fixture+='\n[node name="StreetSun" type="DirectionalLight3D" parent="."]\nrotation = Vector3(-0.32,0.76,0)\nshadow_enabled = true\n'
for name,pos,target,fov in [('PanelEye',(2.89,1.57,2.35),(2.174,1.43,-.07),52),('ProfileEye',(.83,1.56,.81),(1.91,1.73,-.034),53),('FastenerEye',(1.58,1.575,.15),(1.718,1.958,-.09),44),('WholeEye',(3.9,1.58,4.9),(1.91,1.62,0),49)]:
 d=np.subtract(target,pos);rot=[math.atan2(d[1],math.hypot(d[0],d[2])),math.atan2(-d[0],-d[2]),0]
 fixture+=f'\n[node name="{name}" type="Camera3D" parent="."]\nposition = {vec(pos)}\nrotation = {vec(rot)}\nfov = {fov}\nnear = 0.025\nfar = 50.0\n'
(F/ff).write_text(fixture)
meta={'asset':'A-WALL-010','revision':'R2 recovery explicitly newly authored','new_mesh_roles':mesh,'unchanged_early_roles':orig['mesh_roles'],'new_disc_positions':dposes,'slotted_disc_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'disc_triangles':len(face),'collision_proxy_roles':cols,'scope':'Actual renderable meshes and native prefab, static architectural socket and original panel leaf. No functional hardware. No art approval. No GPU measurement.'};(N/'R2-native-roles.json').write_text(json.dumps(meta,indent=2)+'\n')
dest=host/'assets/map001/architecture/A-WALL-010/RecoveryR2';dest.mkdir(exist_ok=True,parents=True)
for p in N.iterdir():
 if p.suffix in ['.obj','.tscn','.import']:shutil.copy2(p,dest/p.name)
shutil.copy2(F/ff,host/ff);shutil.copy2(N/'R2-native-roles.json',host/'fenwick-r2-expected.json')
print(scene,mesh.keys())
