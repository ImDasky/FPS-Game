from pathlib import Path
import json,hashlib,re,shutil,sys
B,H=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins={};expected={}
for p in (B/'work/map001/assets/01').rglob('geometry.json'):
 g=json.loads(p.read_text());id=g['recipe']['id'];n=g['recipe']['name'];d=H/'assets/map001/architecture'/id/n;g['collision_sha256']={}
 for role,q in g['collision_outputs'].items():
  src=d/q;shutil.copy2(src,p.parent/q);g['collision_sha256'][role]=sha(src)
 for role,r in g['roles'].items():
  src=d/(r['file']+'.import');out=p.parent/src.name;shutil.copy2(src,out)
  text=src.read_text();cache=H/re.search(r'^path="res://(.+)"$',text,re.M).group(1);assert cache.is_file()and sha(d/r['file'])==r['sha256']
  pins[str(out.relative_to(B))]={'sidecar_sha256':sha(src),'source_sha256':r['sha256'],'actual_imported_native_cache_sha256':sha(cache),'native_cache_size_bytes':cache.stat().st_size,'runtime_source':str((d/r['file']).relative_to(H)),'cache_runtime_path':str(cache.relative_to(H)),'actual_params':dict(re.findall(r'^([a-z][a-z0-9_]+)=(.+)$',text.split('[params]')[1],re.M))}
 p.write_text(json.dumps(g,indent=2)+'\n');expected[id]=g
(H/'special-door-family-expected.json').write_text(json.dumps(expected,indent=2)+'\n')
(S/'checks/actual-native-source-sidecar-pins.json').write_text(json.dumps({'scope':'Exact actual native sidecar bytes with source and native cache pins. Only source sidecars published, caches not copied.','sidecars':pins},indent=2)+'\n')
