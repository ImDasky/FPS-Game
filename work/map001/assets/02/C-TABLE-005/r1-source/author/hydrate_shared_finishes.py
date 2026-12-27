"""Verify actual existing registered Sella/Tressa resources; copy only to isolated native build roots, never duplicate donor assets in the new submitted item."""
from pathlib import Path
import hashlib,json,sys,shutil
r=Path(__file__).resolve().parents[1];donor=Path(sys.argv[1]);target=Path(sys.argv[2]);R=json.load(open(r/'proof/shared-finishes.json'))
for desc in R['files']:
 p=donor/desc['path'];q=target/desc['path'];b=p.read_bytes();assert len(b)==desc['bytes'] and hashlib.sha256(b).hexdigest()==desc['sha256'],desc['path']
 q.parent.mkdir(parents=True,exist_ok=True)
 if q.exists() and b!=q.read_bytes():raise ValueError('different existing donor '+str(q))
 if not q.exists():q.write_bytes(b)
 if p.with_name(p.name+'.import').is_file():shutil.copyfile(p.with_name(p.name+'.import'),q.with_name(q.name+'.import'))
print('Verified and installed only in intended test host',len(R['files']))
