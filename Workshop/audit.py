"""Compare against Mill. Check saved scene, physical outcomes, plate files and module usage."""
import csv,sys,collections,hashlib,json,shutil
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent
D=P/'records';A=P.parent/'Refinement/records'
sys.path.insert(0,str(P.parent/'DOT-FPS-Production-v7/remediation'))
from paths import analyze,load
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
a,b=[load(p/'candidate.json') for p in [A,D]]
assert a['scene']==digest(A.parent/'Freight-A-Mill.blend')
assert b['scene']==digest(P/'Freight-A-Forge.blend')
assert a['controls']==b['controls'] and a['images']==b['images']
p,q=[load(d/'reopen.json') for d in [A,D]]
assert [k for k in p if p[k]!=q[k]]==['source','faces']
assert q['source']==b['scene']
w=load(D/'windows.json');assert w['scene']==b['scene']
assert w['tests']==load(A/'windows.json')['tests'] and all(i['ok'] for i in w['tests'])
assert load(D/'verified.json')==load(A/'verified.json')
r=analyze(load(D/'candidate-paths.json'),b,load(P.parent/'DOT-FPS-Production-v7/remediation/kit/lab/data/A.json'))
assert [v['lanes'][0]['width'] for v in r['bays'].values()]==[1083.5,722.501]
(D/'lanes.json').write_text(json.dumps(r,indent=1))
phys=load(D/'physical.json');assert phys['source']==b['scene'] and sum(phys['glass'].values())==140
for row in phys['fans'].values():
 assert row['lowest_mm']>=315 and set(row['hits'])=={'support','exchanger','rotor','guard'} and sum(row['hits'].values())==2880
old=a['records'];new=b['records']
stats=collections.Counter();changes=[]
for n in sorted(set(old)|set(new)):
 u,v=old.get(n),new.get(n)
 if u and v:
  assert u['family']==v['family']
  diff=', '.join(k for k in ('placement','shape','finish','role') if u[k]!=v[k])
  state='Reworked' if diff else 'Retained'
 elif u:state='Retired';diff='Replaced by open cassettes and lapped pans'
 else:state='Added';diff='New assembly'
 fam=(v or u)['family']
 if fam=='masonry':assert state=='Retained'
 stats[state]+=1;changes.append((fam,n,state,diff or 'Same signatures'))
with (P/'Ledger.csv').open('w',newline='') as f:
 c=csv.writer(f);c.writerow(['Family','Part','Disposition','Comparison to Mill']);c.writerows(changes)
print('Mill → Forge',dict(stats),len(new),'eligible objects',q['faces']-p['faces'],'additional stored polygons')
print('Unchanged controls, image bytes, portals, seams and window probes',len(w['tests']))
print('Fan probes',sum(sum(row['hits'].values()) for row in phys['fans'].values()))
names='fan throat east oblique ribbon office lateral aisle in04 interior street reverse roof plant yard fan-clay'.split()
files=[]
for key in names:
 path=P/'plates'/(key+'-mill.png')
 if not path.exists():shutil.copy2(A.parent/'plates'/path.name,path)
 files.extend([path,P/'plates'/(key+'-forge.png')])
for k in ('lateral','ribbon'):
 probe=[P/'plates'/(k+'-'+n+'.png') for n in ['muted','lit']]
 files+=probe
 src,dst=[np.asarray(Image.open(f),dtype='f') for f in probe]
 delta=(abs(src-dst).mean(2)>12).mean()
 assert delta>.01
 print(k,round(100*delta,1),'percent of pixels changed by >12 levels in the reflection check')
if '--ready' in sys.argv:
 defs=load(D/'assets.json');tests=load(D/'placements.json')
 counts=collections.Counter(k for shot in tests.values() for k,_ in shot)
 assert set(counts)==set(defs) and len(counts)==60 and len(tests)==10
 for stage,placements in tests.items():
  assert all(any(x==stage[:2]+' '+r for x,_ in placements) for r in ('Portal','Landmark','Service wall','Equipment','Glazing','Extractor')),stage
  files.append(P/'plates'/('map'+stage[:2]+'.png'))
 with (P/'Modules.csv').open('w',newline='') as f:
  c=csv.writer(f);c.writerow(['Asset','Setting','Use','Objects','Stored polygons','Placements','Mesh bounds in mm'])
  for k,v in defs.items():
   c.writerow([k,v['place'],v['description'],v['objects'],v['polygons'],counts[k],v['extent_mm']]);files.append(P/'thumbnails'/(k.replace(' ','-')+'.png'))
 assert len(files)==106
 hashes={}
 for f in files:
  with Image.open(f) as im:im.verify()
  hashes[str(f.relative_to(P))]=digest(f)
 print('Validated',len(files),'PNG files and',sum(counts.values()),'instances of',len(defs),'collections')
 for f in ('Forge-Library.blend','Freight-A-Forge.blend','Assembly-Studies.blend'):hashes[f]=digest(P/f)
 (D/'hashes.json').write_text(json.dumps(hashes,indent=1))
