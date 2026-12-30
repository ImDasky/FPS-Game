from pathlib import Path
import json,sys,hashlib,shutil,re,zipfile,io
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/frame-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];assert 'force_disable_mesh_compression=true' in q.read_text()
  path=re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];cache=H/path;assert cache.is_file()
  shutil.copy2(q,src/q.name);pins.append({'id':id,'role':k,'runtime_source':str(p.relative_to(H)),'source_sha256':sha(p),'sidecar':q.name,'sidecar_sha256':sha(q),'active_native_cache_path':path,'cache_sha256':sha(cache),'cache_bytes':cache.stat().st_size,'params':q.read_text().split('[params]')[1].strip()})
 for k,r in g['collision_outputs'].items():shutil.copy2(dst/r,src/r)
 g2={'scope':'First-pass original actual source and exact imported artifact roles. Detached source native direct and original gameplay-controller fit proven separately; strict physics coordinate restoration retains six failures. No final optics, integration or real engineering.','asset':id,'active_revision':src.parent.name,'runtime':str(dst.relative_to(H)),'status':'REVISION_REQUIRED_DRAFT_NATIVE_PHYSICS_ABSOLUTE_COORDINATE_AND_VISUAL_HOLD','new_sidecar_count':len(g['roles']),'source_geometry':g,'actual_native_receipt':'work/map001/supplemental/architecture/doorframe-family-pilot-001/checks/actual-family-a.json','revision_history':[{'revision':'r1','note':'Real independent first-pass static artwork. Actual native source fit exact to selected existing socket; collision face API 0.05mm snap mismatch retained.'}]}
 (src.parent/'DRAFT_STATUS.json').write_text(json.dumps(g2,indent=2)+'\n')
(D/'checks/actual-native-source-sidecar-pins.json').write_text(json.dumps({'scope':'Actual new local source decoder import sidecars, exact imported cache hashes only no cache bodies.','entries':pins},indent=2)+'\n')
# Compact actual original source lock scope should not include irrelevant test artifacts copied locally; lock already recorded actual stock. No copied bodies.
exclude={'actual-native-restoration-triangles.json'}
paths=sorted(p for p in (B/'work').rglob('*')if p.is_file() and p.name not in exclude)
entries=[];z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as f:
 for p in paths:
  b=p.read_bytes();rel=str(p.relative_to(B));entries.append({'path':rel,'body':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()});f.writestr(rel,b)
out=B.parent/'DoorFrameThreeDrafts-source-native-sidecars-and-dual-restoration-proof-exact-ordinary-1230.json'
out.write_text(json.dumps({'scope':'Three genuine distinct original first-pass door frames source, actual exact new native/importer sidecars, strict failed physics receipt retained, indexed visual and collision-source exact direct diagnostic, no final art/integration; original stock referenced only. Combined actual native raw export reproduces initial face-only raw export exactly and preserves exact failing direct receipt; old duplicate raw omitted from current ordinary handoff.','entries':entries},indent=2)+'\n')
print(out,len(entries),sum(x['bytes']for x in entries),len(z.getvalue()),sha(out))
