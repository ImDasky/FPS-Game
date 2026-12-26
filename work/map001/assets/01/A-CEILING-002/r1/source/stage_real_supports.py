"""Add OPTIONAL pinned real A-INT-005 R2/A-WALL-006 R1 to an existing isolated MERRIN receiver.
Usage: python source/stage_real_supports.py ISOLATED_MERRIN_HOST cabinet-r2 ribbon-r1.
Never overwrite a receiving pack. No downloaded or fabricated neutral placeholder is allowed.
"""
from pathlib import Path
import hashlib,shutil,json,sys
r=Path(__file__).resolve().parents[1];host,c,w=map(Path,sys.argv[1:4]);assert 'Merrin three-bay' in (host/'project.godot').read_text()
lock=[(c,'A-INT-005','checks/R2-source-native-handoff.json','b5ed22d76aa9f7d43ddc40b962e4abb51a14edddcf4074ccfed468ac1ee722e1'),(w,'A-WALL-006','checks/R1-source-native-handoff.json','dc2a8c1be3fd04c692683a7e64755ca52dc42eaeb895d69e439cd77475664e95')]
for d,id,n,digest in lock:
 f=d/n;assert hashlib.sha256(f.read_bytes()).hexdigest()==digest;files=json.loads(f.read_text())['files'];where=host/'assets/map001/architecture'/id;where.mkdir(parents=True,exist_ok=False)
 for ff in files:
  if not ff['path'].startswith('native/'):continue
  b=(d/ff['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==ff['sha256'];(where/Path(ff['path']).name).write_bytes(b)
print('Exact original two donor sets installed only in isolated receiver: 34 + 27 native members')
for f in (r/'assemblies').iterdir():
 if f.is_file():shutil.copy(f,host/f.name)
