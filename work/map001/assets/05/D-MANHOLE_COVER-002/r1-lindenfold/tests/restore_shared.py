"""In a fresh extracted asset, restore only the referenced shared source maps by exact registered bytes. No network, deletes, external uploads, or donor package recompression."""
from pathlib import Path
import hashlib,os,sys,json
r,native=map(lambda x:Path(x).resolve(),sys.argv[1:3]);reg=json.loads((r/'source/shared-inputs.json').read_text());dst=r/'source/textures';dst.mkdir(parents=True,exist_ok=True)
for x in reg['source_texture_pins']:
 a=native/'textures'/x['name'];b=dst/x['name'];assert hashlib.sha256(a.read_bytes()).hexdigest()==x['sha256'],x['name']
 if not b.exists():os.link(a,b)
 assert hashlib.sha256(b.read_bytes()).hexdigest()==x['sha256']
print(len(reg['source_texture_pins']),'exact existing source map identities restored, no donors repackaged')
