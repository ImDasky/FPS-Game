from pathlib import Path
import sys,hashlib,re,shutil,json
B,H,W=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];C=S/'checks';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def sidecar_record(p,host):
 data=p.read_text();source=re.search(r'^source_file="res://(.+)"$',data,re.M).group(1);cache=re.search(r'^path="res://(.+)"$',data,re.M).group(1)
 src=host/source;cp=host/cache
 assert src.is_file()and cp.is_file()
 return {'sidecar_sha256':sha(p),'body_sha256':sha(src),'native_imported_mesh_cache_sha256':sha(cp),'native_cache_size_bytes':cp.stat().st_size,'actual_source_file':source,'exact_cache_runtime_path':cache,'params':dict(re.findall(r'^([a-z][a-z0-9_]+)=(.+)$',data.split('[params]')[1],re.M))}
records={};old={}
for p in (B/'work/map001/assets/01').rglob('geometry.json'):
 g=json.loads(p.read_text());id=g['recipe']['id'];name=g['recipe']['name'];d=H/'assets/map001/architecture'/id/name;g['collision_sha256']={}
 for role,n in g['collision_outputs'].items():
  q=d/n;shutil.copy2(q,p.parent/n);g['collision_sha256'][role]=sha(q)
 for role,r in g['roles'].items():
  q=d/(r['file']+'.import');assert q.is_file()and sha(d/r['file'])==r['sha256'];out=p.parent/q.name;shutil.copy2(q,out);assert sha(out)==sha(q)
  rec=sidecar_record(q,H);assert rec['body_sha256']==r['sha256'];records[str(out.relative_to(B))]=rec
 p.write_text(json.dumps(g,indent=2)+'\n')
e={json.loads(p.read_text())['recipe']['id']:json.loads(p.read_text())for p in (B/'work/map001/assets/01').rglob('geometry.json')};(H/'glazing-family-expected.json').write_text(json.dumps(e,indent=2)+'\n')
for q in sorted((W/'assets/map001/architecture').glob('A-WINDOW_FRAME-00[567]/*/*.obj.import')):
 id=q.parts[-3];n=q.parts[-2];rel=f'work/map001/assets/01/{id}/r1-first-pass-{n.lower()}/native/{q.name}'
 r=sidecar_record(q,W);other=H/q.relative_to(W);assert sha(q)==sha(other);alt=sidecar_record(other,H);assert r['body_sha256']==alt['body_sha256']
 old[rel]={'body_path':str(q),'original_actual_native':r,'current_isolated_native_cache_sha256':alt['native_imported_mesh_cache_sha256'],'current_source_sidecar_bytes_equal':True,'verified_canonical_absent':'production/map001/integration GitHub fetch 404 checked before publication'}
(C/'actual-native-import-sidecar-pins.json').write_text(json.dumps({'new_active_source':records,'previous_exact_missing_only_window_sidecars':old,'scope':'Exact actual native importer sidecar settings, associated source hash and actual imported cache hash. Caches are measured only, not copied in ordinary handoff. Existing prior source sidecars checked 404, old source bodies unchanged.'},indent=2)+'\n')
