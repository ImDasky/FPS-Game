"""Build new reusable native scene and high-level physical collision, preserving real cable passage, independent supports, original project-material references and explicit LOD ranges. Native host donor paths are verified separately."""
from pathlib import Path
import math,json
import numpy as np
from geometry import H,guide_angles,ellipse,rounded_hit,centre
r=Path(__file__).resolve().parents[1];P=r/'production';A=P/'Map001/Props/C-TABLE-005';A.mkdir(parents=True,exist_ok=True);URI='res://Map001/Props/C-TABLE-005/'
def save(p,s):p.write_text(s.strip()+'\n')
def ext(typ,path,k):return f'[ext_resource type="{typ}" path="{path}" id="{k}"]'
def V(xyz):return ','.join('%.7f'%float(q)for q in xyz)
save(A/'MAT_Elsen_WritingSurface.tres','''[gd_resource type="StandardMaterial3D" load_steps=4 format=3]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-005/textures/Elsen_PressedSheet_BaseColor.png" id="c"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-005/textures/Elsen_PressedSheet_NormalGL.png" id="n"]
[ext_resource type="Texture2D" path="res://Map001/Props/C-TABLE-005/textures/Elsen_PressedSheet_ARH.png" id="p"]
[resource]
resource_name = "Elsen / integral sage sheet; 0.420m calibrated grain field"
albedo_texture = ExtResource("c")
roughness = 1.0
roughness_texture = ExtResource("p")
roughness_texture_channel = 1
metallic = 0.0
ao_enabled = true
ao_texture = ExtResource("p")
ao_texture_channel = 0
normal_enabled = true
normal_scale = 0.85
normal_texture = ExtResource("n")
texture_filter = 5
''')
roles={'wood':'res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres','edge':'res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres','top':URI+'MAT_Elsen_WritingSurface.tres','paint':'res://Map001/Props/C-TABLE-004/MAT_Tressa_R2_frame.tres','polymer':'res://Map001/Props/C-TABLE-004/MAT_Tressa_R2_rubber.tres','zinc':'res://Map001/Props/C-TABLE-004/MAT_Tressa_R2_zinc.tres'}
mats={p:f'f{i}'for i,p in enumerate(dict.fromkeys(roles.values()))};ex=[ext('Material',p,k)for p,k in mats.items()]
for lv in ['Near','Far']:
 for role in roles:ex.append(ext('ArrayMesh',URI+'meshes/SM_Elsen_'+role+'_'+lv+'.obj',lv+role))
# Low-complexity static ray/movement proxy uses a through-bored solid slab, not one BoxShape over a painted circle.
a=guide_angles(0,0,559.6,319.6,19.6,2,H,28);inn=[ellipse(H,27.6,15.28,t)for t in a];out=[rounded_hit(H,(0,0),559.6,319.6,19.6,t)for t in a]
def g(xz,y):return np.array([xz[0],y,xz[1]])/1000
tri=[]
def quad(a,b,c,d):
 tri.extend((a,b,c,a,c,d))
for i,angle in enumerate(a):
 j=(i+1)%len(a);ot,oo,oo0,ot0=g(out[i],735),g(out[j],735),g(out[j],710),g(out[i],710)
 it,ii,ii0,it0=g(inn[i],735),g(inn[j],735),g(inn[j],710),g(inn[i],710)
 quad(ot,oo,ii,it);quad(ot0,it0,ii0,oo0);quad(ot,ot0,oo0,oo);quad(it,ii,ii0,it0)
sub=['[sub_resource type="ConcavePolygonShape3D" id="bored"]\nbackface_collision = true\ndata = PackedVector3Array('+','.join(V(v)for v in tri)+')'];caps=[('BoredWritingSlab','bored')]
# Four real canted steel legs together with original physical pads. Dedicated stiff upper rail/fittings proxy per trestle.
for side in [-1,1]:
 for direct in [-1,1]:
  mid0=centre(side,230*direct,0);mid1=centre(side,200*direct,657);vv=[]
  for c in (mid0,mid1):
   for dx,dz in [(-17,-13),(17,-13),(17,13),(-17,13)]:vv.append((c+[dx,0,dz])/1000)
  k=f'canted_{side}_{direct}'.replace('-','n');sub.append('[sub_resource type="ConvexPolygonShape3D" id="'+k+'"]\npoints = PackedVector3Array('+','.join(V(v)for v in vv)+')');caps.append((k,k))
 pts=[];x=side*406
 for dx in (-17,17):
  for y,z in ((646,-214),(680,-209),(705,-154),(705,154),(680,209),(646,214),(648,184),(679,145),(679,-145),(648,-184)):
   pts.append(np.array([x+dx,y,z])/1000)
 # Split the ergonomic U into two shoulders and a rail rather than filling the entire knee region.
 k='crown_'+str(side).replace('-','n');sub.append('[sub_resource type="BoxShape3D" id="'+k+'"]\nsize = Vector3(0.034,0.032,0.380)');caps.append((k,k,(side*.406,.690,0.)))
 for sg in [-1,1]:
  corner=[];q=[(632,216),(656,217),(691,204),(704,169),(704,145),(679,147),(667,179),(638,185)]
  for dx in (-17,17):
   for y,z in q:corner.append(np.array([side*406+dx,y,sg*z])/1000)
  k=f'elbow_{side}_{sg}'.replace('-','n');sub.append('[sub_resource type="ConvexPolygonShape3D" id="'+k+'"]\npoints = PackedVector3Array('+','.join(V(v)for v in corner)+')');caps.append((k,k))
# Three deliberately limited static proxies support broad movement/collision at the open basket.
# Wire-sized gaps remain real visible triangles; cable ingress and open above-volume remain unobstructed.
for k,center,span in [('tray_bottom',(.00925,.65555,-.2096),(.588,.0044,.0616)),('tray_back',(.00925,.68020,-.2404),(.5885,.0045,.0045)),('tray_front',(.00925,.68020,-.1788),(.5885,.0045,.0045))]:
 sub.append('[sub_resource type="BoxShape3D" id="'+k+'"]\nsize = Vector3('+V(span)+')');caps.append((k,k,center))
nodes=['[node name="ElsenCompactWritingDesk" type="Node3D"]\nmetadata/asset_id = "C-TABLE-005"\nmetadata/scale_m = Vector3(1.120,0.73692,0.640)\nmetadata/clear_worktop_y_m = 0.735\nmetadata/front = "+Z"\nmetadata/cable_opening = "Real full-depth bore; native cap does not block cable aperture."\nmetadata/native_proof_limit = "No live map or target GPU performance certified."']
for lv in ['Near','Far']:
 for role,m in roles.items():
  nodes.append(f'[node name="{lv}_{role}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{lv}{role}")\nmaterial_override = ExtResource("{mats[m]}")\nvisibility_range_begin = {0 if lv=="Near"else 5}.0\nvisibility_range_end = {5 if lv=="Near"else 40}.0\nvisibility_range_fade_mode = 0')
nodes.append('[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0')
for n,k,*pos in caps:
 nodes.append(f'[node name="{n}" type="CollisionShape3D" parent="StaticMovement"]\nshape = SubResource("{k}")'+ ('\nposition = Vector3('+V(pos[0])+')' if pos else ''))
save(A/'PF_ElsenWritingTable.tscn','[gd_scene load_steps='+str(1+len(ex)+len(sub))+' format=3]\n\n'+'\n'.join(ex)+'\n\n'+'\n\n'.join(sub)+'\n\n'+'\n\n'.join(nodes))
save(P/'project.godot','''config_version=5
[application]
config/name="Map001 Elsen isolated native verification"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
