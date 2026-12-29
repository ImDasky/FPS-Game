from pathlib import Path
import json,hashlib,sys
p=Path(__file__).resolve().parents[1]/'evidence'
m=json.loads((p/'native-motion-fragment-index.json').read_text());raw=b''
for f in m['fragments_concatenate_in_order']:
 b=(p/'native-motion-raw-fragments'/f['file']).read_bytes()
 assert len(raw)==f['offset'] and len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'];raw+=b
assert len(raw)==m['canonical_raw_bytes'] and hashlib.sha256(raw).hexdigest()==m['canonical_raw_sha256']
Path(sys.argv[1]).write_bytes(raw)
