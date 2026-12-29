"""Create unique delta only. Explicitly excludes prior stock, all references, caches and repeated source helper."""
from pathlib import Path
import hashlib,json,zipfile
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/B-STREETLIGHT-003';prefix='work/map001/assets/02/B-STREETLIGHT-003/r1/'
def row(p):
 assert p.is_file() and not p.is_symlink(),p
 b=p.read_bytes();return {'archive_path':p.relative_to(R).as_posix(),'local_path':str(p),'canonical_path':prefix+p.relative_to(R).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
p=[R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted(q for q in A.rglob('*')if q.is_file())+[R/'production'/n for n in ('project.godot','PF_ExactWicklowCollisionReceiver.tscn','verify_brookmere.gd','verify_brookmere.gd.uid')]+sorted((R/'proof').glob('*.json'))
rows=[row(q)for q in p];editable=R/'Brookmere_Lane_Original_Editable_R1.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-STREETLIGHT-003','revision':'r1','ordinary_files':rows,'registered_material_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'registered_existing_source_helper_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'editable_lfs_held':row(editable),'status':'VALIDATING native/actual wall physical fit; actual art review pending'},indent=2)+'\n')
files=p+[editable,R/'source-handoff.json'];idx=[row(q)for q in files];out=R.parent/'Map001-Brookmere-Lane-Original-Unique-Source-Delta-R1.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for q in files:z.write(q,q.relative_to(R).as_posix())
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(out)as z:assert z.testzip()is None
assert out.stat().st_size<10_000_000
print(out,len(rows),sum(r['bytes']for r in rows),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest(),len(idx)+1)
