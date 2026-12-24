"""Editable wall assembly; only original work, two verified shared material mounts. Not a whole separate game."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
w=lambda name,body:(p/name).write_text(body)
ref=lambda t,f,i:f'[ext_resource type="{t}" path="{f}" id="{i}"]\n'
names=['FrontBoard','RearBoard','NicheLiner','ClosedBack','CastSill','EndChannels'];mats=['plaster','plaster','plaster','plaster','cast','studs'];rec={}
for i,n in enumerate(names):
 rec[n]={}
 for far in ([0] if i in [1,5] else [0,1]):
  fn='SM_URB_Utility_'+n+('_LOD1' if far else '')+'_003.tres';key=n+str(far)
  w(fn,'[gd_resource type="PrimitiveMesh" load_steps=2 format=3]\n'+ref('Script','service_wall_parts.gd','mesh')+'[resource]\n'+f'resource_name = "Utility recess {n} '+('far' if far else 'near')+f'"\nscript = ExtResource("mesh")\npart = {i}\ndistant = '+('true' if far else 'false')+'\n')
  rec[n][far]=(key,fn)
w('MAT_URB_Hidden_Primed_Channel_003.tres','[gd_resource type="StandardMaterial3D" format=3]\n[resource]\nresource_name = "Matte primed steel inside reusable raw wall end, no new library material"\nalbedo_color = Color(0.28,0.30,0.30,1)\nroughness = 0.65\nmetallic = 0.07\n')
s='[gd_scene load_steps=22 format=3]\n'
for n in names:
 for k,v in rec[n].items():s+=ref('PrimitiveMesh',v[1],v[0])
s+=ref('Material','res://MAT_URB_Plaster_Painted_001.tres','plaster')+ref('Material','res://MAT_URB_Concrete_Cast_001.tres','cast')+ref('Material','MAT_URB_Hidden_Primed_Channel_003.tres','studs')
# Five solid rectangles: inside pocket does hit recessed rear, never a fake plane.
boxes=[('West',(0,0,0),(.410,3,.15)),('East',(1.670,0,0),(2,3,.15)),('Below',(.410,0,0),(1.670,1.110,.15)),('Above',(.410,1.830,0),(1.670,3,.15)),('RearInside',(.410,1.110,0),(1.670,1.830,.0423)),('SillSeat',(.410,1.110,.041),(1.670,1.135,.171))]
for n,a,b in boxes:s+=f'[sub_resource type="BoxShape3D" id="{n}"]\nsize = Vector3('+','.join(f'{y-x:.7g}' for x,y in zip(a,b))+')\n'
s+='[node name="ServiceRoomUtilityRecess003" type="Node3D"]\nmetadata/asset_id = "A-INT-003"\nmetadata/construction = "2×3×0.15 m; front socket +Z; rear z0; actual blind pocket not pass-through."\n'
for level,ff in [('Near',0),('Far',1)]:
 s+=f'[node name="{level}" type="Node3D" parent="."]\n'
 for i,n in enumerate(names):
  key=rec[n].get(ff,rec[n][0])[0];s+=f'[node name="{n}" type="MeshInstance3D" parent="{level}"]\nmesh = ExtResource("{key}")\nmaterial_override = ExtResource("{mats[i]}")\n'+('visibility_range_end = 11.0\n' if not ff else 'visibility_range_begin = 11.0\n')
s+='[node name="StaticPartition" type="StaticBody3D" parent="."]\n'
for n,a,b in boxes:s+=f'[node name="{n}" type="CollisionShape3D" parent="StaticPartition"]\nposition = Vector3('+','.join(f'{(x+y)*.5:.7g}' for x,y in zip(a,b))+f')\nshape = SubResource("{n}")\n'
w('PF_URB_ServiceRoom_Logbook_Alcove_003.tscn',s)
