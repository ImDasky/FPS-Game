"""Compact actual original source + unique native candidate, registered stock and previous fixtures only exact refs."""
from pathlib import Path
import hashlib,json,zipfile
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-PLANTER-004';pfx='work/map001/assets/02/B-PLANTER-004/r1/'
def row(p,n):
 b=p.read_bytes();return {'archive_path':n,'local_path':str(p),'canonical_path':pfx+n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
files=[(q,q.relative_to(R).as_posix())for q in [R/'README.md',R/'registered-stock.json',R/'registered-source-helper.json']+sorted((R/'author').glob('*.py'))+sorted((R/'proof').glob('*.json'))+sorted((R/'proof').glob('*.log'))]
files +=[(q,'production/'+q.relative_to(P).as_posix())for q in sorted(A.rglob('*'))if q.is_file()]
files +=[(P/n,'production/'+n)for n in ('project.godot','verify_rookery.gd','verify_rookery.gd.uid')]
rows=[row(q,n)for q,n in files];ed=R/'Rookery_Court_Original_Editable_R1.blend'
data={'asset_id':'B-PLANTER-004','revision':'r1','ordinary_files':rows,'editable_lfs_held':row(ed,ed.name),'existing_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'existing_source_helper_reference_only':json.loads((R/'registered-source-helper.json').read_text()),'existing_actual_grade_receiver_reference_only':json.loads((R/'proof/registered-sidewalk-geometry.json').read_text()),'existing_original_grade_material_reference_only':json.loads((R/'proof/actual-grade-render-reference.json').read_text()),'status':'Actual native verified; source optical pending'}
(R/'source-handoff.json').write_text(json.dumps(data,indent=2)+'\n')
files +=[(ed,ed.name),(R/'source-handoff.json','source-handoff.json')];idx=[row(q,n)for q,n in files];a=R/'Map001-Rookery-Court-Original-Unique-Masonry-Source-R1.zip'
with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=8)as z:
 for q,n in files:z.write(q,n)
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(a)as z:assert z.testzip()is None
assert a.stat().st_size<=1_200_000
print(len(rows),sum(q['bytes']for q in rows),a.stat().st_size,hashlib.sha256(a.read_bytes()).hexdigest(),len(idx)+1,'ordinary manifest',hashlib.sha256((R/'source-handoff.json').read_bytes()).hexdigest())
