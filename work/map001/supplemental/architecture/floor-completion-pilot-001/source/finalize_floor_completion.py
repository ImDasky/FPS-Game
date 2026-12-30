from pathlib import Path
import hashlib,json,sys,shutil,re,io,zipfile
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/floor-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r11-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/(n+'R11');g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==r['sha256']==sha(src/r['file']);assert sha(q)==sha(src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'cache_path':str(cache.relative_to(H)),'params':q.read_text().split('[params]')[1].strip()})
 (src.parent/'DRAFT_STATUS.json').write_text(json.dumps({'id':id,'active_revision':src.parent.name,'runtime_path':str(dst.relative_to(H)),'status':'REVISION_REQUIRED_DRAFT_NATIVE_STRICT_HOLD_FINAL_VISUAL_HOLD','source_geometry':g,'actual_native_strict_receipt':'work/map001/supplemental/architecture/floor-completion-pilot-001/checks/r11-native-float32-family-b.json','remaining':'A005 one actual native nonorthogonal tangent vertex (each instance) with failed separate UV phase-only R1.2 diagnostic; A006 actual microgeometry PhysicsServer diagnostic ray misses though exact indexed/native get_faces direct geometry passes, nominal real walking collider intentional. No full native/visual integration approval.'},indent=2)+'\n')
 if a['kind']=='tile':
  r12=src.parent.parent/('r12-first-pass-'+n.lower())/'native';rp=H/'assets/map001/architecture'/id/(n+'R12');h=json.loads((r12/'geometry.json').read_text());r12pins=[]
  for k,r in h['roles'].items():
   p=rp/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(r12/r['file'])==r['sha256'];shutil.copy2(q,r12/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];r12pins.append({'id':id,'role':k,'source_sha':sha(p),'sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size})
  (r12.parent/'REJECTED_DIAGNOSTIC.json').write_text(json.dumps({'id':id,'status':'REJECTED_DIAGNOSTIC_NOT_ACTIVE','scope':'Integer repeating vertical UV chart offset only, geometry unchanged; actual original tangent defect persists one vertex/4334. Do not select.', 'receipts':r12pins},indent=2)+'\n')
(D/'checks/r11-active-source-sidecar-pins.json').write_text(json.dumps({'scope':'Exact active R1.1 source/native importer raw sidecar and cache hashes, no cache payload.','entries':pins},indent=2)+'\n')
# Existing canonical source refs actual exactly relocated with prior registered import settings; record exact role-specific source and cache identities.
old=[];t=H/'sourcekit/bramridge'
for p in sorted(t.iterdir()):
 if not p.is_file()or p.suffix in ['.import','.uid','.unwrap_cache']:continue
 q=Path(str(p)+'.import');r={'runtime_source':str(p.relative_to(H)),'actual_repository_source':'work/map001/assets/03/K-CERAMIC_TILE-002/r1/production/'+p.name,'source_sha':sha(p),'bytes':p.stat().st_size}
 if q.exists():
  cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];r.update({'sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'params':q.read_text().split('[params]')[1].strip()})
 old.append(r)
(D/'checks/actual-existing-bramridge-native-reference-pins.json').write_text(json.dumps({'scope':'Actual exact selected original source/material resources and native imported caches. Reference only, not copied repository bodies. Actual runtime res://sourcekit/bramridge path matches original source importer.','entries':old},indent=2)+'\n')
a=D/'checks/r11-native-edge-uv-actual-indexed.json';b=D/'checks/r11-native-edge-uv-float32-b.json';assert a.read_bytes()==b.read_bytes()
(D/'checks/exact-duplicate-native-edge-export-proof.json').write_text(json.dumps({'original_sha':sha(a),'repeat_sha':sha(b),'actual_exact_bytes':a.stat().st_size,'scope':'Original exact edge source raw file included, duplicate repeat local retained, omitted only from ordinary handoff.'},indent=2)+'\n')
paths=sorted(p for p in (B/'work').rglob('*')if p.is_file()and p!=b);entries=[];z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as f:
 for p in paths:
  b0=p.read_bytes();rel=str(p.relative_to(B));entries.append({'path':rel,'body':str(p),'bytes':len(b0),'sha256':hashlib.sha256(b0).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(b0)}\0'.encode()+b0).hexdigest()});f.writestr(rel,b0)
out=B.parent/'FloorCompletionTwoDrafts-native-reference-source-held-exact-ordinary-1230.json';out.write_text(json.dumps({'scope':'Two genuine original 2m static floor modules active R1.1 source, exact original ceramic references only and original failed R1/R1.2 diagnostics preserved. Actual original floor seam and unmodified controller pass; strict native tangent and microgeometry diagnostic ray hold remains, source direct geometry proof separate, no final visual or whole integration.','entries':entries},indent=2)+'\n');print(out,len(entries),sum(e['bytes']for e in entries),len(z.getvalue()),sha(out), 'active import pins',len(pins),'old references',len(old))
