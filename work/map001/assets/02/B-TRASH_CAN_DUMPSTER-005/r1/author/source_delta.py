"""Create exact bounded private unique-source delta, canonical ordinary Git manifest; not Git/LFS upload."""
from pathlib import Path
import hashlib,json,zipfile
R=Path(__file__).resolve().parents[1]
A=R/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-005'
prefix='work/map001/assets/02/B-TRASH_CAN_DUMPSTER-005/r1/'
def record(p):
 b=p.read_bytes();return {'archive_path':p.relative_to(R).as_posix(),'local_path':str(p),'canonical_path':prefix+p.relative_to(R).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
ordinary=[R/'README.md',R/'registered-stock.json']+sorted((R/'author').glob('*.py'))+sorted(A.rglob('*'))+[R/'production/project.godot',R/'production/verify_branwick.gd',R/'production/verify_branwick.gd.uid']+sorted((R/'proof').glob('*.json'))
ordinary=[p for p in ordinary if p.is_file()]
rows=[record(p)for p in ordinary]
editable=R/'Branwick_Square_Original_Editable_R1.blend'
(R/'source-handoff.json').write_text(json.dumps({'asset_id':'B-TRASH_CAN_DUMPSTER-005','revision':'r1','ordinary_files':rows,'shared_stock_reference_only':json.loads((R/'registered-stock.json').read_text()),'editable_lfs_held':record(editable),'status':'VALIDATING; actual native gated, art review pending, private verification pending'},indent=2)+'\n')
archive=R.parent/'Map001-Branwick-Square-Original-Unique-Source-Delta-R1.zip'
allfiles=ordinary+[editable,R/'source-handoff.json']
idx=[record(p)for p in allfiles]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in allfiles:z.write(p,p.relative_to(R).as_posix())
 z.writestr('archive-member-sha256.json',json.dumps(idx,indent=2)+'\n')
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
print(archive,len(rows),sum(x['bytes']for x in rows),archive.stat().st_size,hashlib.sha256(archive.read_bytes()).hexdigest(),len(idx)+1)
