"""Native static kit, same 2 m datum as existing service wall. Collision follows the blind
niche's broad actual form, not the 10k-triangle finish. Original mesh data always separate."""
from pathlib import Path
import sys,math,json
from make_niche import profile,outline,plus,CX,CY,D,BACK
o=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'native';o.mkdir(exist_ok=True,parents=True)
base=profile(True);N=len(base);dirs=[]
def rs(which):
 a=[]
 for p,n in base:
  if which==0:xy=outline(p);z=D
  elif which==1:xy=plus(p,n,.020);z=D
  elif which==2:xy=p;z=D-.020
  elif which==3:xy=plus(p,n,-.009);z=BACK+.017
  else:xy=plus(p,n,-.026);z=BACK
  a.append((xy[0],xy[1],z))
 return a
r=[rs(k) for k in range(5)];co=[]
def tri(a,b,c):co.extend([a,c,b]) # Godot native triangle front is clockwise.
for i in range(4):
 for j in range(N):
  k=(j+1)%N;a,b,c,d=r[i][j],r[i][k],r[i+1][k],r[i+1][j];tri(a,b,c);tri(a,c,d)
for j in range(N):
 k=(j+1)%N;tri(r[-1][j],r[-1][k],(CX,CY,BACK))
 a,b=r[0][j],r[0][k];c=(*b[:2],0.);d=(*a[:2],0.);tri(a,d,c);tri(a,c,b);tri(c,d,(CX,CY,0.))
def ft(f):return ('%.7f'%f).rstrip('0').rstrip('.') if f else '0'
g='[gd_resource type="ConcavePolygonShape3D" format=3]\n\n[resource]\nbackface_collision = false\ndata = PackedVector3Array('+','.join(ft(x) for p in co for x in p)+')\n';(o/'COL_URB_ArchedExhibitionNiche_004.tres').write_text(g)
(o/'PF_URB_ArchedExhibitionNiche_004.tscn').write_text('''[gd_scene load_steps=5 format=3]
[ext_resource type="Mesh" path="SM_URB_ArchedExhibitionNiche_004.obj" id="near"]
[ext_resource type="Mesh" path="SM_URB_ArchedExhibitionNiche_004_LOD1.obj" id="far"]
[ext_resource type="Material" path="res://MAT_URB_Plaster_Painted_001.tres" id="finish"]
[ext_resource type="Shape3D" path="COL_URB_ArchedExhibitionNiche_004.tres" id="body"]

[node name="ArchedExhibitionNiche004" type="StaticBody3D"]
metadata/asset_id = "A-INT-004"
metadata/construct = "2m x 3m x .15m; rolled formed front pan with true closed base, separate continuous rear leaf. +Z public face."
collision_layer = 1
collision_mask = 0
[node name="NearPlaster" type="MeshInstance3D" parent="."]
mesh = ExtResource("near")
material_override = ExtResource("finish")
visibility_range_end = 10.0
[node name="FarPlaster" type="MeshInstance3D" parent="."]
mesh = ExtResource("far")
material_override = ExtResource("finish")
visibility_range_begin = 10.0
[node name="StaticPocketAndEnvelope" type="CollisionShape3D" parent="."]
shape = ExtResource("body")
''')
print('Original static concave surface:',len(co)//3,'triangles.')
