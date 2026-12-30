from pathlib import Path
import json,sys,hashlib,shutil
D=Path(__file__).resolve().parents[1];B,H,O=map(lambda p:Path(p).resolve(),sys.argv[1:]);R=json.loads((D/'source/floor-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
root='assets/map001/architecture/A-FLOOR-001/';pr=root+'PF_URB_Rowan_Parquet_Baked_2m_001.tscn';stock={}
pins={pr:R['receiver']['prefab_sha256'],root+'SM_URB_RowanBakedFingers_Near_001.res':R['receiver']['near_sha256'],root+'SM_URB_RowanBakedFingers_Far_001.res':R['receiver']['far_sha256']}
assert all(sha(O/q)==s and sha(H/q)==s for q,s in pins.items())
for p in sorted(H.rglob('*')):
 if not p.is_file()or '.godot'in p.parts or p.suffix in ['.import','.uid']or p.name=='project.godot':continue
 q=p.relative_to(H);assert sha(O/q)==sha(p);stock[str(q)]={'bytes':p.stat().st_size,'sha256':sha(p)}
(D/'source/exact-original-stock-lock.json').write_text(json.dumps({'pins':pins,'stock':stock,'scope':'Exact local untouched Rowan source and existing registered material dependencies, no stock duplicate ordinary publication.'},indent=2)+'\n')
s='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+pr+'" id="R"]\n';data={}
for a in R['assets']:
 id=a['id'];name=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+name.lower())/'native';dst=H/'assets/map001/architecture'/id/name;dst.mkdir(parents=True,exist_ok=False);g=json.loads((src/'geometry.json').read_text());data[id]=g
 for role,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file'])
 q=g['prefab'];assert sha(src/q)==g['prefab_sha256'];shutil.copy2(src/q,dst/q)
 s+=f'[ext_resource type="PackedScene" path="res://{(dst/q).relative_to(H)}" id="{id}"]\n'
s+='[node name="FloorFamilyActualReceiver" type="Node3D"]\nmetadata/scope = "Detached exact original Rowan and two repeated compatible draft floor modules. No live map replacement."\n'
for i,a in enumerate(R['assets']):
 n=f'Test{i+1}';s+=f'[node name="{n}" type="Node3D" parent="."]\nposition = Vector3(0,0,{i*4})\n'
 for j,id in [('Rowan','R'),('First',a['id']),('Second',a['id'])]:
  x={'Rowan':-2,'First':0,'Second':2}[j];s+=f'[node name="{j}" parent="{n}" instance=ExtResource("{id}")]\nposition = Vector3({x},0,0)\n'
p=H/'PF_FloorFamilyActualReceiver.tscn';p.write_text(s);(D/'fixtures'/p.name).write_text(s)
(H/'floor-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
print('staged',len(stock),'verified existing dependencies and',len(data),'drafts')
