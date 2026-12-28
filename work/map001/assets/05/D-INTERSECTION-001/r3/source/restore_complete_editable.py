"""Recover the complete, byte-identical latest native Calver .blend without buying LFS or re-storing unchanged original data. Pass the independently archived original R1 zip and this R3 custody zip. Fails closed on a wrong file. Requires the standard zstd executable."""
from pathlib import Path
import hashlib,argparse,zipfile,tempfile,subprocess
sha=lambda data:hashlib.sha256(data).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--r1-zip',required=True,type=Path);p.add_argument('--r3-zip',required=True,type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args();assert not a.out.exists()
with tempfile.TemporaryDirectory()as td:
 w=Path(td)
 with zipfile.ZipFile(a.r1_zip)as z:base=z.read('source/D-INTERSECTION-001-Calver-Editable.blend')
 assert sha(base)=='fa1a3568b7ffebd4d60d2ca00ace9abbcd99dd2a3c51f16812fa470c3e74bded','not the actual preserved original'
 (w/'base.blend').write_bytes(base)
 with zipfile.ZipFile(a.r3_zip)as z:delta=z.read('source/D-INTERSECTION-001-Calver-R3-Editable.blend.zstpatch')
 (w/'delta.zst').write_bytes(delta)
 subprocess.run(['zstd','-q','-d','--patch-from='+str(w/'base.blend'),str(w/'delta.zst'),'-o',str(w/'restored.blend')],check=True)
 raw=(w/'restored.blend').read_bytes();assert len(raw)==57581284 and sha(raw)=='2a4c78f7ab956f80038c6952d317249671cae8cb636bb27bcf876bff31195df3';a.out.parent.mkdir(exist_ok=True,parents=True);a.out.write_bytes(raw);print('Verified full original R3 Blender file:',len(raw),sha(raw))
