"""Build the original R2 override and diagnostic room without mutating the preserved R1 sources.
Inputs are the review-branch R1 source/prefab, its staged Godot receiver, and R2 generated OBJ meshes.
"""
from pathlib import Path
import json,shutil,hashlib,sys
rb=Path(__file__).resolve().parents[1];r1=rb.parent/'r1-cresset';ng=rb/'native';fx=rb/'fixtures';fx.mkdir(exist_ok=True);host=Path(sys.argv[1]);ap=host/'assets/map001/architecture/A-WALL-009';a2=ap/'PointedR2';a2.mkdir(exist_ok=True)
orig=json.loads((r1/'native/source-dimensions.json').read_text());end=json.loads((ng/'source-pointing.json').read_text());exp=orig.copy();exp['roles']=dict(orig['roles']);exp['roles']['InfillDistant']=orig['roles']['InfillFar']
base='PF_URB_CressetYardLoadingAlcove_009.tscn';new='PF_URB_CressetYardSourcePointed_009.tscn';s=(r1/'native'/base).read_text()
for name in ['Near','Far']:
 key='Infill'+name;f1=orig['roles'][key]['file'];f2=end['roles'][name]['file'];exp['roles'][key]=end['roles'][name];oldpath='res://assets/map001/architecture/A-WALL-009/'+f1;newpath='res://assets/map001/architecture/A-WALL-009/PointedR2/'+f2;s=s.replace(oldpath,newpath);oldim=(r1/'native'/(f1+'.import')).read_text();h1=hashlib.md5(oldpath.encode()).hexdigest();h2=hashlib.md5(newpath.encode()).hexdigest();im=oldim.replace(oldpath,newpath).replace(f1+'-'+h1,f2+'-'+h2);(ng/(f2+'.import')).write_text(im)
s=s.replace('[gd_scene load_steps=18','[gd_scene load_steps=19').replace('[sub_resource type="ConcavePolygonShape3D" id="COL_CastCheeks"]','[ext_resource type="ArrayMesh" path="res://assets/map001/architecture/A-WALL-009/'+orig['roles']['InfillFar']['file']+'" id="InfillDistant"]\n\n[sub_resource type="ConcavePolygonShape3D" id="COL_CastCheeks"]').replace('visibility_range_end = 10.0','visibility_range_end = 3.5').replace('visibility_range_begin = 10.0','visibility_range_begin = 3.5\nvisibility_range_end = 10.0')
s=s.replace('[node name="StaticStructure"', '[node name="InfillDistant" type="MeshInstance3D" parent="Visual"]\nmesh = ExtResource("InfillDistant")\nmaterial_override = ExtResource("brick")\nvisibility_range_begin = 10.0\n\n[node name="StaticStructure"');(ng/new).write_text(s)
for p in ng.iterdir():
 if p.suffix in ['.obj','.import','.tscn']:shutil.copy2(p,a2/p.name)
room=(r1/'fixtures/PF_CressetSnapAssembly_009.tscn').read_text().replace('A-WALL-009/'+base,'A-WALL-009/PointedR2/'+new);(fx/'PF_CressetPointedAssembly_009.tscn').write_text(room);(host/'PF_CressetPointedAssembly_009.tscn').write_text(room)
exp['revision']='R2; picture-registered service infill and 3 distance tiers.';(fx/'expected-pointed.json').write_text(json.dumps(exp,indent=2)+'\n');shutil.copy2(fx/'expected-pointed.json',host/'expected-pointed.json')
v=(r1/'fixtures/verify_cresset.gd').read_text().replace('PF_CressetSnapAssembly_009.tscn','PF_CressetPointedAssembly_009.tscn').replace('cresset-expected.json','expected-pointed.json').replace('a.get_node("Visual/InfillNear").visibility_range_end==10 and a.get_node("Visual/InfillFar").visibility_range_begin==10','a.get_node("Visual/InfillNear").visibility_range_end==3.5 and a.get_node("Visual/InfillFar").visibility_range_begin==3.5 and a.get_node("Visual/InfillFar").visibility_range_end==10 and a.get_node("Visual/InfillDistant").visibility_range_begin==10').replace('ten metre LOD handoff','3.5m and 10m LOD handoffs');(fx/'verify_cresset_r2.gd').write_text(v);(host/'verify_cresset_r2.gd').write_text(v)
j=(host/'read_native_street_geometry.gd').read_text().replace('PF_WicklowStreetRoom_008','PF_CressetPointedAssembly_009')
for eye in ['YardEye','MortarEye']:
 ext=j.replace('StreetEye',eye).replace('WICKLOW_NATIVE_ARRAYS','CRESSET_POINTING_NATIVE_ARRAYS');(host/('read_pointing_'+eye+'.gd')).write_text(ext)
