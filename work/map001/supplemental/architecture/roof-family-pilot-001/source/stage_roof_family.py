from pathlib import Path
import json,hashlib,shutil,sys
B,H,CE,A,O=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/roof-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ce='assets/map001/architecture/A-CEILING-004/Cairnwell/';a='assets/map001/architecture/A-WINDOW_FRAME-004/Ashford/';cp=ce+'PF_URB_CairnwellExposedBeamSoffit_004.tscn';ap=a+'PF_URB_AshfordFixedHighTransom_004.tscn';assert sha(H/cp)==R['ceil_sha256']and sha(H/ap)==R['transom_sha256']
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.import']or p.name=='project.godot':continue
 rel=str(p.relative_to(H));src=CE/p.name if rel.startswith(ce)else (A/p.name if rel.startswith(a)else O/rel);assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-original-roof-receiver-stock-lock.json').write_text(json.dumps({'scope':'Actual original corrected Cairnwell and Ashford source/material stock, local isolation only. No original source duplicated in ordinary handoff.','stock':stock},indent=2)+'\n')
s='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{cp}" id="C"]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for role,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="ActualRoofFamilyPairedBackingFixture" type="Node3D"]\nmetadata/scope = "Detached original corrected ceiling support and paired roof art modules. No room, live map, real construction or traversal claim."\n'
for i,a in enumerate(R['assets']):
 t=f'Test{i+1}';pair=[4,0,0]if a['pair_axis']=='x'else[0,0,4];s+=f'[node name="{t}" type="Node3D" parent="."]\nposition = Vector3({i*12},0,0)\n'
 for j,pos in enumerate([[0,0,0],pair]):
  s+=f'[node name="ExistingBacking{j+1}" parent="{t}" instance=ExtResource("C")]\nposition = Vector3('+','.join(map(str,pos))+')\n'
  s+=f'[node name="Draft{j+1}" parent="{t}" instance=ExtResource("{a["id"]}")]\nposition = Vector3({pos[0]},0.16,{pos[2]})\n'
p=H/'PF_RoofFamilyActualPairedBackingFixture.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'roof-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
