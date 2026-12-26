from pathlib import Path
root=Path(__file__).resolve().parents[1];P=root/'production';a=P/'Map001/Props/C-SHELVING-002';URI='res://Map001/Props/C-SHELVING-002/'
def ext(t,path,id):return '[ext_resource type="'+t+'" path="'+path+'" id="'+id+'"]\n'
def save(p,s):p.write_text(s.strip()+'\n')
mat='[gd_resource type="StandardMaterial3D" load_steps=5 format=3]\n\n'
for k in ['BaseColor','NormalGL','Metallic','Roughness']:mat+=ext('Texture2D',URI+'textures/Marin_Frame_'+k+'.png',k)
mat+='''
[resource]
resource_name = "Marin, three metal frame & setting roles"
albedo_texture = ExtResource("BaseColor")
normal_enabled = true
normal_texture = ExtResource("NormalGL")
metallic = 1.0
metallic_texture = ExtResource("Metallic")
metallic_texture_channel = 0
roughness_texture = ExtResource("Roughness")
roughness_texture_channel = 0
texture_repeat = false
texture_filter = 4
''';save(a/'MAT_MarinFrame.tres',mat)
sc='[gd_scene load_steps=14 format=3]\n\n'
for lod in ['Near','Far']:
 for role in ['wood','steel']:sc+=ext('ArrayMesh',URI+'meshes/SM_Marin_'+role+'_'+lod+'.obj',lod+role)
sc+=ext('Material','res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres','w')+ext('Material',URI+'MAT_MarinFrame.tres','s')
defs={'deck_low':(1.090,.018,.376),'deck_middle':(1.090,.018,.294),'deck_upper':(1.090,.018,.159),'rear':(.025,1.04,.025),'heel':(.028,.285,.027),'rail_low':(.027,.013,.430),'incline_low':(.026,.335,.025),'incline_high':(.026,.465,.024),'top_rail':(.026,.226,.024)}
for key,v in defs.items():sc+=f'\n[sub_resource type="BoxShape3D" id="{key}"]\nsize = Vector3({v[0]}, {v[1]}, {v[2]})\n'
sc=sc.replace('load_steps=14','load_steps='+str(1+6+len(defs)))
sc+='\n[node name="MarinSteppedDisplay" type="Node3D"]\nmetadata/asset_id = "C-SHELVING-002"\nmetadata/use = "Static retail display, no pickup or load claim"\n'
for lod in ['Near','Far']:
 for role,m in [('wood','w'),('steel','s')]:
  n=lod+role;sc+=f'\n[node name="{n}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{n}")\nmaterial_override = ExtResource("{m}")\nvisibility_range_{"end"if lod=="Near"else"begin"} = 15.0\nvisibility_range_{"end"if lod=="Near"else"begin"}_margin = 0.40\n'
sc+='\n[node name="StaticMovement" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
def shape(n,k,v,angle=None):
 return f'\n[node name="{n}" type="CollisionShape3D" parent="StaticMovement"]\nposition = Vector3({v[0]}, {v[1]}, {v[2]})\n'+(f'rotation = Vector3({angle}, 0, 0)\n'if angle is not None else'')+f'shape = SubResource("{k}")\n'
for tier,(y,lo,hi)in enumerate([(.205,-.165,.211),(.515,-.164,.130),(.826,-.164,-.005)]):sc+=shape(['LowerDeck','MiddleDeck','UpperDeck'][tier],['deck_low','deck_middle','deck_upper'][tier],(0,y+.0089,(lo+hi)/2))
for sx,side in[(-1,'W'),(1,'E')]:
 x=sx*.558
 for label,k,v,t in [('Rear','rear',(x,.520,-.193),None),('Heel','heel',(x,.1425,.227),None),('BaseReturn','rail_low',(x,.063,.0215),None),('FrontLow','incline_low',(x,.468,.156),-.355),('FrontHigh','incline_high',(x,.797,.012),-.424),('Crown','top_rail',(x,.994,-.076),-.39)]:
  sc+=shape(side+label,k,v,t)
save(a/'PF_MarinDisplay.tscn',sc)
save(P/'project.godot','''config_version=5
[application]
config/name="Map001 Marin department shelving - detached host"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
[threading]
worker_pool/max_threads=2''')
