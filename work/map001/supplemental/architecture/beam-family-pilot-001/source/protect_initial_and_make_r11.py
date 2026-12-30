from pathlib import Path
import hashlib,json,sys,shutil,re
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/beam-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 n=a['name'];id=a['id'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];shutil.copy2(q,src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'source_sha256':sha(p),'source_runtime_path':str(p.relative_to(H)),'sidecar_sha256':sha(q),'native_cache_sha256':sha(cache),'native_cache_bytes':cache.stat().st_size,'params':q.read_text().split('[params]')[1].strip()})
 for k,r in g['collision_outputs'].items():shutil.copy2(dst/r,src/r)
(D/'checks/actual-original-native-sidecar-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
a=R['assets'][1];n=a['name'];id=a['id'];old=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';src=old.parent.parent/('r11-first-pass-'+n.lower())/'native';src.mkdir(parents=True);runtime=n+'R11';dst=H/'assets/map001/architecture'/id/runtime;dst.mkdir(parents=True);g=json.loads((old/'geometry.json').read_text());orig=g['roles'];shared=orig['Near'].copy();shared['collision']=True
g['roles']={'Shared':shared,'Shoes':orig['Shoes']};g['shared_mesh_lod']=True;g['scope']='R1.1 low triangle single mesh exact original 6mm bevel, 28 triangles; removes sole unhelpful 28-triangle Far duplicate with 4mm bevel. Exact original Near and Shoes source bytes retained, no mesh stretch. One actual MeshInstance no LOD switch. Actual native mixed endpoint checks remain same sample locations.';g['runtime_name']=runtime
for k,r in g['roles'].items():shutil.copy2(old/r['file'],src/r['file']);shutil.copy2(old/r['file'],dst/r['file'])
cols={'Shared':f'COL_URB_{n}Shared_{id[-3:]}.tres','Shoes':g['collision_outputs']['Shoes']};g['collision_outputs']=cols
fn=g['prefab'];s='[gd_scene format=3]\n'
for k,r in g['roles'].items():s+=f'[ext_resource type="Mesh" path="{r["file"]}" id="{k}"]\n[ext_resource type="Material" path="res://{R["mats"][r["material"]]}" id="M{k}"]\n[ext_resource type="Shape3D" path="{cols[k]}" id="C{k}"]\n'
s+=f'[node name="{n}" type="Node3D"]\nmetadata/id = "{id}"\nmetadata/datum = "Nominal 4m span +Z, centre X0 underside Y0; static game art."\nmetadata/lod = "Single original 28-triangle shared timber body, same physical profile at all distances; no unhelpful duplicate LOD switch."\n'
for k in g['roles']:s+=f'[node name="{k}" type="MeshInstance3D" parent="."]\nmesh = ExtResource("{k}")\nmaterial_override = ExtResource("M{k}")\n'
s+='[node name="ActualMeshCollision" type="StaticBody3D" parent="."]\ncollision_layer = 1\ncollision_mask = 0\n'
for k in cols:s+=f'[node name="{k}" type="CollisionShape3D" parent="ActualMeshCollision"]\nshape = ExtResource("C{k}")\n'
(src/fn).write_text(s);shutil.copy2(src/fn,dst/fn);g['prefab_sha256']=sha(src/fn);(src/'geometry.json').write_text(json.dumps(g,indent=2)+'\n')
# Keep original fixture complete; new separately named fixture and expectation index.
oldf=(H/'PF_BeamFamilyActualDetachedReceiver.tscn').read_text();newf=oldf.replace('/'+id+'/'+n+'/', '/'+id+'/'+runtime+'/');assert oldf!=newf
p=H/'PF_BeamFamilyActualDetachedReceiverR11.tscn';p.write_text(newf);(D/'fixtures'/p.name).write_text(newf)
exp=json.loads((H/'beam-family-expected.json').read_text());exp[id]=g;(H/'beam-family-expected-r11.json').write_text(json.dumps(exp,indent=2)+'\n');(D/'checks/active-source-revision-005.json').write_text(json.dumps({'old_native_failure':'818/826 (8 actual mixed bevel endpoint misses)','new_scope':g['scope'],'active_prefab_sha256':g['prefab_sha256'],'shared_source_sha256':shared['sha256'],'shoe_source_sha256':orig['Shoes']['sha256']},indent=2)+'\n')
