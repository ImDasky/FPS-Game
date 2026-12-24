"""Author original editable native prefab, two LOD resources and compound collision for every coping role."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
def w(n,s):(p/n).write_text(s)
def ref(t,path,i):return f'[ext_resource type="{t}" path="{path}" id="{i}"]\n'
def v3(p):return ','.join(f'{v:.7g}' for v in p)
def hullpoints(i,k):
 zys=[(-.168,.003),(-.17,.076),(-.158,.094),(-.014,.1068),(.014,.1068),(.158,.094),(.17,.076),(.168,.003)]
 if k==0:ends=[lambda z:(.003,z),lambda z:(1.997,z)]
 elif i==0:ends=[lambda z:(.003,z),lambda z:(1.+z,z)]
 else:ends=[lambda z:(1.+z,z),lambda z:(1.+z,-.997)]
 return [v3((fc(z)[0],y,fc(z)[1])) for fc in ends for z,y in zys]
w('MAT_URB_Recessed_Movement_Joint_002.tres','[gd_resource type="StandardMaterial3D" format=3]\n[resource]\nresource_name = "Recessed dry mineral-gray joint fill: nonmetallic, visually secondary"\nalbedo_color = Color(0.18, 0.17, 0.152, 1)\nroughness = 0.83\nmetallic = 0.0\n')
for k,name in enumerate(['Straight','Corner','Joint']):
 for far in [0,1]:
  q=name+('_LOD1' if far else '')
  w('SM_URB_Coping_'+q+'_002.tres','[gd_resource type="PrimitiveMesh" load_steps=2 format=3]\n'+ref('Script','cast_coping_mesh.gd','shape')+'[resource]\n'+f'resource_name = "Original coping {q}"\nscript = ExtResource("shape")\nkind = {k}\ndistant = {str(bool(far)).lower()}\nscan_phase = Vector2({0.27 if k==1 else 0}, {0.18 if k==1 else 0})\n')
 materials='res://MAT_URB_Concrete_Cast_001.tres' if k<2 else 'MAT_URB_Recessed_Movement_Joint_002.tres'
 cols=0 if k==2 else k+1
 s=f'[gd_scene load_steps={4+cols} format=3]\n'+ref('PrimitiveMesh',f'SM_URB_Coping_{name}_002.tres','near')+ref('PrimitiveMesh',f'SM_URB_Coping_{name}_LOD1_002.tres','far')+ref('Material',materials,'finish')
 for i in range(cols):
  s+=f'[sub_resource type="ConvexPolygonShape3D" id="h{i}"]\nmargin = 0.001\npoints = PackedVector3Array('+', '.join(hullpoints(i,k))+')\n'
 s+=f'[node name="Coping_{name}" type="Node3D"]\n[node name="Near" type="MeshInstance3D" parent="."]\nmesh = ExtResource("near")\nmaterial_override = ExtResource("finish")\nvisibility_range_end = 10.0\n[node name="Far" type="MeshInstance3D" parent="."]\nmesh = ExtResource("far")\nmaterial_override = ExtResource("finish")\nvisibility_range_begin = 10.0\n'
 if cols:
  s+='[node name="StaticCapability" type="StaticBody3D" parent="."]\n'
  for i in range(cols):s+=f'[node name="Section{i}" type="CollisionShape3D" parent="StaticCapability"]\nshape = SubResource("h{i}")\n'
 w(f'PF_URB_Cast_Coping_{name}_002.tscn',s)
a='[gd_scene load_steps=4 format=3]\n'
for tag in ['Straight','Corner','Joint']:a+=ref('PackedScene',f'PF_URB_Cast_Coping_{tag}_002.tscn',tag)
a+='[node name="CastCoping2mCornerAssembly" type="Node3D"]\n'
for n,tag,pos,r in [('WestRun','Straight',(0,0,0),False),('JointA','Joint',(2,0,0),False),('ReturnedCasting','Corner',(2,0,0),False),('JointB','Joint',(3,0,-1),True),('SouthRun','Straight',(3,0,-1),True)]:
 a+=f'[node name="{n}" parent="." instance=ExtResource("{tag}")]\nposition = Vector3({v3(pos)})\n'
 if r:a+='rotation = Vector3(0,1.5707963267948966,0)\n'
w('PF_URB_Coping_Joined_Roof_Art_002.tscn',a)
