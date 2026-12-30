from pathlib import Path
import hashlib,json,shutil,sys
B,H,old=map(lambda p:Path(p).resolve(),sys.argv[1:]);D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/frame-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Lock exactly reused source bodies and actual native importer settings; no stock duplication in ordinary handoff.
stock={}
for p in sorted(old.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.unwrap_cache']:continue
 rel=str(p.relative_to(old));assert sha(p)==sha(H/rel)
 stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(D/'source/exact-existing-stock-lock.json').write_text(json.dumps({'scope':'Original exact prior storefront source active aliases and original source maps/player material. Local isolated host only; no donor body published again.','stock':stock},indent=2)+'\n')
data={};s='[gd_scene format=3]\n'
for a in R['assets']:
 n=a['name'];id=a['id'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab'])
 p=f'assets/map001/architecture/A-STOREFRONT-{a["receiver_id"]}/{a["receiver"]}/PF_URB_{a["receiver"]}_{a["receiver_id"]}.tscn';assert sha(H/p)==a['receiver_sha']
 s+=f'[ext_resource type="PackedScene" path="res://{p}" id="R{id}"]\n[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
floor='assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn';assert sha(H/floor)=='892864dad8dce7afe82b128fcd7f6aa3852fea2bb9faeb8284bd6ba67b16e165'
s+=f'[ext_resource type="PackedScene" path="res://{floor}" id="Floor"]\n[node name="DoorFrameFamilyActualDetachedFixture" type="Node3D"]\n'
for i,a in enumerate(R['assets']):
 g=f'Test{i+1}';id=a['id'];x=a['door_x'];z=a['door_z'];s+=f'[node name="{g}" type="Node3D" parent="."]\nposition = Vector3({i*16},0,0)\n[node name="OriginalReceiver" parent="{g}" instance=ExtResource("R{id}")]\n[node name="DraftFrame" parent="{g}" instance=ExtResource("{id}")]\nposition = Vector3({x},0,{z})\n'
 for j,xx in enumerate([0,2]):
  for k,zz in enumerate([-2,0]):s+=f'[node name="Floor{j}{k}" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3({xx},0,{zz})\n'
p=H/'PF_DoorFrameActualFamilyReceiver.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s);(H/'doorframe-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
