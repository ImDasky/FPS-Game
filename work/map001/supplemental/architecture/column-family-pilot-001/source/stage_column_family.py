from pathlib import Path
import sys,hashlib,shutil,json
B,H,C,F,O=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/column-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ce='assets/map001/architecture/A-CEILING-004/Cairnwell/';fl='assets/map001/architecture/A-FLOOR-002/Harecroft/'
cp=ce+'PF_URB_CairnwellExposedBeamSoffit_004.tscn';fp=fl+'PF_URB_HarecroftScoredScreed_002.tscn'
assert sha(H/cp)==R['receiver']['ceiling_prefab_sha256'] and sha(H/fp)==R['receiver']['floor_prefab_sha256']
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.import']or p.name=='project.godot':continue
 rel=str(p.relative_to(H));orig=C/p.name if rel.startswith(ce)else F/p.name if rel.startswith(fl)else O/rel
 assert sha(p)==sha(orig);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-existing-receiver-lock.json').write_text(json.dumps({'scope':'Actual R1.1 Cairnwell corrected collision scene and existing bound verified floor source; exact prior published body only locally staged. No original duplicate publication.','source':stock},indent=2)+'\n')
s='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{cp}" id="C"]\n[ext_resource type="PackedScene" path="res://{fp}" id="F"]\n';data={}
for a in R['assets']:
 id=a['id'];name=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+name.lower())/'native';dst=H/'assets/map001/architecture'/id/name;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for tier,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="ColumnFamilyActualSeatReceiver" type="Node3D"]\nmetadata/scope = "Detached exact native source ceiling/floor seats; no whole room, live map or construction engineering."\n'
for i,a in enumerate(R['assets']):
 node=f'Test{i+1}';x=a['receiver_x'];s+=f'[node name="{node}" type="Node3D" parent="."]\nposition = Vector3(0,0,{i*6})\n[node name="OriginalCeiling" parent="{node}" instance=ExtResource("C")]\nposition = Vector3(0,3,0)\n[node name="OriginalFloor" parent="{node}" instance=ExtResource("F")]\nposition = Vector3({x-.5},0,0)\n[node name="Draft" parent="{node}" instance=ExtResource("{a["id"]}")]\nposition = Vector3({x},0,0.5)\n'
p=H/'PF_ColumnFamilyActualSeatReceiver.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'column-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
