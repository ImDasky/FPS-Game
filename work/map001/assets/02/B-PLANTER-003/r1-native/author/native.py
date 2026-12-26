"""Generates a single instanced inert native prefab and an explicitly simplified but hollow two-shell static collision form."""
from pathlib import Path
import importlib.util,json,hashlib,math,numpy as np
R=Path(__file__).resolve().parents[1];P=R/'production';a=P/'Map001/Props/B-PLANTER-003';URI='res://Map001/Props/B-PLANTER-003/'
spec=importlib.util.spec_from_file_location('ostra_source',Path(__file__).parent/'mesh.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def save(f,s):f.write_text(s.strip()+'\n')
def ext(typ,path,id):return f'[ext_resource type="{typ}" path="{path}" id="{id}"]\n'
mat='[gd_resource type="StandardMaterial3D" load_steps=4 format=3]\n\n'
for c in ['BaseColor','Roughness','NormalGL']:mat+=ext('Texture2D',URI+'textures/Ostra_Ceramic_'+c+'.png',c)
mat+='''
[resource]
resource_name = "Ostra · restrained brush glaze, inner glaze and dry stoneware"
albedo_texture = ExtResource("BaseColor")
roughness_texture = ExtResource("Roughness")
roughness_texture_channel = 0
normal_enabled = true
normal_scale = 0.70
normal_texture = ExtResource("NormalGL")
metallic = 0.0
texture_filter = 5
texture_repeat = false
''';save(a/'MAT_OstraCeramic.tres',mat)
coords=[];N=24;stats={}
for nm,p,idx in [('pot',m.pot,[0,3,4,6,7,9,14,18,22,25,30,34,38,42,47,51,54,56,58]),('saucer',m.sau,[0,3,5,6,8,11,14,18,22,25,26,27,28,29,31])]:
 rings=[];before=len(coords)
 for i in idx:
  r,y=p[i];rings.append([m.vert(r,y,2*math.pi*k/N,nm)for k in range(1 if r<=0 else N)])
 for j in range(len(rings)if nm=='pot'else len(rings)-1):
  lo=rings[j];hi=rings[(j+1)%len(rings)]
  for i in range(N):
   k=i+1;A=lo[i%len(lo)];B=lo[k%len(lo)];C=hi[k%len(hi)];D=hi[i%len(hi)]
   for z in [[A,B,C],[A,C,D]]:
    if np.linalg.norm(np.cross(z[1]-z[0],z[2]-z[0]))>1.e-12:coords.extend(z)
 stats[nm]=(len(coords)-before)//3
coll='[gd_resource type="ConcavePolygonShape3D" format=3]\n\n[resource]\nresource_name = "Ostra 24-sector static hollow pot and saucer collision"\nbackface_collision = true\ndata = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(z) for z in coords)+')\n';save(a/'COL_Ostra_StaticHollow.tres',coll)
sc='[gd_scene load_steps=5 format=3]\n\n'+ext('ArrayMesh',URI+'meshes/SM_OstraBasinAndSaucer_Near.obj','n')+ext('ArrayMesh',URI+'meshes/SM_OstraBasinAndSaucer_Far.obj','f')+ext('Material',URI+'MAT_OstraCeramic.tres','m')+ext('Shape3D',URI+'COL_Ostra_StaticHollow.tres','col')+'''
[node name="OstraCourtyardPlanter" type="Node3D"]
metadata/asset_id = "B-PLANTER-003"
metadata/scope = "Intact unplanted static courtyard stoneware. No vegetation, pickup, destruction or fluid simulation."
[node name="Near" type="MeshInstance3D" parent="."]
mesh = ExtResource("n")
material_override = ExtResource("m")
visibility_range_end = 6.5
visibility_range_end_margin = 0.25
[node name="Far" type="MeshInstance3D" parent="."]
mesh = ExtResource("f")
material_override = ExtResource("m")
visibility_range_begin = 6.5
visibility_range_begin_margin = 0.25
visibility_range_end = 35.0
visibility_range_end_margin = 1.0
[node name="StaticMovement" type="StaticBody3D" parent="."]
collision_layer = 1
collision_mask = 0
[node name="HollowPotAndSaucer" type="CollisionShape3D" parent="StaticMovement"]
shape = ExtResource("col")
''';save(a/'PF_OstraCourtyardPlanter.tscn',sc)
save(P/'project.godot','''config_version=5
[application]
config/name="Map001 Ostra courtyard ceramic - detached"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
(R/'proof/native-collision-source.json').write_text(json.dumps({'fixture':'One static two-sided reduced concave shape, preserves true central hole/body hollow/saucer form. Exactly 24 angular sectors, no fill across lip. No rigidbody, no real engineering rating.','triangles':stats,'total':sum(stats.values()),'shape_sha256':hashlib.sha256((a/'COL_Ostra_StaticHollow.tres').read_bytes()).hexdigest()},indent=2)+'\n')
