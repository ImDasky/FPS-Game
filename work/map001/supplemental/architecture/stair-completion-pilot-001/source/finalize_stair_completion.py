from pathlib import Path
import hashlib,json,sys,shutil,re,io,zipfile
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/stair-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 n=a['name'];id=a['id'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];assert 'force_disable_mesh_compression=true'in q.read_text();shutil.copy2(q,src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'actual_sidecar_sha':sha(q),'native_cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'cache_path':str(cache.relative_to(H)),'params':q.read_text().split('[params]')[1].strip()})
 shutil.copy2(dst/g['rail_collision'],src/g['rail_collision']);assert sha(dst/g['rail_collision'])==sha(src/g['rail_collision'])
 (src.parent/'DRAFT_STATUS.json').write_text(json.dumps({'id':id,'active_revision':src.parent.name,'actual_runtime_source':str(dst.relative_to(H)),'status':'VALIDATING_ACTUAL_SCOPED_NATIVE_PASS_FINAL_VISUAL_HOLD','source_geometry':g,'actual_native_receipt':'work/map001/supplemental/architecture/stair-completion-pilot-001/checks/native-family-a.json','limitations':'Original native controller verified in detached fixture only; actual nominal stair proxy vs source profile measured, original existing near/far stair edge mismatch retained. No final optical/AAA/live game or real stair guard engineering.'},indent=2)+'\n')
(D/'checks/actual-native-source-sidecar-pins.json').write_text(json.dumps({'scope':'Actual exact active imported source and raw importer sidecar plus native cache SHA pins. No cache payload.','entries':pins},indent=2)+'\n')
old=[]
for pat in ['assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/*.obj.import','assets/map001/architecture/A-STAIR_LANDING-003/BramwellStraightResidentialFlight/*.obj.import']:
 for q in sorted(H.glob(pat)):
  p=Path(str(q)[:-7]);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];old.append({'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'actual_sidecar_sha':sha(q),'native_cache_sha':sha(cache),'cache_bytes':cache.stat().st_size})
(D/'checks/exact-existing-native-receiver-importer-pins.json').write_text(json.dumps({'scope':'Actual unchanged prior native source importer/cache references, no copied stock.','entries':old},indent=2)+'\n')
paths=sorted(p for p in (B/'work').rglob('*')if p.is_file());entries=[];z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as f:
 for p in paths:
  b=p.read_bytes();rel=str(p.relative_to(B));entries.append({'path':rel,'body':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()});f.writestr(rel,b)
out=B.parent/'StairCompletionTwoDrafts-native-controller-source-sidecars-exact-ordinary-1230.json';out.write_text(json.dumps({'scope':'Two distinct original remaining stair/landing artwork drafts, genuine actual native original-source fixture and unmodified original movement controller, exact visible stair proxy difference and original mixed edge source residual. No final visual/GPU/whole/lifecycle integration approval, no copied existing source stock.','entries':entries},indent=2)+'\n');print(out,len(entries),sum(e['bytes']for e in entries),len(z.getvalue()),sha(out),'active source importer pins',len(pins))
