"""Recreate this isolated Godot receiver from canonical repository bodies. No network, Git writes, symlinks or stored credentials."""
from pathlib import Path
import argparse,json,hashlib
ap=argparse.ArgumentParser();ap.add_argument('repository',type=Path);ap.add_argument('target',type=Path);args=ap.parse_args()
root=Path(__file__).resolve().parents[1];rows=json.loads((root/'proof/runtime-files.json').read_text())['runtime_files']
for row in rows:
 src=(args.repository/row['repository_path']).resolve();dst=(args.target/row['godot_path']).resolve()
 if not src.is_relative_to(args.repository.resolve()) or not dst.is_relative_to(args.target.resolve()):raise ValueError('invalid path')
 b=src.read_bytes()
 if len(b)!=row['bytes'] or hashlib.sha256(b).hexdigest()!=row['sha256']:raise ValueError('wrong body: '+row['repository_path'])
 if dst.exists() and dst.read_bytes()!=b:raise FileExistsError('refusing to replace divergent file '+str(dst))
 dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
print('Restored exact registered native runtime files:',len(rows))
