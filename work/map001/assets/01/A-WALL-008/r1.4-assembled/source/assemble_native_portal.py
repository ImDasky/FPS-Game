"""Place original fixed glazing, three-piece architectural hood, six stepped jamb stones, three weather
stones, truly open wall body, and the prior verified interior frame where their actual metric interfaces
meet. Produces an editable standalone Godot scene, not an invented main-game integration."""
from pathlib import Path
import sys,math,re,shutil,hashlib,json
r,base,thr,stock=map(Path,sys.argv[1:]);native=r/'native';P='res://assets/map001/architecture/A-WALL-008/';D='res://assets/map001/architecture/A-DOOR_FRAME-002/'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cp(a,d):
 d.parent.mkdir(parents=True,exist_ok=True)
 if d.exists():assert h(a)==h(d),(a,d)
 else:shutil.copyfile(a,d)
# Keep a true locally openable native package. Source outputs in earlier commits retain their own exact names.
for a in (base/'native').glob('*.obj'):
 if 'ThreeWeatherstones' not in a.name:cp(a,native/a.name)
for a in (thr/'native').iterdir():
 if a.is_file() and a.suffix in ['.obj','.import','.tscn']:cp(a,native/a.name)
roles={'SplayedOpeningShell':'paint','FixedPressedSides':'powder','RetainedGlazingBeads':'powder','ContinuousSealBeds':'rubber','FixedSixMillimetrePanes':'glass','RakedHeadstoneCourse':'stone','SegmentedStoneDoorReveals':'stone','ConcealedJambWeatherBacks':'back','FoldedOverlightBackplate':'back'}
materials={'paint':'res://MAT_URB_Plaster_Painted_001.tres','powder':D+'material/MAT_Frame_Powder.tres','rubber':D+'material/MAT_Frame_Buffer.tres','glass':'res://assets/map001/architecture/A-WALL-006/MAT_URB_SeatedCommercialGlass_006.tres','stone':'res://MAT_URB_Stone_Plinth_001.tres','back':D+'material/MAT_Frame_Buffer.tres'}
li=['[gd_scene format=3]'];files={}
for k,url in materials.items():li.append(f'[ext_resource type="Material" path="{url}" id="{k}"]')
li.extend(['[ext_resource type="PackedScene" path="'+D+'PF_URB_Interior_Powder_Frame_002.tscn" id="priorframe"]','[ext_resource type="PackedScene" path="'+P+'PF_WicklowEntranceThreshold_008.tscn" id="three_stones"]'])
def fmt(v):return ','.join(f'{float(k):.8f}'.rstrip('0').rstrip('.') if k else '0' for k in v)
for lod in ['Near','Far']:
 for role,mat in roles.items():
  q=native/('SM_URB_Wicklow'+role+('_LOD1' if lod=='Far' else '')+'_008.obj');assert q.is_file();url=P+q.name
  files[lod+'-'+role]={'name':q.name,'sha256':h(q),'bytes':q.stat().st_size,'faces':sum(1 for line in q.open() if line.startswith('f '))}
  li.append(f'[ext_resource type="Mesh" path="{url}" id="{lod}{role}"]')
  dest='res://.godot/imported/'+q.name+'-'+hashlib.md5(url.encode(),usedforsecurity=False).hexdigest()+'.mesh';(native/(q.name+'.import')).write_text(f'[remap]\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\npath="{dest}"\n[deps]\nsource_file="{url}"\ndest_files=["{dest}"]\n[params]\ngenerate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\ngenerate_lightmap_uv2=false\nscale_mesh=Vector3(1,1,1)\noffset_mesh=Vector3(0,0,0)\nforce_disable_mesh_compression=true\n')
proxies=[]
def box(group,tag,lo,hi):
 sz=[v-u for u,v in zip(lo,hi)];mid=[(u+v)*.5 for u,v in zip(lo,hi)];assert min(sz)>0
 li.extend([f'[sub_resource type="BoxShape3D" id="{tag}"]','size = Vector3('+fmt(sz)+')']);proxies.append((group,tag,mid))
def hull(group,tag,points):
 li.extend([f'[sub_resource type="ConvexPolygonShape3D" id="{tag}"]','points = PackedVector3Array('+fmt([k for p in points for k in p])+')','margin = 0.0001']);proxies.append((group,tag,[0,0,0]))
# The real 250mm two-sided recess opens continuously from grade; occupancy hulls follow the reveal taper.
for nm,side in [('WestReturn',0),('EastReturn',1)]:
 pts=[]
 for z,b in [(0,.8815 if not side else 3.1135),(.25,.810 if not side else 3.185)]:
  for x in ([0,b] if not side else [b,4]):
   for y in [0.,3.]:pts.append((x,y,z))
 hull('Structure',nm,pts)
pts=[]
for z,head in [(0.,2.4024),(.25,2.455)]:
 for x in [0.,4.]:
  for y in [head,3.]:pts.append((x,y,z))
hull('Structure','SplayedUpperBacking',pts)
box('StoneOverhead','HeadCourse',(.798,2.238,.018),(3.199,2.449,.285))
for nm,l,rgt,b in [('West',.893,1.397,.05747),('East',2.645,3.094,.06447)]:
 t=2.238;wide=.054;z0=.036;z1=.097
 for tag,lo,hi in [('Lower',(l,b,z0),(rgt,b+wide,z1)),('Upper',(l,t-wide,z0),(rgt,t,z1)),('Outside',(l,b+wide,z0),(l+wide,t-wide,z1)),('Inside',(rgt-wide,b+wide,z0),(rgt,t-wide,z1))]:box('FixedHousing',nm+tag,lo,hi)
 box('Glass',nm+'Glass',(l+.057,b+.057,.0785),(rgt-.057,t-.057,.0845))
for nm,xlo,xhi in [('West',.849,.921),('East',3.074,3.146)]:box('Jambs',nm+'Ashlar', (xlo,0,.052),(xhi,2.247,.226))
li+=['[node name="WicklowRecessedApartmentEntrance" type="Node3D"]','metadata/asset_id = "A-WALL-008"','metadata/usage = "Original exterior residential entrance bay, open 1.20m clear frame between two genuinely separate 6mm fixed sidelights. This is a static wall and original compatible existing doorway; no working lock, break event, opening door or multiplayer subsystem is implied."']
for lod in ['Near','Far']:
 li.append(f'[node name="{lod}" type="Node3D" parent="."]')
 for role,mat in roles.items():li+=['[node name="'+role+'" type="MeshInstance3D" parent="'+lod+'"]','mesh = ExtResource("'+lod+role+'")','material_override = ExtResource("'+mat+'")',('visibility_range_end' if lod=='Near' else 'visibility_range_begin')+' = 10.0']
li+=['[node name="WicklowThreshold" parent="." instance=ExtResource("three_stones")]','[node name="OriginalOpenDoorFrame" parent="." instance=ExtResource("priorframe")]','position = Vector3(1.397,0.014,-0.010)']
for g in ['Structure','Jambs','StoneOverhead','FixedHousing','Glass']:
 li+=['[node name="'+g+'" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for group,tag,pos in proxies:
  if g==group:li+=['[node name="'+tag+'" type="CollisionShape3D" parent="'+g+'"]','position = Vector3('+fmt(pos)+')','shape = SubResource("'+tag+'")']
p=native/'PF_URB_WicklowRecessedApartmentEntry_008.tscn';p.write_text('\n'.join(li)+'\n')
(r/'checks/actual-native-shell-parts.json').write_text(json.dumps({'asset':'A-WALL-008','roles':roles,'original_meshes':files,'frame_source_Sha256':h(stock/'PF_URB_Interior_Powder_Frame_002.tscn'),'prior_frame_origin':[1.397,.014,-.010],'registered_clear_opening_m':[1.20,2.20],'sidelight_count':2,'full_scene_sha256':h(p)},indent=2)+'\n')
