"""Bounded unique R2 delta; every unchanged source/output body pinned to exact R1, no stock duplication."""
from pathlib import Path
import json,hashlib,zipfile
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-STREET_SIGN-005';pfx='work/map001/assets/02/B-STREET_SIGN-005/r2/'
def row(p,n):
 assert p.is_file() and not p.is_symlink()
 b=p.read_bytes();return {'archive_path':n,'local_path':str(p),'canonical_path':pfx+n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
r1=R.parent/'havencross';old=json.loads((r1/'source-handoff.json').read_text());oldr={q['archive_path']:q for q in old['ordinary_files']}
archive1=R.parent/'Map001-Havencross-Original-Unique-Source-Delta-R1.zip';rb1=r1/'readback'/archive1.name;assert archive1.read_bytes()==rb1.read_bytes()
with zipfile.ZipFile(rb1)as z:
 assert z.testzip() is None
 for q in oldr.values():
  b=z.read(q['archive_path']);assert hashlib.sha256(b).hexdigest()==q['sha256'] and b==Path(q['local_path']).read_bytes()
files=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))if q.name!='prior-reference-map.json']
files +=[(R/'proof'/n,'proof/'+n)for n in ('import.log','master.log','native-first-run.log','native-second-run.log','first-fits.log')]
files +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
files +=[(R/'restore-project.godot','production/project.godot'),(P/'verify_havencross.gd','production/verify_havencross.gd'),(P/'verify_havencross.gd.uid','production/verify_havencross.gd.uid')]
allrows=[row(p,n)for p,n in files];keep=[];refs=[]
for (p,n),q in zip(files,allrows):
 o=oldr.get(n)
 if o and o['sha256']==q['sha256']:
  refs.append({'restore_path':n,'prior_canonical_path':o['canonical_path'],'bytes':q['bytes'],'sha256':q['sha256'],'git_blob':q['git_blob']})
 else:keep.append((p,n))
ref=R/'proof/prior-reference-map.json';ref.write_text(json.dumps({'scope':'Exact R1 source archive and ordinary Git paths. Retrieve unchanged prior bytes before restoring R2 native/source tree; no duplicate bodies in revision delta.','previous_source_archive_sha256':hashlib.sha256(archive1.read_bytes()).hexdigest(),'rows':refs},indent=2)+'\n')
keep.append((ref,'proof/prior-reference-map.json'))
rows=[row(p,n)for p,n in keep];ed=R/'Havencross_Original_Editable_R2.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-STREET_SIGN-005','revision':'r2','ordinary_files':rows,'editable_lfs_held':row(ed,ed.name),'unchanged_r1_reference_only':refs,'existing_shared_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_utility_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'existing_actual_wall_receiver_reference_only':json.loads((R/'proof/registered-wall-receiver.json').read_text()),'status':'R2 localized junction native validated; actual optical comparison pending'},indent=2)+'\n')
keep +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(q,n)for q,n in keep];a=R/'Map001-Havencross-R2-Unique-Junction-and-Material-Source-Delta.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
 for q,n in keep:z.write(q,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip() is None
assert a.stat().st_size<=1_000_000
print(a,len(rows),sum(q['bytes']for q in rows),a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1,'reference-only exact prior',len(refs),sum(v['bytes']for v in refs),'ordinary manifest',hashlib.sha256((R/'source-handoff.json').read_bytes()).hexdigest())
