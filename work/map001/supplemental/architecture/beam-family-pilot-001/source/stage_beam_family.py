from pathlib import Path
import hashlib,json,sys,shutil
B,H,O,W=map(lambda p:Path(p).resolve(),sys.argv[1:]);D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/beam-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.unwrap_cache']:continue
 rel=str(p.relative_to(H));src=O/rel if (O/rel).exists() else W/rel;assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size,'source_group':'original-column-host' if (O/rel).exists()else 'exact-original-timber-host'}
(D/'source/exact-existing-receiver-lock.json').write_text(json.dumps({'scope':'Exact original source receiver and materials locally isolated. No unchanged dependency bodies in ordinary handoff.','stock':stock},indent=2)+'\n')
sources={'Ceiling':'assets/map001/architecture/A-CEILING-004/Cairnwell/PF_URB_CairnwellExposedBeamSoffit_004.tscn','Pier':'assets/map001/architecture/A-COLUMN_BEAM-001/RavenfordChamferedPier/PF_URB_RavenfordChamferedPier_001.tscn','Floor':'assets/map001/architecture/A-FLOOR-002/Harecroft/PF_URB_HarecroftScoredScreed_002.tscn'}
s='[gd_scene format=3]\n';data={}
for k,p in sources.items():assert sha(H/p)==R['receiver_'+k.lower()+'_sha'];s+=f'[ext_resource type="PackedScene" path="res://{p}" id="{k}"]\n'
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for k,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="BeamFamilyActualDetachedReceiver" type="Node3D"]\nmetadata/scope = "Original source floor, Ravenford piers and Cairnwell slab fixture, modular beams only; no real structural engineering."\n'
for i,a in enumerate(R['assets']):
 id=a['id'];g=f'Test{i+1}';s+=f'[node name="{g}" type="Node3D" parent="."]\nposition = Vector3({i*8},0,0)\n'
 for j,z in enumerate([0,4]):
  s+=f'[node name="Ceiling{j}" parent="{g}" instance=ExtResource("Ceiling")]\nposition = Vector3(0,3,{z})\n[node name="Span{j}" parent="{g}" instance=ExtResource("{id}")]\nposition = Vector3(0.65,2.819,{z})\n'
 for j,z in enumerate([.2,3.8,4.2,7.8]):
  s+=f'[node name="Pier{j}" parent="{g}" instance=ExtResource("Pier")]\nposition = Vector3(0.65,0,{z})\n'
 for j,z in enumerate([0,2,4,6]):
  s+=f'[node name="Floor{j}" parent="{g}" instance=ExtResource("Floor")]\nposition = Vector3(0,0,{z})\n'
p=H/'PF_BeamFamilyActualDetachedReceiver.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s);(H/'beam-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
