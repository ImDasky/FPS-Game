from pathlib import Path
import json,hashlib,shutil,sys
B,H,O,W=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];R=json.loads((S/'source/glazing-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
stock={}
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.uid','.import']or p.name=='project.godot':continue
 rel=str(p.relative_to(H));src=W/rel if (W/rel).exists()else O/rel;assert sha(src)==sha(p);stock[rel]={'sha256':sha(p),'bytes':p.stat().st_size}
(S/'source/exact-existing-frame-and-material-lock.json').write_text(json.dumps({'scope':'Existing exact source body frame005/006/007 and original glass/seal PBR references. Local isolation only, no duplicate stock in publication.','stock':stock},indent=2)+'\n')
s='[gd_scene format=3]\n';data={}
for a in R['assets']:
 id=a['id'];n=a['name'];fr=a['frame_id'];fn=a['frame_name'];num=fr[-3:]
 path='assets/map001/architecture/'+fr+'/'+fn+'/PF_URB_'+fn+'_'+num+'.tscn';assert (H/path).exists()
 s+=f'[ext_resource type="PackedScene" path="res://{path}" id="{fr}"]\n'
 src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;dst.mkdir(parents=True,exist_ok=False);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for role,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 pp=src/g['prefab'];assert sha(pp)==g['prefab_sha256'];shutil.copy2(pp,dst/pp.name);s+=f'[ext_resource type="PackedScene" path="res://{(dst/pp.name).relative_to(H)}" id="{id}"]\n'
s+='[node name="ActualGlazingFamilyExactFrameFixture" type="Node3D"]\nmetadata/scope = "Detached existing exact frame and separate actual static glazing cassette. No live map, no existing frame mutation."\n'
for i,a in enumerate(R['assets']):
 n=f'Test{i+1}';s+=f'[node name="{n}" type="Node3D" parent="."]\nposition = Vector3({i*3},0,0)\n[node name="ExistingFrame" parent="{n}" instance=ExtResource("{a["frame_id"]}")]\n[node name="Glazing" parent="{n}" instance=ExtResource("{a["id"]}")]\n'
p=H/'PF_GlazingFamilyExactFrameFixture.tscn';p.write_text(s);(S/'fixtures'/p.name).write_text(s);(H/'glazing-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
