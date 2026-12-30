from pathlib import Path
import hashlib,json,sys,shutil
B,H,O,T=map(lambda p:Path(p).resolve(),sys.argv[1:]);D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/door-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.unwrap_cache']:continue
 rel=str(p.relative_to(H));q=O/rel if(O/rel).exists()else T/rel
 if p.suffix=='.import':stock[rel]={'sha256':sha(p),'existing_raw_sha':sha(q)if q.exists()else None,'bytes':p.stat().st_size,'local_native_import_sidecar':True};continue
 assert q.exists()and sha(p)==sha(q),(p,q);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(D/'source/exact-existing-source-lock.json').write_text(json.dumps({'scope':'Exact original unchanged storefront, frame, floor, original controller and actual decorative pull references; local only, no duplicate stock source newly published.','stock':stock},indent=2)+'\n')
old={'Storefront':'assets/map001/architecture/A-STOREFRONT-001/BramleyCenteredPictureShop/PF_URB_BramleyCenteredPictureShop_001.tscn','Floor':'assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn'}
assert sha(H/old['Storefront'])==R['storefront_sha']
s='[gd_scene format=3]\n';data={}
for k,p in old.items():s+=f'[ext_resource type="PackedScene" path="res://{p}" id="{k}"]\n'
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="DoorCompletionActualReceiver" type="Node3D"]\n'
for i in range(3):
 g=f'Test{i+1}';s+=f'[node name="{g}" type="Node3D" parent="."]\nposition = Vector3({i*12},0,0)\n[node name="OriginalStorefront" parent="{g}" instance=ExtResource("Storefront")]\n'
 if i!=1:s+=f'[node name="NewFrame" parent="{g}" instance=ExtResource("A-DOOR_FRAME-006")]\nposition = Vector3(1.376,0,0.10)\n'
 if i>0:s+=f'[node name="Leaf" parent="{g}" instance=ExtResource("A-DOOR-00{i+6}")]\nposition = Vector3(1.376,0,0.10)\n'
 for j,x in enumerate([0,2]):
  for k,z in enumerate([-2,0]):s+=f'[node name="Floor{j}{k}" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3({x},0,{z})\n'
p=H/'PF_DoorCompletionActualReceiver.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s);(H/'door-completion-expected.json').write_text(json.dumps(data,indent=2)+'\n')
