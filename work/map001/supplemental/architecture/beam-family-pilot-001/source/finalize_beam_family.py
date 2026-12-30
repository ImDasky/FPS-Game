from pathlib import Path
import hashlib,sys,json,zipfile,io,shutil,re
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/beam-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 id=a['id'];n=a['name'];active='r1-first-pass-' if a['kind']=='cast'else'r11-first-pass-';src=B/'work/map001/assets/01'/id/(active+n.lower())/'native';runtime=n if a['kind']=='cast'else n+'R11';dst=H/'assets/map001/architecture'/id/runtime;g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];assert 'force_disable_mesh_compression=true'in q.read_text()
  if not (src/q.name).exists():shutil.copy2(q,src/q.name)
  else:assert sha(src/q.name)==sha(q)
  pins.append({'id':id,'role':k,'revision':src.parent.name,'runtime_source_path':str(p.relative_to(H)),'source_sha256':sha(p),'sidecar_sha256':sha(q),'sidecar_exact_name':q.name,'native_cache_sha256':sha(cache),'native_cache_bytes':cache.stat().st_size,'native_cache_path':str(cache.relative_to(H)),'params':q.read_text().split('[params]')[1].strip()})
 for k,r in g['collision_outputs'].items():
  if not (src/r).exists():shutil.copy2(dst/r,src/r)
  else:assert sha(src/r)==sha(dst/r)
 (src.parent/'DRAFT_STATUS.json').write_text(json.dumps({'id':id,'actual_native_draft':'VALIDATING_NATIVE_SCOPED_PASS_FINAL_VISUAL_HOLD','active_revision':src.parent.name,'runtime_source_path':str(dst.relative_to(H)),'source_geometry':g,'native_actual_receipt':'work/map001/supplemental/architecture/beam-family-pilot-001/checks/native-r11-both-family-a.json','final_optics':'NOT_RUN_NORMAL_CAP; no AAA/whole/live map integration or real engineering approval'},indent=2)+'\n')
(D/'checks/active-native-source-sidecar-pins.json').write_text(json.dumps({'scope':'Exact active runtime source, raw import sidecars and actual native cache hash pins. No cache body or existing stock replicated.','entries':pins},indent=2)+'\n')
paths=sorted(p for p in (B/'work').rglob('*')if p.is_file());entries=[];z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as f:
 for p in paths:
  b=p.read_bytes();rel=str(p.relative_to(B));entries.append({'path':rel,'body':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()});f.writestr(rel,b)
out=B.parent/'BeamThreeDrafts-source-native-actual-mixed-seams-and-sidecars-exact-ordinary-1230.json';out.write_text(json.dumps({'scope':'Three genuine distinct original first-pass physical span game-art candidates with active A005/A006 R1.1 and historical exact R1 source and failures retained. Actual native scoped fit, no final optics/whole/AAA/live map integration. No duplicate existing material/source stock, exact native importer pins no cache body.','entries':entries},indent=2)+'\n');print(out,len(entries),sum(e['bytes']for e in entries),len(z.getvalue()),sha(out))
