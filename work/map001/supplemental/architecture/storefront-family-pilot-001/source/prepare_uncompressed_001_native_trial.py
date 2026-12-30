from pathlib import Path
import json,hashlib,sys,re
B=Path(sys.argv[1]);H=B/'host';S=Path(__file__).resolve().parents[1];C=S/'checks';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=B/'work/map001/assets/01/A-STOREFRONT-001/r1-first-pass-bramleycenteredpictureshop/native';g=json.loads((a/'geometry.json').read_text());d=H/'assets/map001/architecture/A-STOREFRONT-001/BramleyCenteredPictureShop';pins={}
for k in ['Near','Far']:
 q=g['roles'][k]['file'];p=d/(q+'.import');old=a/p.name;assert sha(p)==sha(old)and sha(d/q)==g['roles'][k]['sha256'];t=p.read_text();assert t.count('force_disable_mesh_compression=false')==1
 cache=H/re.search(r'^path="res://(.+)"$',t,re.M).group(1);before=sha(cache)
 p.write_text(t.replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true'))
 pins[k]={'source_unchanged_sha256':sha(d/q),'original_sidecar_sha256':sha(old),'trial_sidecar_sha256':sha(p),'old_native_cache_sha256':before,'intent':'Preserve exact authored millimetre-scale rough opening; no source geometry/threshold change.'}
(C/'uncompressed-001-trial-before.json').write_text(json.dumps(pins,indent=2)+'\n')
