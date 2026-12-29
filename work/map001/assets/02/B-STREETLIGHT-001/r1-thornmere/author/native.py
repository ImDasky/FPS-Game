"""Build native Godot civilian street furniture prefab. LightSocket is deliberately inert: no Light3D, electrical design or gameplay script. Collision comes from the original exterior silhouette; no invisible solid fills the air underneath the weather hood."""
from pathlib import Path
import sys,numpy as np,math,json,shutil
from geometry import make,R,collar_axis
A=R/'production/Map001/Props/B-STREETLIGHT-001';P=R/'production';g=json.loads((R/'proof/geometry.json').read_text());(P/'project.godot').write_text('''config_version=5
[application]
config/name="Map 001 | Thornmere Passage diagnostic"
[rendering]
renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
''');roles=['enamel','zinc','black','optic','opal','reflector'];res='res://Map001/Props/B-STREETLIGHT-001/';s=[]
for t in ['Near','Far']:
 for k in roles:s.append(f'[ext_resource type="ArrayMesh" path="{res}meshes/SM_Thornmere_{k}_{t}.obj" id="M_{t}_{k}"]')
for k in roles:s.append(f'[ext_resource type="StandardMaterial3D" path="{res}materials/MAT_Thornmere_{k}.tres" id="T_{k}"]')
data={}
def convex(name,levels,phase=0,steps=12):
 arr=[(rad*math.cos(i*2*math.pi/steps+phase),y,rad*math.sin(i*2*math.pi/steps+phase))for y,rad in levels for i in range(steps)];data[name]=['ConvexPolygonShape3D',np.array(arr)/1000.]
convex('OctagonalGradeFoot',[(0,147.8),(7,159.7),(19,156.2),(50,130)],0,8);convex('TaperedLowerSocket',[(38,125),(68,125),(112,119),(198,107),(268,97),(324,88),(375,76)],0,16);convex('LongPost',[(370,68),(440,62),(670,52.8),(1360,48),(2100,44),(2770,38.9),(3100,35.5)],0,14);convex('HeadRoot',[(3080,37),(3112,43),(3130,66),(3156,65),(3189,60),(3202,91)],0,16);convex('OpticalHead',[(3202,86),(3302,140),(3433,181),(3535,189),(3556,190)],0,24)
# The original long convex hull bridged over the steep-to-gradual taper; at eye height it contacted ~5–6 mm outside the true piece. A compact 20-sided hollow-boundary skin respecting each drawn radius is correct for static public furniture. No new gameplay code.
shaft=collar_axis('Signed_shaft_taper_collision','enamel',[(0,368),(71,368),(71,382),(65,404),(61.8,436),(56,510),(52.8,670),(48,1360),(44,2100),(39,2760),(36.4,3026),(35,3098),(0,3098)],20)
sv,sf,_,_=shaft.inspect();data['LongPost']=['ConcavePolygonShape3D',sv[sf].reshape(-1,3)]
far=make('Far')
for part in far:
 if 'cradle_'in part.name and part.name.startswith('Arc_'):
  # Nine actual transverse rings preserved at design vertices; three local hulls follow the sweep and do not brick in the open sectors between arms.
  v=np.array(part.v[:9*8])/1000.
  for i,(lo,hi)in enumerate([(0,4),(3,7),(6,9)]):data[part.name+'_'+str(i)]=['ConvexPolygonShape3D',v[lo*8:hi*8]]
 elif part.name.startswith('Deep_spun'):
  v,f,_,_=part.inspect();data['HollowHoodSkin']=['ConcavePolygonShape3D',v[f].reshape(-1,3)]
for n,(t,vs)in data.items():
 ss=', '.join('%.6f, %.6f, %.6f'%tuple(row)for row in vs);s+=['',f'[sub_resource type="{t}" id="C_{n}"]',('data'if t=='ConcavePolygonShape3D'else'points')+' = PackedVector3Array('+ss+')'];
 if t=='ConcavePolygonShape3D':s+=['backface_collision = true']
s+=['','[node name="ThornmerePassagePostLight" type="Node3D"]','metadata/asset_id = "B-STREETLIGHT-001"','metadata/has_active_gameplay = false','metadata/light_style = "Civilian decorative civic post, unpowered source; optional external map lighting receiver only."','', '[node name="LightSocket" type="Marker3D" parent="."]','position = Vector3(0, 3.376, 0)','rotation_degrees = Vector3(-90, 0, 0)','gizmo_extents = 0.08']
for tier in ['Near','Far']:
 for role in roles:
  s+=['',f'[node name="{tier}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("M_{tier}_{role}")',f'material_override = ExtResource("T_{role}")','custom_aabb = AABB(-0.353, 0, -0.353, 0.706, 3.8, 0.706)',f'visibility_range_begin = {0.0 if tier=="Near"else 8.0}',f'visibility_range_end = {8.0 if tier=="Near"else 62.0}','visibility_range_fade_mode = 0']
s+=['','[node name="StreetFurnitureCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1']
for n in data:s+=['',f'[node name="{n}" type="CollisionShape3D" parent="StreetFurnitureCollision"]',f'shape = SubResource("C_{n}")']
(A/'PF_ThornmerePassageStreetLight.tscn').write_text('[gd_scene load_steps='+str(19+len(data))+' format=3]\n\n'+'\n'.join(s)+'\n');(R/'proof/prefab-collision.json').write_text(json.dumps({'scope':'Original passive civilian street furniture; static game collider, native inert Marker3D. Common bounding volume holds Near/Far for all six material nodes. No wiring, gameplay mechanics, dynamic functionality or point light.', 'shapes':{c:{'type':k,'stored_vertices':len(v)}for c,(k,v)in data.items()}},indent=2)+'\n');print('Native shape roles',len(data))
