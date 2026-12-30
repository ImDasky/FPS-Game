"""New diagnostic distant skyline placement made ONLY from exact original reusable Godot facade/ceiling bodies.
Original J-DISTANT_BUILDING-001 historical files unavailable; this is not a replacement for that production asset.
Fixture never edits actual original source or existing game layout."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
wall='res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn'
cap='res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn'
s='''[gd_scene format=3]
[ext_resource type="PackedScene" path="'''+wall+'''" id="w"]
[ext_resource type="PackedScene" path="'''+cap+'''" id="c"]
[node name="OriginalModuleDistantDiagnostic" type="Node3D"]
metadata/scope="New diagnostic placement only. Exact original architecture bodies, not the missing historical J-DISTANT_BUILDING-001. Original modules are never edited."
'''
rows=[]
def add(id,kind,x,y,z,yaw):
 global s
 rows.append({'id':id,'kind':kind,'x':x,'y':y,'z':z,'yaw':yaw})
 s+=f'[node name="{id}" parent="." instance=ExtResource("{kind}")]\nposition=Vector3({x:.6f},{y:.6f},{z:.6f})\nrotation=Vector3(0,{yaw:.9f},0)\n'
# Two distant bodies differing in footprint, elevation, distance. Native Far geometry is resolved by actual camera distance.
for group,x,z,levels,width,depth in [('NearAnnex',-8.,-42.,3,8.,4.),('FarAnnex',2.,-51.,4,8.,4.)]:
 for storey in range(levels):
  y=3.*storey
  for i in range(int(width/4)):
   add(f'{group}_F_{storey}_{i}','w',x+4*i,y,z,0.)
   add(f'{group}_B_{storey}_{i}','w',x+width-4*i,y,z-depth,3.141592653589793)
  for i in range(int(depth/4)):
   add(f'{group}_L_{storey}_{i}','w',x,y,z-4*i,1.5707963267948966)
   add(f'{group}_R_{storey}_{i}','w',x+width,y,z-depth+4*i,-1.5707963267948966)
 for i in range(int(width/4)):
  add(f'{group}_DiagnosticCap_{i}','c',x+4*i,3.*levels,z-depth,0.)
s+='''[node name="StreetEye" type="Camera3D" parent="."]
position=Vector3(0,1.62,1.5)
fov=27.0
near=0.03
far=140.0
current=true
[node name="OffAxisEye" type="Camera3D" parent="."]
position=Vector3(-7.2,1.62,2.75)
fov=27.0
near=0.03
far=140.0
current=false
'''
(r/'receiver/skyline.tscn').write_text(s)
(r/'source/skyline-placement.json').write_text(json.dumps({'scope':'New diagnostic placement of real original Ridgemere Far modules and actual Merrin ceiling donor as test caps, not production roof and not recovered original J-DISTANT_BUILDING-001. Original scenes/meshes/materials unchanged.','frontage_scene':wall,'test_cap_scene':cap,'actual_original_asset_ids':['A-WALL-007','A-CEILING-002'],'rows':rows},indent=2)+'\n')
