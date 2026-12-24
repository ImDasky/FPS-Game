"""Stage the exact existing self-contained native scene for an isolated QA run.
Do not commit the duplicate scene or overwrite the actual game."""
from pathlib import Path
import argparse,json,hashlib
r=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path,help='Read-only checked-out FPS-Game exact pinned revision');a=p.parse_args();receipt=json.loads((r/'evidence/existing-game-environment-pin.json').read_text())
for row in receipt['files']:
 src=a.repo/row['repository_path'];raw=src.read_bytes()
 assert len(raw)==row['exact_bytes']
 assert hashlib.sha256(raw).hexdigest()==row['sha256']
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha']
 if src.name=='relay_slice.tscn':
  dst=r/'production/inspection/host_GrayboxDay_fixture.tscn'
  assert dst.resolve()!=src.resolve()
  dst.write_bytes(raw)
  print('PASS original exact detached native scene staged, never modifies source',row['sha256'])
