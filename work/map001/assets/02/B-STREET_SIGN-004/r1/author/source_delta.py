"""Unique bounded source archive only, prior source and stock remain references."""
from pathlib import Path
import os,json,hashlib,zipfile
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('ORCH_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-004';pfx='work/map001/assets/02/B-STREET_SIGN-004/r1/'
def row(p,n):
 assert p.is_file()and not p.is_symlink()
 b=p.read_bytes();return {'archive_path':n,'local_path':str(p),'canonical_path':pfx+n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
files=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))]
files +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
files +=[(R/'restore-project.godot','production/project.godot'),(P/'verify_orchard.gd','production/verify_orchard.gd'),(P/'verify_orchard.gd.uid','production/verify_orchard.gd.uid')]
rows=[row(q,n)for q,n in files];ed=P.parent/'Orchard_Mews_Original_Editable_R1.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-STREET_SIGN-004','revision':'r1','ordinary_files':rows,'editable_lfs_held':row(ed,ed.name),'existing_shared_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_utility_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'existing_actual_wall_receiver_reference_only':json.loads((R/'proof/registered-wall-receiver.json').read_text()),'status':'Original native validated/wall fit and true physical weather hood/opaque cards, actual source art review pending'},indent=2)+'\n')
files +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(q,n)for q,n in files];a=R.parent/'Map001-Orchard-Mews-Original-Unique-Source-Delta-R1.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for q,n in files:z.write(q,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip()is None
assert a.stat().st_size<=3_000_000
print(a,len(rows),sum(q['bytes']for q in rows),a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1)
