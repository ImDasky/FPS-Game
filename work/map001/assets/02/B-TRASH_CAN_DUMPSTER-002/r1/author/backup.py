"""Explicit source custody. Make a physical recovery set with contents materialized, and a separate ordinary Git-only body manifest. Shared original textures are included in private recovery for offline native import; do not duplicate enrolled shared 2K blobs in the ordinary asset submission."""
import hashlib,json,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[1];W=R.parent.parent;dst='work/map001/assets/02/B-TRASH_CAN_DUMPSTER-002/r1/'
def body(p):
 b=p.read_bytes();return (b,dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
def files():
 a=[R/'README.md',R/'Fenwick_Source_R1.blend'];a+=list((R/'author').glob('*.py'));a+=list((R/'receiver').glob('*.*'))
 a += [p for p in (R/'production').rglob('*') if p.is_file() and '.godot' not in p.parts and p.suffix not in ('.import','.uid')]
 a += [p for p in (R/'proof').glob('*.json') if p.name not in ['native-find-floor.json','asset-registry.json']]
 a += [R/'proof/Fenwick-CPU-original.jpg'] # only finished evidence at time of source-first checkpoint; subsequent views separate handoff.
 return sorted(set(a))
rows=[];ordinary=[];Z=R.parent/'Map001-Fenwick-Source-First-Native-R1-20261228.zip'
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files():
  if not p.is_file():raise ValueError(p)
  b,d=body(p);rel=p.relative_to(R);entry=dict(path=rel.as_posix(),**d);rows.append(entry);z.writestr(rel.as_posix(),b)
  if p.suffix!='.blend' and 'RegisteredFinishes' not in p.parts:
   ordinary.append(dict(local_source=str(p.relative_to(W)),repository_destination=dst+rel.as_posix(),**d))
 z.writestr('SOURCE-IDENTITIES.json',json.dumps({'FENWICK_REAL_FILES':rows,'scope':'Source-first true native asset and actual editable .blend; no art/remote LFS assertion'},indent=2)+'\n')
with zipfile.ZipFile(Z) as z:
 assert z.testzip() is None
 for x in rows:assert hashlib.sha256(z.read(x['path'])).hexdigest()==x['sha256']
a=R.parent/'fenwick-native-ordinary.json';a.write_text(json.dumps({'scope':'Fenwick original retained first technical+optics source. Ordinary branch-only handoff. Shared registered scanned source originals already in Git at exact donor paths; physical Blender master in private source custody, not a Git upload. Additional improved photos may follow.','files':ordinary},indent=2)+'\n')
receipt={'name':Z.name,'bytes':Z.stat().st_size,'sha256':hashlib.sha256(Z.read_bytes()).hexdigest(),'crc_members':len(rows)+1,'ordinary_files':len(ordinary),'ordinary_source_bytes':sum(v['bytes'] for v in ordinary),'ordinary_manifest_sha256':hashlib.sha256(a.read_bytes()).hexdigest(),'blend':body(R/'Fenwick_Source_R1.blend')[1]}
(R.parent/'fenwick-source-custody.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
