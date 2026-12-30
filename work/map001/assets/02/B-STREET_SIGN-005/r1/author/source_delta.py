"""Bounded unique original source archive: stock references not bodies."""
from pathlib import Path
import os,json,hashlib,zipfile
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('HAVEN_NATIVE_PROJECT',R.parent/'brookmere/production')).resolve();A=P/'Map001/Props/B-STREET_SIGN-005';pfx='work/map001/assets/02/B-STREET_SIGN-005/r1/'
def row(p,n):
 assert p.is_file() and not p.is_symlink()
 b=p.read_bytes();return {'archive_path':n,'local_path':str(p),'canonical_path':pfx+n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
files=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))]
files +=[(R/'proof'/n,'proof/'+n)for n in ('import.log','master.log','native-first-run.log','native-second-run.log','first-fits.log')]
files +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
files +=[(R/'restore-project.godot','production/project.godot'),(P/'verify_havencross.gd','production/verify_havencross.gd'),(P/'verify_havencross.gd.uid','production/verify_havencross.gd.uid')]
rows=[row(q,n)for q,n in files];ed=P.parent/'Havencross_Original_Editable_R1.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-STREET_SIGN-005','revision':'r1','ordinary_files':rows,'editable_lfs_held':row(ed,ed.name),'existing_shared_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_utility_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'existing_actual_wall_receiver_reference_only':json.loads((R/'proof/registered-wall-receiver.json').read_text()),'status':'Original native validated/wall fit; actual art inspection pending'},indent=2)+'\n')
files +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(q,n)for q,n in files];a=R.parent/'Map001-Havencross-Original-Unique-Source-Delta-R1.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
 for q,n in files:z.write(q,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip() is None
assert a.stat().st_size<=1_450_000
print(a,len(rows),sum(q['bytes']for q in rows),a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1)
