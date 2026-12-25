from pathlib import Path
p=Path(__file__).resolve().parent/'native';parts=['Bottom','Right','Top','Left','FaceAprons','Seal']
for i,n in enumerate(parts):
 for far in [0,1]:
  flags=('_LOD1' if far else '')
  (p/('SM_URB_Picture_'+n+flags+'_001.tres')).write_text('[gd_resource type="PrimitiveMesh" load_steps=2 format=3]\n[ext_resource type="Script" path="window_frame_mesh.gd" id="source"]\n[resource]\nscript = ExtResource("source")\npart = %d\ndistant = %s\n'%(i,'true' if far else 'false'))
h=['[gd_scene load_steps=28 format=3]','[ext_resource type="Material" path="res://assets/map001/architecture/A-DOOR_FRAME-002/material/MAT_Frame_Powder.tres" id="Body"]','[ext_resource type="Material" path="MAT_URB_Window_Seal_001.tres" id="Bead"]']
for n in parts:
 for i in [0,1]:
  h+=['[ext_resource type="PrimitiveMesh" path="SM_URB_Picture_%s%s_001.tres" id="%s%d"]'%(n,'_LOD1' if i else '',n,i)]
W,H=1.248,1.224
def vec(q):return 'Vector3('+','.join('%.8f'%float(a) for a in q)+')'
caps=[]
for j,(z0,z1,dm) in enumerate([(.029,.0623,.0512),(.0623,.0777,.033),(.0777,.1005,.0513)]):
 dd=dm-.002
 for id,ss,pos in [('Sill',(W-.004,dd,z1-z0),(W*.5,.002+dd*.5,(z0+z1)*.5)),('Head',(W-.004,dd,z1-z0),(W*.5,H-.002-dd*.5,(z0+z1)*.5)),('Left',(dd,H-2*dm,z1-z0),(.002+dd*.5,H*.5,(z0+z1)*.5)),('Right',(dd,H-2*dm,z1-z0),(W-.002-dd*.5,H*.5,(z0+z1)*.5))]:
  tag=id+str(j);h+=['[sub_resource type="BoxShape3D" id="'+tag+'"]','size='+vec(ss)];caps.append((tag,pos))
h+=['[node name="RecessedFourMiterPictureFrame001" type="Node3D"]','metadata/asset_id="A-WINDOW_FRAME-001"','metadata/datum="Lower left rough window. +Y up, +Z exterior. Rough W1248 H1224mm, detached opening, no owned glazing."']
for i,key in enumerate(['Near','Far']):
 h+=['[node name="'+key+'" type="Node3D" parent="."]']
 for n in parts:h+=['[node name="'+n+'" type="MeshInstance3D" parent="'+key+'"]','mesh=ExtResource("'+n+str(i)+'")','material_override=ExtResource("'+('Bead' if n=='Seal' else 'Body')+'")','visibility_range_'+('begin' if i else 'end')+'=10.0']
h+=['[node name="FrameOnly" type="StaticBody3D" parent="."]','collision_layer=1','collision_mask=0']
for tag,pos in caps:h+=['[node name="'+tag+'" type="CollisionShape3D" parent="FrameOnly"]','position='+vec(pos),'shape=SubResource("'+tag+'")']
(p/'PF_URB_Recessed_Four_Mitre_Window_001.tscn').write_text('\n'.join(h)+'\n')
