from pathlib import Path
import hashlib,json,sys,shutil,re,zipfile,io
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/door-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[];oldpull=[]
for a in R['assets']:
 id=a['id'];n=a['name'];corr=a['kind']=='planks';rev='r11-first-pass-'if corr else'r1-first-pass-';src=B/'work/map001/assets/01'/id/(rev+n.lower())/'native';dst=H/'assets/map001/architecture'/id/(n+('R11'if corr else ''));g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==r['sha256']==sha(src/r['file']);assert 'force_disable_mesh_compression=true'in q.read_text();cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1]
  if not (src/q.name).exists():shutil.copy2(q,src/q.name)
  else:assert sha(src/q.name)==sha(q)
  pins.append({'id':id,'role':k,'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'actual_sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'cache_path':str(cache.relative_to(H)),'params':q.read_text().split('[params]')[1].strip()})
 for k,r in g['collision_outputs'].items():assert sha(src/r)==sha(dst/r)
 for r in g['original_pull_references']:
  p=H/r['runtime_source'];q=p.with_suffix('.obj.import');assert sha(p)==r['actual_source_sha256'];cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];oldpull.append({'id':id,'runtime_source':r['runtime_source'],'source_sha':sha(p),'actual_sidecar_sha':sha(q),'native_cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'actual_placement_m':r.get('actual_placement_m',[0,0,0])})
 (src.parent/'DRAFT_STATUS.json').write_text(json.dumps({'id':id,'active_revision':src.parent.name,'runtime_path':str(dst.relative_to(H)),'status':'REVISION_REQUIRED_DRAFT_PRIMARY_NATIVE_PASS_ADDITIONAL_CONTACT_API_AND_FINAL_VISUAL_HOLD','actual_native_source':g,'native_receipt':'work/map001/supplemental/architecture/door-completion-pilot-001/checks/native-r11-family-a.json','native_secondary_hold':'Actual native PhysicsServer thin gasket/decorative hardware rays 16/36; exact direct decoded source contact 24/24 passes after A007 actual measured board-seam relocation. No optics or operational hardware.'},indent=2)+'\n')
(D/'checks/active-native-source-sidecar-pins.json').write_text(json.dumps({'scope':'Exact active original new source raw importer sidecars/native cache pins. No cache binary or copied old stocks.','entries':pins},indent=2)+'\n')
(D/'checks/actual-original-pull-source-reference-pins.json').write_text(json.dumps({'scope':'Exact genuine existing decorative pull mesh refs reused, no new payload copies; actual placement scoped.','entries':oldpull},indent=2)+'\n')
paths=sorted(p for p in (B/'work').rglob('*')if p.is_file());entries=[];z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as f:
 for p in paths:
  b=p.read_bytes();rel=str(p.relative_to(B));entries.append({'path':rel,'body':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()});f.writestr(rel,b)
out=B.parent/'DoorCompletionThreeDrafts-native-actual-contact-held-exact-ordinary-1230.json';out.write_text(json.dumps({'scope':'Three genuine remaining original static architectonic door/frame drafts, active A006/A008 R1 and A007 corrected R1.1. Native primary physical scope pass; separate strict contact diagnostic held despite direct source actual proof. Exact original source and failure retained, no copied stock, no final optics/whole integration.','entries':entries},indent=2)+'\n');print(out,len(entries),sum(e['bytes']for e in entries),len(z.getvalue()),sha(out),'active sidecars',len(pins),'old pull refs',len(oldpull))
