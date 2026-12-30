from pathlib import Path
import hashlib,json,sys,shutil
B,H,O,T=map(lambda p:Path(p).resolve(),sys.argv[1:]);D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/balcony-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.unwrap_cache']:continue
 rel=str(p.relative_to(H));src=O/rel if(O/rel).exists()else T/rel;assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(D/'source/original-receiver-source-lock.json').write_text(json.dumps({'scope':'Exact previous storefront/floor/controller and separate stair originals locally staged; no unchanged stock bodies in handoff.','stock':stock},indent=2)+'\n')
old={'Storefront':'assets/map001/architecture/A-STOREFRONT-001/BramleyCenteredPictureShop/PF_URB_BramleyCenteredPictureShop_001.tscn','Floor':'assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn','Stair':'assets/map001/architecture/A-STAIR_LANDING-002/HarthfordWideExteriorStoop/PF_URB_HarthfordWideExteriorStoop_002.tscn'}
s='[gd_scene format=3]\n';data={}
for k,p in old.items():assert sha(H/p)==R[k.lower()+'_sha'];s+=f'[ext_resource type="PackedScene" path="res://{p}" id="{k}"]\n'
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for rec in [g]+([g['terminal']]if 'terminal'in g else[]):
  for k,r in rec['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
  assert sha(src/rec['prefab'])==rec['prefab_sha256'];shutil.copy2(src/rec['prefab'],dst/rec['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/rec["prefab"]).relative_to(H)}" id="{id+("Terminal"if rec is not g else "")}"]\n'
s+='[node name="BalconyFamilyActualReceiver" type="Node3D"]\n'
for i,a in enumerate(R['assets']):
 g=f'Test{i+1}';id=a['id'];s+=f'[node name="{g}" type="Node3D" parent="."]\nposition = Vector3({i*16},0,0)\n[node name="OriginalStorefront" parent="{g}" instance=ExtResource("Storefront")]\n[node name="Draft" parent="{g}" instance=ExtResource("{id}")]\nposition = Vector3({a["x"]},0,0.25)\n'
 for j,x in enumerate([0,2]):s+=f'[node name="Floor{j}" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3({x},0,-1.75)\n'
 if a['kind']=='gallery':
  s+=f'[node name="SecondOriginalStorefront" parent="{g}" instance=ExtResource("Storefront")]\nposition = Vector3(4,0,0)\n[node name="SecondDraft" parent="{g}" instance=ExtResource("{id}")]\nposition = Vector3(4,0,0.25)\n[node name="LeftTerminal" parent="{g}" instance=ExtResource("{id}Terminal")]\nposition = Vector3(0,0,0.25)\n[node name="RightTerminal" parent="{g}" instance=ExtResource("{id}Terminal")]\nposition = Vector3(7.84,0,0.25)\n'
  for j,x in enumerate([4,6]):s+=f'[node name="GalleryFloor{j}" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3({x},0,-1.75)\n'
 if a['kind']=='stair':
  s+=f'[node name="OriginalRotatedStair" parent="{g}" instance=ExtResource("Stair")]\ntransform = Transform3D(0,0,-1,0,1,0,1,0,0,5.25,-0.5,2.25)\n[node name="OriginalLowerFloor" parent="{g}" instance=ExtResource("Floor")]\ntransform = Transform3D(0,0,-1,0,1,0,1,0,0,5.75,-0.5,2.25)\n'
p=H/'PF_BalconyFamilyActualReceiver.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s);(H/'balcony-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
