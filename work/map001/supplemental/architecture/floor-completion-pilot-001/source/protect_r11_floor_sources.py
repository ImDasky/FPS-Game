from pathlib import Path
import hashlib,json,sys,shutil,re
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/floor-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 n=a['name'];id=a['id'];src=B/'work/map001/assets/01'/id/('r11-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/(n+'R11');g=json.loads((src/'geometry.json').read_text())
 for k,r in g['roles'].items():
  p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==r['sha256']==sha(src/r['file']);shutil.copy2(q,src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'source_sha':sha(p),'sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'runtime_source':str(p.relative_to(H)),'params':q.read_text().split('[params]')[1].strip()})
(D/'checks/r11-actual-native-sidecar-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
