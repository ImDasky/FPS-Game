from pathlib import Path
import hashlib,json,sys,shutil
B,H,O,M=map(lambda p:Path(p).resolve(),sys.argv[1:]);D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/stair-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.unwrap_cache']:continue
 rel=str(p.relative_to(H));q=O/rel if(O/rel).exists()else M/rel
 if p.suffix=='.import':stock[rel]={'sha256':sha(p),'prior_sha':sha(q)if q.exists()else None,'bytes':p.stat().st_size};continue
 assert q.exists()and sha(p)==sha(q),(p,q);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(D/'source/exact-existing-source-lock.json').write_text(json.dumps({'scope':'Exact original existing Bramwell stair and Harecroft floor, original controller and authentic material bodies locally referenced only.','stock':stock},indent=2)+'\n')
old={'Floor':'assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn','Stair':'assets/map001/architecture/A-STAIR_LANDING-003/BramwellStraightResidentialFlight/PF_URB_BramwellStraightResidentialFlight_003.tscn'};assert sha(H/old['Floor'])==R['old_floor_sha']and sha(H/old['Stair'])==R['old_stair_sha']
s='[gd_scene format=3]\n';data={}
for k,p in old.items():s+=f'[ext_resource type="PackedScene" path="res://{p}" id="{k}"]\n'
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="StairCompletionActualFixture" type="Node3D"]\n'
for i,a in enumerate(R['assets']):
 id=a['id'];g=f'Test{i+1}';s+=f'[node name="{g}" type="Node3D" parent="."]\nposition = Vector3({i*10},0,0)\n'
 if a['kind']=='metal':
  s+=f'[node name="Draft" parent="{g}" instance=ExtResource("{id}")]\n[node name="OriginalLowerFloor" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3(-0.25,0,0.5)\n[node name="OriginalUpperFloor" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3(-0.25,1,-4.65)\n'
 else:
  s+=f'[node name="Draft" parent="{g}" instance=ExtResource("{id}")]\nposition = Vector3(-0.25,3,-8)\n[node name="OriginalStair" parent="{g}" instance=ExtResource("Stair")]\n[node name="OriginalLowerFloor" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3(-0.25,0,0.5)\n[node name="OriginalUpperFloor" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3(-0.25,3,-10)\n'
p=H/'PF_StairCompletionActualFixture.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s);(H/'stair-completion-expected.json').write_text(json.dumps(data,indent=2)+'\n')
