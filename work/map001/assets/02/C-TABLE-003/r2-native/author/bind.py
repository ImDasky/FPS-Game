from pathlib import Path
root=Path(__file__).resolve().parents[1];q=root/'production';t=q/'Map001/Props/C-TABLE-003';uri='res://Map001/Props/C-TABLE-003/'
def ext(typ,path,key):return f'[ext_resource type="{typ}" path="{uri}{path}" id="{key}"]\n'
def write(p,s):p.write_text(s.strip()+'\n')
wood='[gd_resource type="ShaderMaterial" load_steps=6 format=3]\n\n'+ext('Shader','MAT_SellaWood.gdshader','sh')
for key,name in [('face_color','Wood092_Color'),('face_rough','Wood092_Roughness'),('face_normal','Wood092_NormalGL'),('end_color','Sella_original_endcut')]:wood+=ext('Texture2D','textures/'+name+'.png',key)
wood+='\n[resource]\nshader = ExtResource("sh")\n'+''.join(f'shader_parameter/{k} = ExtResource("{k}")\n'for k in ['face_color','face_rough','face_normal','end_color']);write(t/'MAT_SellaWood.tres',wood)
trim='[gd_resource type="StandardMaterial3D" load_steps=5 format=3]\n\n'+''.join(ext('Texture2D','textures/Sella_fittings_'+c+'.png',c)for c in ['BaseColor','Roughness','NormalGL','Metallic'])+'''
[resource]
albedo_texture = ExtResource("BaseColor")
roughness_texture = ExtResource("Roughness")
roughness_texture_channel = 0
normal_enabled = true
normal_texture = ExtResource("NormalGL")
metallic = 1.0
metallic_texture = ExtResource("Metallic")
metallic_texture_channel = 0
texture_repeat = false
texture_filter = 4
''';write(t/'MAT_SellaFittings.tres',trim)
sc='[gd_scene load_steps=15 format=3]\n\n'
for lab in ['Near','Far']:
 for role in ['wood','fitting']:sc+=ext('ArrayMesh',f'meshes/SM_Sella_{role}_{lab}.obj',lab+role)
sc+=ext('Material','MAT_SellaWood.tres','wm')+ext('Material','MAT_SellaFittings.tres','fm')
sc+='\n[sub_resource type="BoxShape3D" id="topt"]\nsize = Vector3(0.975,0.024,0.330)\n\n[sub_resource type="BoxShape3D" id="apron"]\nsize = Vector3(0.850,0.12,0.252)\n\n[sub_resource type="BoxShape3D" id="leg"]\nsize = Vector3(0.028,0.64,0.030)\n\n[sub_resource type="BoxShape3D" id="rear"]\nsize = Vector3(0.850,0.027,0.019)\n\n[node name="SellaConsole" type="Node3D"]\n'
sc=sc.replace('load_steps=15','load_steps=11')
for lab in ['Near','Far']:
 for role in ['wood','fitting']:
  key=lab+role;sc+=f'\n[node name="{key}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{key}")\nmaterial_override = ExtResource("{"wm"if role=="wood"else"fm"}")\n'
  prop='end'if lab=='Near'else'begin';sc+=f'visibility_range_{prop} = 13.5\nvisibility_range_{prop}_margin = 0.35\n'
sc+='\n[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
def shape(name,id,pos):
 return f'\n[node name="{name}" type="CollisionShape3D" parent="StaticMovement"]\nposition = Vector3({pos[0]}, {pos[1]}, {pos[2]})\nshape = SubResource("{id}")\n'
for sx in [-1,1]:
 for sz in [-1,1]:sc+=shape('Stile'+('W'if sx<0 else'E')+('F'if sz>0 else'B'),'leg',(sx*.432, .320,sz*.122))
sc+=shape('WorkingTop','topt',(0,.7875,0))+shape('DrawerFrame','apron',(0,.716,0))+shape('RearStretcher','rear',(0,.243,-.1228))
write(t/'PF_SellaConsole.tscn',sc)
write(q/'project.godot','''config_version=5
[application]
config/name="Map001 Sella vestibule console · detached"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
