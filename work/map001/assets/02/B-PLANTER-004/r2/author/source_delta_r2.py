"""Bounded unique original R2 source revision, exact R1 shared bodies reference-only."""
from pathlib import Path
import json,hashlib,zipfile
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-PLANTER-004';O=R.parent/'rookery-court';pfx='work/map001/assets/02/B-PLANTER-004/r2/'
def row(p,n):
 b=p.read_bytes();return {'archive_path':n,'local_path':str(p),'canonical_path':pfx+n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
old=json.loads((O/'source-handoff.json').read_text());oldr={q['archive_path']:q for q in old['ordinary_files']};p=O/'readback/Map001-Rookery-Court-Original-Unique-Masonry-Source-R1.zip';assert p.read_bytes()==(O/p.name).read_bytes()
with zipfile.ZipFile(p)as z:
 assert z.testzip()is None
 for q in oldr.values():
  b=z.read(q['archive_path']);assert hashlib.sha256(b).hexdigest()==q['sha256']and b==Path(q['local_path']).read_bytes()
files=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))+sorted((R/'proof').glob('*.log'))if q.name!='prior-reference-map.json']
files +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
files +=[(P/n,'production/'+n)for n in ('project.godot','verify_rookery.gd','verify_rookery.gd.uid')]
keep=[];refs=[]
for src,n in files:
 q=row(src,n);o=oldr.get(n)
 if o and o['sha256']==q['sha256']:
  refs.append({'restore_path':n,'prior_canonical_path':o['canonical_path'],'bytes':q['bytes'],'sha256':q['sha256'],'git_blob':q['git_blob']})
 else:keep.append((src,n))
pr=R/'proof/prior-reference-map.json';pr.write_text(json.dumps({'scope':'Reconstruct R2 ONLY from exact new source delta plus unchanged prior R1 archive blobs and registered existing source/receiver stock by SHA. No raw stock copy.','r1_archive_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':refs},indent=2)+'\n');keep.append((pr,'proof/prior-reference-map.json'))
rows=[row(q,n)for q,n in keep];ed=R/'Rookery_Court_Original_Editable_R2.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-PLANTER-004','revision':'r2','ordinary_files':rows,'editable_lfs_held':row(ed,ed.name),'unchanged_r1_reference_only':refs,'existing_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_exact_original_grade_reference_only':json.loads((R/'proof/registered-sidewalk-geometry.json').read_text()),'status':'NATIVE_VERIFIED, optical unperformed due actual platform image output limit; whole held'},indent=2)+'\n')
keep +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(q,n)for q,n in keep];a=R/'Map001-Rookery-Court-R2-Unique-Physical-Relief-and-UV-Source-Delta.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for q,n in keep:z.write(q,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip() is None
assert a.stat().st_size<=1_000_000
print('ordinary',len(rows),sum(q['bytes']for q in rows),'manifest',hashlib.sha256((R/'source-handoff.json').read_bytes()).hexdigest())
print(a.name,a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1,'unchanged refs:',len(refs),sum(q['bytes']for q in refs))
