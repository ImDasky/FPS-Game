from pathlib import Path
import json,hashlib,shutil,sys
B,H,O,G,F=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/storefront-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
wp='assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn';fp='assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn';dp='assets/map001/architecture/A-DOOR_FRAME-002/PF_URB_Interior_Powder_Frame_002.tscn'
assert sha(H/wp)==R['receiver_wall_sha256']and sha(H/fp)==R['receiver_floor_sha256']and sha(H/dp)==R['receiver_door_sha256']
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.import','.uid','.unwrap_cache']or p.name=='project.godot':continue
 rel=str(p.relative_to(H));src=G/rel if(G/rel).exists()else(F/rel if(F/rel).exists()else O/rel);assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-existing-source-lock.json').write_text(json.dumps({'scope':'Actual original verified Ridgemere, Harecroft, unchanged frame002 and previously produced original window frame/glazing components, stock/material/player local isolation only. No reused stock bodies duplicated in current ordinary source publication.','stock':stock},indent=2)+'\n')
s='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{wp}" id="W"]\n[ext_resource type="PackedScene" path="res://{fp}" id="F"]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab'])
 s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="ActualStorefrontFamilyReceiptFixture" type="Node3D"]\nmetadata/scope = "Detached exact original adjacent Ridgemere and Harecroft floors. No live map, no operation/control implementation."\n'
for i,a in enumerate(R['assets']):
 name=f'Test{i+1}';s+=f'[node name="{name}" type="Node3D" parent="."]\nposition = Vector3({i*16},0,0)\n[node name="OriginalLeft" parent="{name}" instance=ExtResource("W")]\nposition = Vector3(-4,0,0)\n[node name="OriginalRight" parent="{name}" instance=ExtResource("W")]\nposition = Vector3(4,0,0)\n[node name="Draft" parent="{name}" instance=ExtResource("{a["id"]}")]\n'
 for j,xx in enumerate([0,2]):
  for k,zz in enumerate([-2,0]):s+=f'[node name="Floor{j}{k}" parent="{name}" instance=ExtResource("F")]\nposition = Vector3({xx},0,{zz})\n'
p=H/'PF_StorefrontFamilyActualReceiver.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'storefront-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
