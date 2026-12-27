"""Clean standalone test setup only, not redistribution as new media."""
from pathlib import Path
import sys,hashlib,json,shutil
r=Path(__file__).resolve().parents[1];original=Path(sys.argv[1]);target=Path(sys.argv[2])/'Map001/Props/C-TABLE-003'
for item in json.load(open(r/'proof/shared-wood-dependencies.json'))['files']:
 p=original/item['path'];b=p.read_bytes();assert len(b)==item['size']and hashlib.sha256(b).hexdigest()==item['sha256'];o=target/item['path'];o.parent.mkdir(parents=True,exist_ok=True)
 if o.exists() and o.read_bytes()!=b:raise RuntimeError('Different existing '+str(o))
 if not o.exists():o.write_bytes(b)
 if p.with_name(p.name+'.import').exists():shutil.copyfile(p.with_name(p.name+'.import'),o.with_name(o.name+'.import'))
print('exact shared existing wood source files verified and available:',6)
