"""Audit the reopened file, including both route deletion controls for each aperture."""
from pathlib import Path
import csv,sys,json,collections,hashlib
P=Path(__file__).resolve().parent
V=P.parent/'DOT-FPS-Production-v7/remediation'
sys.path.insert(0,str(V))
from paths import analyze,load
A=P.parent/'Forecourt/records/full';B=P/'records'
old=load(A/'candidate.json');new=load(B/'candidate.json')
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert digest(P/'Freight-A-Mill.blend')==new['scene']
assert digest(P.parent/'Forecourt/Freight-A-Contact.blend')==old['scene']
assert old['controls']==new['controls']
assert all(new['images'][k]==v for k,v in old['images'].items())
for n in ('larch.png','tooling.png'):assert new['images'][n]==digest(P/n)
if (B/'fit.json').exists():
 fit=load(B/'fit.json')
 assert fit['source']==new['scene']
 assert all(min(v.values())>0 and sum(v.values())==288 for k,v in fit.items() if k.startswith('fan '))
summary={}
for parent,inv in [(A,old),(B,new)]:
 path=analyze(load(parent/'candidate-paths.json'),inv,load(V/'kit/lab/data/A.json'))
 print(parent.name,{k:v['lanes'][0] for k,v in path['bays'].items()})
 summary[parent.name]=path
(B/'lanes.json').write_text(json.dumps(summary,indent=2))
a=load(A/'reopen.json');b=load(B/'reopen.json')
print('Scene delta',[(k,b[k]) if k in ['faces','packed','source'] else k for k in a if b[k]!=a[k]])
for k in a['portals']:
 d=a['portals'][k];e=b['portals'][k]
 delta=[(j,l,r) for j,(l,r) in enumerate(zip(d['rays'],e['rays'])) if l!=r]
 print(k,'changed rays',len(delta),delta[:1],'same screws',d['screws']==e['screws'])
assert a['portals']==b['portals']
assert a['source']==old['scene'] and b['source']==new['scene']
for k in ['gates','seams','engine','layout_key','panels']:assert a[k]==b[k]
probes=load(B/'windows.json')
assert probes['scene']==new['scene'] and probes['tests']==load(A/'windows.json')['tests']
assert len(probes['tests'])==352 and all(w['ok'] for w in probes['tests'])
assert all(load(B/'verified.json')[k]==v for k,v in load(A.parent/'verified.json').items() if k!='packed_maps')
rows=[];counts=collections.defaultdict(collections.Counter)
reasons={
'ground':'Preserve the clipped water, slab elevations and drainage. Disturb the swept lanes and selected joint margins only.',
'lining':'Keep measured jamb cores, gaskets, sill and rough opening. Fasten the receiver and dress the rear return.',
'barriers':'Keep post profiles and impact positions. Centre each scrape on the existing dent and roll the closure.',
'interior':'Keep structural runners and load positions. Seat the new fittings within the previous outer face.',
'services':'Keep downpipe routes. Exchange filled ends for cast open outlets and join the clamp stack.',
'roof':'Keep seam direction, flashing and unit footprint. Open the guards and flues, support each assembly.',
'upper glass':'Keep pane pitch and first surface. Deepen the volume behind the lights and return the head flashing.',
'lights':'Keep the positions and lens dimensions. Add cage, end castings and electrical connections.',
'signs':'Keep the lettering and arrows readable. Support the service sign and vary chipped returns.',
'context':'Retain shed positions. Fit lockable shutters and finish the background silhouette.',
'masonry':'Reference control. Preserve source geometry, transform, material response and bond.',
'concrete':'Retain the registered pit field. Break up the return edges, seat form ties and vary exposed aggregate.',
'switch':'Keep indexed front, grip, dial and hinges. Add field seal, clasp and rubbed details.',
'meter':'Keep dial and louver pitch. Fit a visor, service seal, catch and lock detail.',
'window':'Keep every sampled first surface. Overlay rough reflections and fit the blind stops.',
'office trim':'Maintain aperture, drip and corner fit. Add paired sill supports and finish exposed hardware.',
'room':'Keep the dispatch layout and counter height. Fit a clock, active console, files and shelf indices.',
'reflection':'Replace reflection proxies with the transfer yard. Use one position for both direct and reflected rays.',
'vents':'Retain the blade angle and spacing. Add wire, lift handles, rails and a framed identification plate.',
'structure':'Maintain footing and damp course height. Close their front edge with clips and flashing.'}
for n in sorted(set(old['records'])|set(new['records'])):
 l=old['records'].get(n);r=new['records'].get(n);fam=(r or l)['family']
 if not l:state='Added';diff='new assembly or lettering'
 elif not r:state='Retired';diff={'roof':'cowl, air gap and guard replacement','services':'open cast outlet','reflection':'full transfer yard'}[fam]
 else:
  assert l['family']==fam
  changes=[k for k in ('shape','placement','finish','role') if l[k]!=r[k]]
  state='Reworked' if changes else 'Retained'
  diff=', '.join(changes) or 'same measured signatures'
 counts[fam][state]+=1
 rows.append([fam,n,state,diff,reasons[fam]])
assert set(counts)==set(load(V/'criteria.json'))
assert counts['masonry']=={'Retained':12}
print('Faces',b['faces'],b['faces']-a['faces'],'Packed',b['packed'])
for k,v in sorted(counts.items()):print(k,dict(v))
print('Totals',sum(counts.values(),collections.Counter()))
with (P/'Parts.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Family','Part','Disposition','Change','Family decision']);w.writerows(rows)
(B/'summary.json').write_text(json.dumps(dict(families=counts,reasons=reasons,faces=b['faces'],added_faces=b['faces']-a['faces'],controls=new['controls'],source=old['scene'],candidate=new['scene'],review='HOLD'),indent=2))
for k,v in path['bays'].items():
 prior=summary['full']['bays'][k]['lanes'][0]['width']
 assert v['lanes'][0]['width']>=prior, 'reduced clear width'
