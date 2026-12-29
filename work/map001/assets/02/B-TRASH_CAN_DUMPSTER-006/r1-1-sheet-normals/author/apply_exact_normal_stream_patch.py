"""Reconstruct exact R1.1 revised native OBJs from original R1 plus sparse normal-stream patch.
No shared material source copies. By default only verifies reconstructed bytes; --output writes unique revised bodies."""
from pathlib import Path
import argparse,hashlib,json
ap=argparse.ArgumentParser();ap.add_argument('--base-root',required=True);ap.add_argument('--patch',required=True);ap.add_argument('--expected-revised-root');ap.add_argument('--output');args=ap.parse_args()
base=Path(args.base_root)/'production/Map001/Props/B-TRASH_CAN_DUMPSTER-006/meshes'
patch=json.loads(Path(args.patch).read_text());out={}
for k,q in patch.items():
 raw=(base/q['base_file']).read_bytes();assert hashlib.sha256(raw).hexdigest()==q['base_sha256']and len(raw)==q['base_bytes']
 lines=raw.decode().splitlines(keepends=True)
 for i,l in q['line_replacements']:
  assert lines[i].startswith('vn ')and l.startswith('vn ');lines[i]=l+'\n'
 b=''.join(lines).encode();assert hashlib.sha256(b).hexdigest()==q['result_sha256']and len(b)==q['result_bytes']
 if args.expected_revised_root:
  p=Path(args.expected_revised_root)/q['result_file'];assert p.read_bytes()==b
 if args.output:
  dst=Path(args.output);dst.mkdir(parents=True,exist_ok=True);(dst/q['result_file']).write_bytes(b)
 out[k]={'result_file':q['result_file'],'sha256':q['result_sha256'],'bytes':len(b),'exact_verified':True,'changed_normal_lines':len(q['line_replacements'])}
print(json.dumps(out,indent=2))
