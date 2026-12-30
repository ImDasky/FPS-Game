from pathlib import Path
import sys,json,hashlib,shutil
D=Path(__file__).resolve().parents[1];B,H,O=map(lambda x:Path(x).resolve(),sys.argv[1:]);R=json.loads((D/'source/door-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
F='assets/map001/architecture/A-DOOR_FRAME-002/';pr=F+'PF_URB_Interior_Powder_Frame_002.tscn';pins={pr:R['receiver']['scene_sha256'],F+'frame_mesh.gd':R['receiver']['frame_sha256'],F+'pads_mesh.gd':R['receiver']['pads_sha256']}
assert all(sha(O/p)==s and sha(H/p)==s for p,s in pins.items())
paths=[p for p in H.rglob('*')if p.is_file()and '.godot'not in p.parts and p.suffix not in ('.import','.uid') and p.name!='project.godot']
stock={}
for p in paths:
 q=p.relative_to(H);assert sha(O/q)==sha(p)
 stock[str(q)]={'sha256':sha(p),'bytes':p.stat().st_size}
# Confirm actual original registered source bytes, not a candidate-only interpretation.
want={'Wood092_Color.png':'bd68ea79908d3c5d96fe6c2fb11d74aec5dd12b82051e1f33a2bfb8a07e923c2','Wood092_NormalGL.png':'d9213b2897c705dc3a9d754efe76a248721286e7663497563ea3cdcdb2e1dad9','Wood092_Roughness.png':'eb7eda8a72254bec750a355e4d06f1605eddc7bd6806c006d29f3a2a7799d555'}
assert all(stock['Map001/Props/C-TABLE-003/textures/'+n]['sha256']==s for n,s in want.items())
(D/'source/exact-original-stock-lock.json').write_text(json.dumps({'scope':'Exact original existing frame and shared wood, powder, zinc source dependencies. Only local isolated test copies; no source duplicate in ordinary handoff.','pins':pins,'source':stock},indent=2)+'\n')
t='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+pr+'" id="frame"]\n';data={}
for a in R['assets']:
 id=a['id'];name=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+name.lower())/'native';dst=H/'assets/map001/architecture'/id/name;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for tier,roles in g['roles'].items():
  for role,res in roles.items():
   p=src/res['file'];assert sha(p)==res['sha256'];shutil.copy2(p,dst/p.name)
 pp=src/g['prefab'];assert sha(pp)==g['prefab_sha256'];shutil.copy2(pp,dst/pp.name)
 t+=f'[ext_resource type="PackedScene" path="res://{(dst/pp.name).relative_to(H)}" id="{id}"]\n'
t+='[node name="DoorFamilyExactOriginalFrameTest" type="Node3D"]\nmetadata/scope = "Detached static original frame comparison. No opening, hardware, navigation or live-map changes."\n'
for i,a in enumerate(R['assets']):
 t+=f'[node name="Test{i+1}" type="Node3D" parent="."]\nposition = Vector3({i*3},0,0)\n'
 t+=f'[node name="OriginalFrame" parent="Test{i+1}" instance=ExtResource("frame")]\n[node name="Draft" parent="Test{i+1}" instance=ExtResource("{a["id"]}")]\n'
p=H/'PF_DoorFamilyActualOriginalFrameTest.tscn';p.write_text(t);(D/'fixtures'/p.name).write_text(t)
(H/'door-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
print('exact',len(stock),'original existing source files; staged',len(data),'distinct draft placements')
