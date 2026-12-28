"""Build an editable first-person inspection of the real R1.2 wall with catalogued Map001 dependencies.
No fabricated room box: align actual Rowan bays, Merrin ceiling, current facade and original R4 sidewalk.
This is a diagnostic assembly, not a completed building or a multiplayer performance certification."""
from pathlib import Path
import json,sys,os,shutil,hashlib,math
r,host,walk,rowan,ceiling=map(Path,sys.argv[1:]);deps=[]
def cp(p,rel):
 d=host/rel;d.parent.mkdir(parents=True,exist_ok=True);ch=hashlib.sha256(p.read_bytes()).hexdigest()
 if d.exists():assert hashlib.sha256(d.read_bytes()).hexdigest()==ch,(p,rel)
 else:
  tmp=d.with_suffix(d.suffix+'.source_temp');shutil.copyfile(p,tmp);tmp.replace(d)
 deps.append({'path':rel,'sha256':ch,'bytes':p.stat().st_size})
for k in ['D-SIDEWALK-001.tscn','D-SIDEWALK-001-Near.glb','D-SIDEWALK-001-Far.glb','sidewalk_lod.gd','MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Sidewalk_Joint.tres']:cp(walk/k,k)
for slo in ['assets/map001/architecture/A-FLOOR-001','assets/map001/shared/materials/RowanParquet']:
 for f in sorted((rowan/slo).iterdir()):
  if f.is_file() and f.suffix!='.uid':cp(f,slo+'/'+f.name)
for f in sorted(ceiling.iterdir()):
 if f.suffix in ('.tscn','.tres','.obj','.import'):cp(f,'assets/map001/architecture/A-CEILING-002/'+f.name)
sz=['[gd_scene format=3]','[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn" id="wall"]',
'[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn" id="floor"]',
'[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn" id="ceiling"]',
'[ext_resource type="PackedScene" path="res://D-SIDEWALK-001.tscn" id="walk"]',
'[sub_resource type="ProceduralSkyMaterial" id="skyshader"]','sky_top_color = Color(0.35,0.48,0.66,1)','sky_horizon_color = Color(0.70,0.76,0.79,1)','ground_horizon_color = Color(0.60,0.59,0.53,1)','ground_bottom_color = Color(0.23,0.22,0.2,1)',
'[sub_resource type="Sky" id="sky"]','sky_material = SubResource("skyshader")','[sub_resource type="Environment" id="env"]','background_mode = 2','sky = SubResource("sky")','ambient_light_source = 3','ambient_light_energy = 0.46','tonemap_mode = 2','[node name="RidgemereRoomStudy" type="Node3D"]',
'metadata/scope = "Real architecture receiver study, not a separately counted asset. Each wall holds closed double hung lights. No GPU or match acceptance implied."','[node name="Daylight" type="WorldEnvironment" parent="."]','environment = SubResource("env")']
def sub(name,role,xyz,yrot=0):
 sz.extend([f'[node name="{name}" parent="." instance=ExtResource("{role}")]','position = Vector3('+','.join(map(str,xyz))+')',f'rotation = Vector3(0,{yrot},0)'])
for nm,pos,ang in [('Front',(0,0,0),0),('WestExtension',(-4,0,0),0),('Back',(4,0,-4),math.pi),('Left',(0,0,-4),-math.pi/2),('Right',(4,0,0),math.pi/2)]:sub(nm,'wall',pos,ang)
for x in [0,2]:
 for z in [-4,-2]:sub('Rowan'+str(x)+str(-z),'floor',(x,0,z))
sub('MerrinActualCeiling','ceiling',(0,3.,-4.));sub('Sidewalk','walk',(0,-.10,.05),-math.pi/2);sub('NeighbourSidewalk','walk',(-4,-.10,.05),-math.pi/2)
# Basic scene orientation only, with explicit reproducible metric first-person positions. Directional source
# points original near-southwest direction; maintain production game settings in the actual main project.
def orient(parent,name,p,t,lamp):
 dx=t[0]-p[0];dy=t[1]-p[1];dz=t[2]-p[2];yaw=math.atan2(-dx,-dz);pitch=math.atan2(dy,math.hypot(dx,dz))
 sz.extend([f'[node name="{name}" type="{lamp}" parent="{parent}"]','position = Vector3('+','.join(map(str,p))+')',f'rotation = Vector3({pitch},{yaw},0)'])
orient('.','ExteriorSun',(-.52,3.35,2.09),(1.8,1.4,.12),'DirectionalLight3D');sz+=['light_color = Color(1,0.9,0.78,1)','light_energy = 1.08','shadow_enabled = true','directional_shadow_max_distance = 18']
sz+=['[node name="RoomReturn" type="OmniLight3D" parent="."]','position = Vector3(3.12,2.34,-2.65)','light_color = Color(1,0.805,0.65,1)','light_energy = 0.9','omni_range = 3.6','shadow_enabled = true']
for k,p,t in [('PlayerStreet',(.68,1.60,2.10),(1.99,1.63,.12)),('PlayerInside',(2.54,1.54,-1.76),(1.95,1.61,.12)),('SillDetail',(1.91,.748,.487),(1.39,.916,.285))]:
 orient('.',k,p,t,'Camera3D');sz+=['fov = 47','near = 0.025','far = 64','current = '+('true' if k=='PlayerStreet' else 'false')]
nm='PF_RidgemereActualStreetInspection_007.tscn';sc='\n'.join(sz)+'\n';(r/'fixtures'/nm).write_text(sc);(host/nm).write_text(sc)
(r/'checks/inspection-room-actual-dependencies.json').write_text(json.dumps({'scope':'Genuine runtime dependencies used by the optional inspection scene; primary asset needs only its own dependencies. Source GLBs are referenced, never directly written to ordinary Git by this handoff.','actual_native_files':deps},indent=2)+'\n')
