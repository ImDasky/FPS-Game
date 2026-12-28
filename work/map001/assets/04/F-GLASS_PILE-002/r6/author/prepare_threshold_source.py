"""Copy the existing exact native D-SIDEWALK-003 R2 support and shared material bodies into a test fixture; no network or changes to Git. Usage: python prepare_threshold_source.py --repo /path/to/complete/checkout --out /temporary/path; set COMBER_HOST to the printed directory for R4–R6 cold tests."""
from pathlib import Path
import argparse,hashlib,json,subprocess
p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();rows=json.loads(Path(__file__).with_name('threshold-source-pins.json').read_text());a.out.mkdir(parents=True,exist_ok=True);total=0
for r in rows['files']:
 q=a.repo/r['repo_path'];z=q.read_bytes()if q.is_file()else b''
 if len(z)!=r['bytes']or hashlib.sha256(z).hexdigest()!=r['sha256']:
  z=subprocess.check_output(['git','-C',str(a.repo),'cat-file','blob',r['git_blob']])
 assert len(z)==r['bytes'] and hashlib.sha256(z).hexdigest()==r['sha256'],r['repo_path'];target=a.out/r['fixture'];target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists() and target.read_bytes()!=z:raise SystemExit('Non-matching existing fixture member; refusing to overwrite: '+str(target))
 if not target.exists():target.write_bytes(z)
 assert target.read_bytes()==z;total+=len(z)
print('COMBER_HOST',a.out, 'files',len(rows['files']),'bytes',total)
