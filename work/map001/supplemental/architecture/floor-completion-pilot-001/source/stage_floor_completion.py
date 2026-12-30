from pathlib import Path
import hashlib,json,sys,shutil
B,H,O,M,T=map(lambda p:Path(p).resolve(),sys.argv[1:]);D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/floor-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.unwrap_cache']:continue
 rel=str(p.relative_to(H));source=T/p.name if rel.startswith('sourcekit/bramridge/')else O/rel if(O/rel).exists()else M/rel
 # Actual native relocation sidecars have exact source/import settings; generated local paths can differ from original old stored root. No unchanged source body newly published.
 if p.suffix=='.import':
  original_sha=sha(source)if source.exists()else None;stock[rel]={'sha256':sha(p),'original_raw_sha256':original_sha,'bytes':p.stat().st_size,'local_actual_import_sidecar':True};continue
 assert source.exists()and sha(source)==sha(p),(p,source);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size,'original_reference':('work/map001/assets/03/K-CERAMIC_TILE-002/r1/production/'+p.name)if rel.startswith('sourcekit/bramridge/')else rel}
(D/'source/exact-existing-source-lock.json').write_text(json.dumps({'scope':'Exact original floor, registered quarry photo source 18 mesh body refs, existing metal/stone/cast maps; local isolated host cache only. No old source material/geometry bodies newly republished.','stock':stock},indent=2)+'\n')
floor='assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/PF_URB_HarecroftScoredScreed_002.tscn';assert sha(H/floor)==R['existing_floor_sha']
s='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{floor}" id="Old"]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="FloorCompletionActualReceiver" type="Node3D"]\n'
for i,a in enumerate(R['assets']):
 id=a['id'];g=f'Test{i+1}';s+=f'[node name="{g}" type="Node3D" parent="."]\nposition = Vector3({i*8},0,0)\n[node name="OldLeft" parent="{g}" instance=ExtResource("Old")]\nposition = Vector3(-2,0,0)\n[node name="Draft" parent="{g}" instance=ExtResource("{id}")]\n[node name="OldBack" parent="{g}" instance=ExtResource("Old")]\nposition = Vector3(0,0,-2)\n[node name="SecondDraft" parent="{g}" instance=ExtResource("{id}")]\nposition = Vector3(2,0,0)\n'
p=H/'PF_FloorCompletionActualReceiver.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s);(H/'floor-completion-expected.json').write_text(json.dumps(data,indent=2)+'\n')
