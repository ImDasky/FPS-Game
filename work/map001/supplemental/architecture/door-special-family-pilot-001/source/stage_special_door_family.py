from pathlib import Path
import json,hashlib,shutil,sys
B,H,O,W=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/special-door-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f='assets/map001/architecture/A-DOOR_FRAME-002/';fp=f+'PF_URB_Interior_Powder_Frame_002.tscn';assert sha(H/fp)==R['receiver']['scene_sha256']and sha(H/(f+'frame_mesh.gd'))==R['receiver']['frame_sha256']and sha(H/(f+'pads_mesh.gd'))==R['receiver']['pads_sha256']
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.import']or p.name=='project.godot':continue
 rel=str(p.relative_to(H));src=O/rel if (O/rel).exists()else W/rel;assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-existing-receiver-material-lock.json').write_text(json.dumps({'scope':'Exact already registered original frame and PBR dependencies only local isolated staging. Existing original bodies unchanged.','stock':stock},indent=2)+'\n')
s='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{fp}" id="F"]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab'])
 s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="ActualSpecialDoorFrameFixture" type="Node3D"]\nmetadata/scope = "Original exact detached frame and three distinct static art door variants; no live route."\n'
for i,a in enumerate(R['assets']):
 t=f'Test{i+1}';s+=f'[node name="{t}" type="Node3D" parent="."]\nposition = Vector3({i*3},0,0)\n[node name="ExistingFrame" parent="{t}" instance=ExtResource("F")]\n[node name="Draft" parent="{t}" instance=ExtResource("{a["id"]}")]\n'
p=H/'PF_SpecialDoorFamilyActualFrameFixture.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'special-door-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
