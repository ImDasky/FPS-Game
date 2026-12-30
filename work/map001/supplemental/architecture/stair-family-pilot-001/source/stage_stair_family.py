from pathlib import Path
import hashlib,json,shutil,sys
B,H,F,O=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/stair-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
fp='assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn';assert sha(H/fp)==R['receiver_floor_sha256']and sha(H/'player/relay_player.gd')==R['player_script_sha256']and sha(H/'player/relay_player.tscn')==R['player_scene_sha256']
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.import']or p.name=='project.godot':continue
 rel=str(p.relative_to(H));src=F/p.name if rel.startswith('assets/map001/architecture/A-FLOOR-002/')else O/rel;assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-original-floor-player-material-lock.json').write_text(json.dumps({'scope':'Existing exact verified original floor, original unchanged player scene/script and shared registered material. Local isolation, no prior stock duplicated.','stock':stock},indent=2)+'\n')
s='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{fp}" id="F"]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for role,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="ActualStairFamilyPedestrianReceiver" type="Node3D"]\nmetadata/scope = "Detached original floor and actual unchanged pedestrian controller validation only, no live map."\n'
for i,a in enumerate(R['assets']):
 t=f'Test{i+1}';s+=f'[node name="{t}" type="Node3D" parent="."]\nposition = Vector3({i*12},0,0)\n[node name="LowerFloor" parent="{t}" instance=ExtResource("F")]\nposition = Vector3('+','.join(map(str,a['floor_lower']))+')\n[node name="UpperFloor" parent="'+t+'" instance=ExtResource("F")]\nposition = Vector3('+','.join(map(str,a['floor_upper']))+')\n'
 s+=f'[node name="Draft" parent="{t}" instance=ExtResource("{a["id"]}")]\n'
p=H/'PF_StairFamilyActualFloorFixture.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'stair-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
