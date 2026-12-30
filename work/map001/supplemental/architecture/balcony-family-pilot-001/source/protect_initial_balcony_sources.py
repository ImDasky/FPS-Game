from pathlib import Path
import hashlib,json,sys,shutil,re
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/balcony-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();pins=[]
for a in R['assets']:
 id=a['id'];n=a['name'];src=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/n;g=json.loads((src/'geometry.json').read_text())
 for rec in [g]+([g['terminal']]if 'terminal'in g else[]):
  for k,r in rec['roles'].items():
   p=dst/r['file'];q=p.with_suffix('.obj.import');assert sha(p)==sha(src/r['file'])==r['sha256'];shutil.copy2(q,src/q.name);cache=H/re.search(r'^path="res://(.*)"$',q.read_text(),re.M)[1];pins.append({'id':id,'role':k,'source_sha256':sha(p),'runtime_source':str(p.relative_to(H)),'actual_sidecar_sha':sha(q),'cache_sha':sha(cache),'cache_bytes':cache.stat().st_size,'params':q.read_text().split('[params]')[1].strip()})
  for k,r in rec['collision_outputs'].items():shutil.copy2(dst/r,src/r)
(D/'checks/original-native-sidecar-pins.json').write_text(json.dumps(pins,indent=2)+'\n')
