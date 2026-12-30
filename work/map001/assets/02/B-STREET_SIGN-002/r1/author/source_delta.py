"""Unique actual source-only archive; prior exact stock, native sidewalk script and temporary derivative mesh stay references."""
from pathlib import Path
import json,hashlib,zipfile,os
R=Path(__file__).resolve().parents[1];P=Path(os.environ.get('CANAL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-002';pref='work/map001/assets/02/B-STREET_SIGN-002/r1/'
def row(p,n):
 assert p.is_file()and not p.is_symlink();b=p.read_bytes();return {'archive_path':n,'local_path':str(p),'canonical_path':pref+n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
f=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))]
f +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
f +=[(R/'restore-project.godot','production/project.godot')]
for name in ('verify_canalwalk.gd','verify_canalwalk.gd.uid','export_canalwalk_actual_grade.gd','export_canalwalk_actual_grade.gd.uid'):
 q=P/name
 if q.is_file():f.append((q,'production/'+name))
rows=[row(q,n)for q,n in f];ed=P.parent/'Canal_Walk_Original_Editable_R1.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-STREET_SIGN-002','revision':'r1','ordinary_files':rows,'editable_lfs_held':row(ed,ed.name),'existing_material_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_source_helper_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'existing_actual_grade_script_reference_only':json.loads((R/'proof/registered-sidewalk-geometry.json').read_text()),'status':'Native original grade/physical proof complete, actual visual review pending; no stock/temporary original grade mesh copied into archive'},indent=2)+'\n')
f +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(q,n)for q,n in f];a=R.parent/'Map001-Canal-Walk-Original-Unique-Source-Delta-R1.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for q,n in f:z.write(q,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip()is None
assert a.stat().st_size<=4_000_000
print(a,len(rows),sum(q['bytes']for q in rows),a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1)
