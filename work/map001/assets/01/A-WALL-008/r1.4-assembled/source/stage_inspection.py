"""Build one actual, dependency-resolved 4x4m residential receiving room with a useable street portal.
Source roots are arguments supplied by the developer. Only selected native resource dependencies are
copied; no wildcard import of an external project or private editor cache and no changed stock assets."""
from pathlib import Path,PurePosixPath
import sys,os,re,shutil,hashlib,json,math
w,ridge,stone,door,prior,desk,chair,host=map(Path,sys.argv[1:]);assert not host.exists();host.mkdir(parents=True)
def fmt(p):return ','.join(str(v) for v in p)
texts=['[gd_scene format=3]']
parts={'entrance':'assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn','sash':'assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn','interior':'assets/map001/architecture/A-INT-003/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn','floor':'assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Baked_2m_001.tscn','ceiling':'assets/map001/architecture/A-CEILING-002/PF_URB_MerrinRoundServiceCeiling_002.tscn','walk':'D-SIDEWALK-001.tscn','desk':'Map001/Props/C-TABLE-005/PF_ElsenWritingTable.tscn','chair':'Map001/Props/C-CHAIR-003/PF_IdraOccasionalChair.tscn'}
for k,pp in parts.items():texts.append(f'[ext_resource type="PackedScene" path="res://{pp}" id="{k}"]')
texts+=['[sub_resource type="ProceduralSkyMaterial" id="skymat"]','sky_top_color = Color(.37,.49,.67,1)','sky_horizon_color = Color(.70,.75,.79,1)','ground_horizon_color = Color(.62,.59,.55,1)','ground_bottom_color = Color(.25,.22,.19,1)','[sub_resource type="Sky" id="sky"]','sky_material = SubResource("skymat")','[sub_resource type="Environment" id="env"]','background_mode = 2','sky = SubResource("sky")','ambient_light_source = 3','ambient_light_energy = .39','tonemap_mode = 2','[node name="WicklowStreetAndEntryRoom" type="Node3D"]','metadata/scope = "Map001 actual Wicklow open entrance with adjacent actual Ridgemere, two inner alcove walls, original furnishing and authored ceiling/floors. Diagnostic street/room, not separately counted, not a published map or a team-match test."','[node name="World" type="WorldEnvironment" parent="."]','environment = SubResource("env")']
def sub(n,k,p,y=0):texts.extend([f'[node name="{n}" parent="." instance=ExtResource("{k}")]','position = Vector3('+fmt(p)+')','rotation = Vector3(0,'+str(y)+',0)'])
sub('PrimaryEntrance','entrance',(0,0,0));sub('StreetNeighbour','sash',(-4,0,0));sub('WindowToSideStreet','sash',(4,0,0),math.pi/2)
# Actual 2m blind partitions: rear card faces into room; left-facing cards return the front corner.
for name,p,ang in [('InnerRearA',(0,0,-4),0),('InnerRearB',(2,0,-4),0),('InnerSideA',(0,0,0),math.pi/2),('InnerSideB',(0,0,-2),math.pi/2)]:sub(name,'interior',p,ang)
for x in [0,2]:
 for z in [-4,-2]:sub('Rowan'+str(x)+str(-z),'floor',(x,0,z))
sub('MerrinCeiling','ceiling',(0,3.,-4.));sub('ActualPavement','walk',(0,-.1,.05),-math.pi/2);sub('NeighbourPavement','walk',(-4,-.1,.05),-math.pi/2)
sub('ElsenOriginalWritingTable','desk',(2.55,0,-3.32));sub('IdraOriginalChair','chair',(2.57,0,-2.58),math.pi)
def target(n,k,p,t):
 dx,dy,dz=[a-b for a,b in zip(t,p)];yaw=math.atan2(-dx,-dz);pitch=math.atan2(dy,math.hypot(dx,dz))
 texts.extend(['[node name="'+n+'" type="'+k+'" parent="."]','position = Vector3('+fmt(p)+')','rotation = Vector3('+fmt((pitch,yaw,0))+')'])
target('StreetSun','DirectionalLight3D',(-1.1,2.75,2.3),(2,1.0,.10));texts+=['light_color = Color(1,.91,.81,1)','light_energy = 1.32','shadow_enabled = true','directional_shadow_max_distance = 24']
texts+=['[node name="PracticalRoomBounce" type="OmniLight3D" parent="."]','position = Vector3(3.06,2.43,-2.75)','light_color = Color(1,.80,.64,1)','light_energy = .78','omni_range = 3.7','shadow_enabled = true']
ratio=640/404
cams=[('StreetEye',(.61,1.60,2.61),(1.99,1.43,.087),32),('InsideEye',(2.45,1.53,-2.40),(1.90,1.49,.072),32),('StoneGrade',(.93,.39,.62),(1.88,.033,.113),40),('HeaderJoint',(1.60,1.84,.77),(1.60,2.31,.190),34),('FullInstall',(1.40,1.62,4.91),(1.46,1.44,.04),36)]
for name,p,t,lens in cams:
 target(name,'Camera3D',p,t);texts+=['fov = '+str(math.degrees(2*math.atan((36./ratio)/(2*lens)))),'near = .018','far = 80.','current = '+('true' if name=='StreetEye' else 'false')]
texts=[re.sub(r'(?<![.A-Za-z0-9_])\.(\d)',r'0.\1',text) for text in texts]
nm='PF_WicklowStreetRoom_008.tscn';(w/'fixtures'/nm).write_text('\n'.join(texts)+'\n')
(w/'fixtures'/'project.fixture').write_text('config_version=5\n[application]\nconfig/name="Wicklow Actual Street Receiver"\nrun/main_scene="res://'+nm+'"\n[display]\nwindow/size/viewport_width=640\nwindow/size/viewport_height=404\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[physics]\n3d/physics_engine="GodotPhysics3D"\n[threading]\nworker_pool/max_threads=3\n')
roots=[(PurePosixPath('assets/map001/architecture/A-WALL-008'),w/'native'),(PurePosixPath('assets/map001/architecture/A-DOOR_FRAME-002'),door),(PurePosixPath('assets/map001/architecture/A-INT-003'),prior),(PurePosixPath('.'),w/'fixtures'),(PurePosixPath('.'),ridge),(PurePosixPath('.'),stone),(PurePosixPath('.'),desk),(PurePosixPath('.'),chair)]
def resolve(v):
 for a,r in roots:
  try:l=v.relative_to(a)
  except ValueError:continue
  p=r/l
  if p.is_file():return p
 raise IOError(str(v))
done={};stack=[PurePosixPath(nm)]
# Dependency recursion for explicit native resources (scene attributes + lazy preload() dependencies).
pat=re.compile(r'\bpath\s*=\s*"([^"]+)"|(?:preload|load)\(\s*"([^"]+)"\s*\)')
def grab(src,k):
 h=hashlib.sha256(src.read_bytes()).hexdigest();target=host/k;target.parent.mkdir(exist_ok=True,parents=True)
 if target.exists():assert hashlib.sha256(target.read_bytes()).hexdigest()==h
 else:shutil.copyfile(src,target)
 done[str(k)]={'bytes':src.stat().st_size,'sha256':h}
while stack:
 k=stack.pop()
 if str(k) in done:continue
 assert not k.is_absolute() and '..' not in k.parts;src=resolve(k);grab(src,k)
 if k.suffix in ['.png','.jpg','.obj','.glb','.res']:
  if k.suffix!='.res':
   imp=src.with_name(src.name+'.import')
   if imp.is_file():grab(imp,PurePosixPath(str(k)+'.import'))
  continue
 for a,b in pat.findall(src.read_text()):
  t=a or b
  if t.startswith('res://'):v=PurePosixPath(t[6:])
  elif '://' not in t:v=k.parent/t
  else:continue
  stack.append(v)
for f in (w/'fixtures').iterdir():
 if f.suffix in {'.gd','.json'}:shutil.copyfile(f,host/f.name)
shutil.copyfile(w/'fixtures/project.fixture',host/'project.godot')
(w/'checks/assembled-unaltered-host-sources.json').write_text(json.dumps({'scope':'Exact runtime dependencies instantiated by the native street/room fixture. Includes original assets, not a new baseline assembly or source replacement. Never ordinary-upload .glb in this project.','resources':done,'nominal_cameras':cams,'fov_derived_from_sensor_36mm_and_640x404':True},indent=2)+'\n');print('Staged',len(done),'actual required runtime files,',sum(q['bytes'] for q in done.values()),'bytes')
