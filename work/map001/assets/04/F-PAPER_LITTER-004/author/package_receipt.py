"""Prepare a reproducible ordinary-asset review archive and a file manifest.
Usage: python author/package_receipt.py core | visual
Core/visual are accurately labeled. No Git operation, LFS substitute or permanent upload.
"""
from pathlib import Path
import hashlib,json,zipfile,sys,datetime
P=Path(__file__).resolve().parents[1];K=sys.argv[1]; assert K in ('core','visual'); ev=P/'proof'
def sha(file):
 return hashlib.sha256(file.read_bytes()).hexdigest()
files=[P/'README.md',*(x for x in (P/'author').rglob('*') if x.is_file() and '__pycache__' not in x.parts),*(x for x in (P/'production').rglob('*') if x.is_file() and '.godot' not in x.parts)]
for name in ['source-build.json','geometry-independent.json','native-cold-run.json','native-rehomed.json','punch-measure.json']:
 f=ev/name
 if f.is_file():files.append(f)
if K=='visual':
 files.extend(x for x in (P/'previews').rglob('*') if x.is_file())
 files.extend(x for x in [ev/'camera-ledger.json',ev/'comparison.json',ev/'R1_before.png',ev/'R2_punch_regression.png',ev/'review-notes.md'] if x.is_file())
uf={str(x.relative_to(P)):x for x in files}
rows=[{'path':n,'bytes':f.stat().st_size,'sha256':sha(f)} for n,f in sorted(uf.items())]
receipt={'asset_id':'F-PAPER_LITTER-004','name':'Mere District transfer','revision':'R3','category':'F – paper litter','producer':'04 destruction/clutter','status':'VALIDATING' if K=='core' else 'REVIEW_PENDING','note':'Technical gates only; native render, in-map placement and independent aesthetic quality are separate and unverified. Not integrated or approved.','original_sources':['author/author_ticket.py','production/meshes/SM_URB_TransferStub_004_Near.obj','production/meshes/SM_URB_TransferStub_004_Far.obj'],'native_prefab':'production/F-PAPER_LITTER-004.tscn','source_aspect':'77 × 40 mm unbent; Godot +Y-up; nominal thickness .15–.168 mm','runtime_meshes':'2620 / 524 triangles; 1.8m switch, 14m cull; no collision for paper litter','licensing':'Original project art incl fiction-only print. Rasterized system DejaVu type; no font supplied. See author/FONT-NOTICE.txt.','native_test':'Godot 4.8 stable, 33/33 checks + clean relocated startup/import','preview_type':'actual Blender Cycles CPU/AgX renders from native OBJ+channels; not a Godot capture' if K=='visual' else 'Not in core archive; visual inspection pending','inventory':rows}
data=(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n').encode();(ev/('package-'+K+'.json')).write_bytes(data)
dest=P.parent/('F-PAPER_LITTER-004-R3-'+K+'.zip')
def member(z,name,data,compress=zipfile.ZIP_DEFLATED):
 zi=zipfile.ZipInfo(name,date_time=(2026,12,24,0,0,0));zi.external_attr=0o100644<<16;zi.compress_type=compress;z.writestr(zi,data,compresslevel=6 if compress==zipfile.ZIP_DEFLATED else None)
with zipfile.ZipFile(dest,'w') as z:
 for n,f in sorted(uf.items()):member(z,n,f.read_bytes(),zipfile.ZIP_STORED if f.suffix.lower() in ('.jpg','.png') else zipfile.ZIP_DEFLATED)
 member(z,'receipt.json',data)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
h=sha(dest); extra={'name':dest.name,'bytes':dest.stat().st_size,'sha256':h,'inner_pins_checked':len(rows),'complete_3d_source':True,'review_disposition':'technical candidate; not approved; not integrated','scope':K}
(ev/('archive-'+K+'.json')).write_text(json.dumps(extra,indent=2)+'\n');print(extra)
