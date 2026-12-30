from pathlib import Path
import hashlib,json,sys,shutil,re
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/door-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];shutil.copy2(q,src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'params':q.read_text().split('[params]')[1].strip()})
 for k,r in g['collision_outputs'].items():shutil.copy2(dst/r,src/r)
(D/'checks/initial-native-sidecar-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
a=R['assets'][1];id=a['id'];n=a['name'];old=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';src=old.parent.parent/('r11-first-pass-'+n.lower())/'native';src.mkdir(parents=True);dst=H/'assets/map001/architecture'/id/(n+'R11');dst.mkdir(parents=True);g=json.loads((old/'geometry.json').read_text());g['runtime_name']=n+'R11';g['scope']='Actual source pull shift -0.05m local X to physically center on original board. Exact old core/boards geometry and original pull source SHA unchanged. No body/collider edits; original direct source seam miss retained.'
for k,r in g['roles'].items():shutil.copy2(old/r['file'],src/r['file']);shutil.copy2(old/r['file'],dst/r['file'])
p=old/g['prefab'];s=p.read_text()
for r in g['original_pull_references']:
 r['actual_placement_m']=[-.05,0,0];k=r['node'];find=f'[node name="{k}" type="MeshInstance3D" parent="."]\n';assert s.count(find)==1;s=s.replace(find,find+'position = Vector3(-0.05,0,0)\n')
(src/p.name).write_text(s);shutil.copy2(src/p.name,dst/p.name);g['prefab_sha256']=sha(src/p.name);(src/'geometry.json').write_text(json.dumps(g,indent=2)+'\n')
f=(H/'PF_DoorCompletionActualReceiver.tscn').read_text().replace('/'+id+'/'+n+'/', '/'+id+'/'+n+'R11/');p=H/'PF_DoorCompletionActualReceiverR11.tscn';p.write_text(f);(D/'fixtures'/p.name).write_text(f);data=json.loads((H/'door-completion-expected.json').read_text());data[id]=g;(H/'door-completion-expected-r11.json').write_text(json.dumps(data,indent=2)+'\n')
(D/'checks/actual-r11-pull-placement-source-diff.json').write_text(json.dumps({'scope':g['scope'],'old_prefab_sha':sha(old/g['prefab']),'new_prefab_sha':g['prefab_sha256'],'geometry_roles_unchanged':{k:r['sha256']for k,r in g['roles'].items()},'original_pull_body_sha':[r['actual_source_sha256']for r in g['original_pull_references']]},indent=2)+'\n')
