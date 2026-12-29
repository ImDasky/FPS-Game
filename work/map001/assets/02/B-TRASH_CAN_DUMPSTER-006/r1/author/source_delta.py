"""Exact unique bounded source delta; no existing stock, links, previous project bodies or cache included."""
from pathlib import Path
import os,hashlib,json,zipfile
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve()
A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006';pfx='work/map001/assets/02/B-TRASH_CAN_DUMPSTER-006/r1/'
def row(p,name):
 assert p.is_file()and not p.is_symlink(),p;b=p.read_bytes()
 return {'archive_path':name,'local_path':str(p),'canonical_path':pfx+name,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
items=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))]
items +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
items +=[(R/'restore-project.godot','production/project.godot'),(P/'verify_kinsley.gd','production/verify_kinsley.gd'),(P/'verify_kinsley.gd.uid','production/verify_kinsley.gd.uid')]
rows=[row(p,n)for p,n in items];ed=P.parent/'Kinsley_Mews_Original_Editable_R1.blend';editable=row(ed,ed.name)
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-TRASH_CAN_DUMPSTER-006','revision':'r1','ordinary_files':rows,'editable_lfs_held':editable,'shared_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_mesh_helper_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'existing_actual_sidewalk_geometry_reference_only':json.loads((R/'proof/registered-sidewalk-geometry.json').read_text()),'status':'VALIDATING actual native and geometry fit; visual review pending. Existing host previously authorized files untouched.'},indent=2)+'\n')
items +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(p,n)for p,n in items];a=R.parent/'Map001-Kinsley-Mews-Original-Unique-Source-Delta-R1.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p,n in items:z.write(p,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip()is None
assert a.stat().st_size<6_000_000
print(a,len(rows),sum(q['bytes']for q in rows),a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1)
