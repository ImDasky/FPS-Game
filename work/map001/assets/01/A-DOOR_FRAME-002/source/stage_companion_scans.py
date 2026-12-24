"""Optional CPU presentation-room supports only. Never required to load the frame. Uses prior authorized material archives and refuses to replace an existing output."""
import hashlib,sys,json,zipfile
from pathlib import Path
p=Path(sys.argv[1]);lib=Path(sys.argv[2]);assert not p.exists();p.mkdir(parents=True)
for n,r in json.loads((Path(__file__).parent/'optional-receiving-lock.json').read_text()).items():
 zf=lib/r['archive'];h=hashlib.sha256()
 with zf.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 assert h.hexdigest()==r['sha256']
 with zipfile.ZipFile(zf) as z:
  for key,v in r['files'].items():
   raw=z.read(key);assert hashlib.sha256(raw).hexdigest()==v;(p/Path(key).name).write_bytes(raw)
