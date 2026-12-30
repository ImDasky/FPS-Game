from pathlib import Path
import hashlib,json,sys,io,zipfile,shutil,re
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/balcony-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r11-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/(n+'R11');g=json.loads((src/'geometry.json').read_text())
 for rec in [g]+([g['terminal']]if 'terminal'in g else[]):
  for k,r in rec['roles'].items():
   p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];assert 'force_disable_mesh_compression=true'in q.read_text();shutil.copy2(q,src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'revision':src.parent.name,'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'sidecar_sha':sha(q),'sidecar_name':q.name,'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'cache_path':str(cache.relative_to(H)),'params':q.read_text().split('[params]')[1].strip()})
  for k,r in rec['collision_outputs'].items():shutil.copy2(dst/r,src/r)
 (src.parent/'DRAFT_STATUS.json').write_text(json.dumps({'id':id,'active_revision':src.parent.name,'runtime_source_path':str(dst.relative_to(H)),'status':'VALIDATING_NATIVE_PHYSICAL_SCOPE_PASS_FINAL_VISUAL_HOLD','source_geometry':g,'actual_final_native_receipt':'work/map001/supplemental/architecture/balcony-family-pilot-001/checks/r11-native-axis-family-a.json','art':'Native GPU, final visuals/quality, game integration not approved. Static fictional art only.'},indent=2)+'\n')
(D/'checks/active-native-source-sidecar-pins.json').write_text(json.dumps({'scope':'Exact active source, actual raw importer sidecar and native cache hashes; no cache bodies.','entries':pins},indent=2)+'\n')
# Current exact old receiving source importer proof, no new duplicate stock.
old=[]
for pat in ['assets/map001/architecture/A-FLOOR-002/HarecroftScoredScreed/*.obj.import','assets/map001/architecture/A-STAIR_LANDING-002/HarthfordWideExteriorStoop/*.obj.import','assets/map001/architecture/A-STOREFRONT-001/BramleyCenteredPictureShop/*.obj.import']:
 for q in sorted(H.glob(pat)):
  p=Path(str(q)[:-7]);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];assert cache.exists();old.append({'runtime_source':str(p.relative_to(H)),'source_sha':sha(p),'sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size})
(D/'checks/actual-old-receiver-importer-pins.json').write_text(json.dumps({'scope':'Actual unchanged existing receiver import artifacts; proof references only.','entries':old},indent=2)+'\n')
paths=sorted(p for p in (B/'work').rglob('*')if p.is_file());entries=[];z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as f:
 for p in paths:
  b=p.read_bytes();rel=str(p.relative_to(B));entries.append({'path':rel,'body':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()});f.writestr(rel,b)
out=B.parent/'BalconyThreeDrafts-native-controller-corner-overlap-and-sidecars-exact-ordinary-1230.json';out.write_text(json.dumps({'scope':'Three genuinely distinct original physical balcony/deck art candidates, all R1.1 actual corrected corners or terminal coping; preserve exact old R1 native source and measured overlap and fixture axis failures. Actual native visual geometry/physical contact/controller passes only, final optics/whole/AAA held. No existing stock bodies republished.','entries':entries},indent=2)+'\n');print(out,len(entries),sum(e['bytes']for e in entries),len(z.getvalue()),sha(out), 'active_imports',len(pins))
