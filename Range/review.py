from pathlib import Path
import json,csv,zipfile,hashlib
from PIL import Image
P=Path(__file__).resolve().parent
def read(name):return json.loads((P/name).read_text())
assets=read('records/assets.json');inspection=read('records/inspection.json')
assert len(assets)==150 and len(inspection)==10
notes=[
'Quay walk and customs counter. Test whether shutter depth masks the jetty approach.',
'Steep snow trusses and rescue store. Test dark clothing against the snow and rack gaps.',
'Windcatcher and pressure gallery. Inspect the arch returns and the floor beneath the piers.',
'Sawtooth roof and alternators. Check sightlines between the rail and machines.',
'Relay and instrument benches. The rehearsal above adds a new screen and track to this draft.',
'Rail crossing and ticket counter. Test the crossing height and contrast under the canopy.',
'Flood channel and intake gauges. Inspect the pipe returns and whether reeds conceal movement.',
'Furnace court and hot grilles. Check silhouettes against the glowing interior.',
'Feed hopper and paired belts. Inspect the gap beneath the conveyors from either side.',
'Barrel vault and engine cradles. Assess the open apron and light behind the turbine.']
data=dict(sites=read('records/sites.json'),assets=[{k:a[k] for k in ['role','label','code']} for a in assets.values()],notes=notes,proof=read('contact/proof.json'))
(P/'Review.html').write_text((P/'view.in').read_text().replace('__DATA__',json.dumps(data,ensure_ascii=False)))
with (P/'Modules.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Name','Setting','Role','Objects','Base faces','Width mm','Depth mm','Height mm','Origin','Instances in study','State'])
 for k,m in assets.items():
  role=m['role'];site=inspection[m['code']];count=site['placements'].get(role,0)
  origin='Ground' if role in ['Tree','Shrub','Accent','Groundcover','Rock'] else ('Bay centre, finished floor' if not count else 'Main door centre, finished floor')
  w.writerow([k,m['site'],role,m['objects'],m['faces'],*[r-l for l,r in m['bounds']],origin,count,'DRAFT'])
  if not count:assert m['bounds'][0]==[-2000,2000],(role,m['bounds'])
  with Image.open(P/'thumbs'/(m['code']+'-'+role+'.png')) as img:assert img.getbbox()
for d in ['records','plates','thumbs','contact/plates']:
 for path in (P/d).glob('*.png'):
  with Image.open(path) as im:im.verify()
print('Instances',sum(v['roots'] for v in inspection.values()),'rays',sum(v['rays'] for v in inspection.values()),'faces',sum(v['faces'] for v in assets.values()))
if (P/'README.md').exists():
 with zipfile.ZipFile(P/'Range-Library.zip','w') as z:
  for name in ['Range-Library.blend','blender_assets.cats.txt','Modules.csv','INSTALL.md']:z.write(P/name,'Range/'+name)
 with zipfile.ZipFile(P/'Range-Library.zip') as z:assert z.testzip()==None
 files=['Environments.blend','Range-Library.blend','contact/Relay.blend','contact/proof.json','records/assets.json','records/inspection.json','Range-Library.zip','Review.html']
 (P/'records/SHA256SUMS').write_text(''.join(hashlib.file_digest((P/f).open('rb'),'sha256').hexdigest()+'  '+f+'\n' for f in files))
