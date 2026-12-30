"""Correct exact original selected receiver closure without replacing native asset source.
Run only against isolated output of create_isolated_transition_candidate.py."""
import hashlib,json,os,sys
from pathlib import Path
D=Path(sys.argv[1]);H=Path(sys.argv[2]);lock=Path(sys.argv[3])
p=D/'actual-receiver-source-closure-correction.json'
receipt=json.loads(p.read_text())
assert hashlib.sha256(lock.read_bytes()).hexdigest()==receipt['prior_original_source_lock_sha256']
k=receipt['runtime'];assert not Path(k).is_absolute() and '..' not in Path(k).parts
j=json.loads(lock.read_text())['all_source_pins'][k]
b=(H/k).read_bytes();assert b==Path(j['source_path']).read_bytes() and hashlib.sha256(b).hexdigest()==j['sha256']==receipt['sha256'] and len(b)==j['bytes']==receipt['bytes']
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==receipt['Git_blob']=='1e597ce5be369ebb26bc57cb6a0ea1d87ded8908'
S=D/'staged'/k;S.parent.mkdir(parents=True,exist_ok=True)
if S.is_file():assert S.read_bytes()==b
else:os.link(H/k,S)
print('exact retained source',k,len(b),receipt['Git_blob'])
