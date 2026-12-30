from pathlib import Path
import json,hashlib,shutil,sys
B,H,O,recv=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/window-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rp='assets/map001/architecture/A-WINDOW_FRAME-003/Holbeck/'+recv.name
assert sha(recv)==sha(H/rp)==R['receiver_sha256'];stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.import']or p.name=='project.godot':continue
 q=str(p.relative_to(H));ori=recv if q==rp else O/q;assert sha(p)==sha(ori);stock[q]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-existing-receiver-lock.json').write_text(json.dumps({'scope':'Original actual Holbeck diagnostic socket and exact licensed/authored stock. Local staged prior source only, no donor or existing frame body duplicated in publication.','stock':stock},indent=2)+'\n')
s='[gd_scene format=3]\n'+f'[ext_resource type="Mesh" path="res://{rp}" id="R"]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for role,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 assert sha(src/g['prefab'])==g['prefab_sha256'];shutil.copy2(src/g['prefab'],dst/g['prefab']);s+=f'[ext_resource type="PackedScene" path="res://{(dst/g["prefab"]).relative_to(H)}" id="{id}"]\n'
s+='[node name="ActualHolbeckWindowSocketFamily" type="Node3D"]\nmetadata/scope = "Original separate rough-opening fixture, no prior glazing installed; static open frame component test."\n'
for i,a in enumerate(R['assets']):
 t=f'Test{i+1}';s+=f'[node name="{t}" type="Node3D" parent="."]\nposition = Vector3({i*3},0,0)\n[node name="ExistingMasonry" type="MeshInstance3D" parent="{t}"]\nmesh = ExtResource("R")\n[node name="Draft" parent="{t}" instance=ExtResource("{a["id"]}")]\n'
p=H/'PF_WindowFamilyActualOriginalSocket.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'window-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
