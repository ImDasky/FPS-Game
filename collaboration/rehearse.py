"""Rehearse the v7 masonry control under a new path. Never edit the distributed source."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'DOT-FPS-Production-v7'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('destination',type=Path)
p.add_argument('--blender',type=Path,help='Full path to Blender 4.3.2 to render controls')
args=p.parse_args()
dst=args.destination.resolve()
if dst.is_relative_to(src):p.error('Choose a new folder outside v7')
dst.mkdir(parents=True,exist_ok=False)
for part in ['brick','primitives','tools/example']:
    shutil.copytree(src/part,dst/part,ignore=shutil.ignore_patterns('__pycache__'))
work=dst/'brick'
def run(*args,report=None):
    print('Running',*map(str,args),flush=True)
    result=subprocess.run(args,cwd=work,check=True,stdout=subprocess.PIPE if report else None)
    if report:(work/report).write_bytes(result.stdout)
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
run(sys.executable,'-B','skin.py','relief')
run(sys.executable,'-B','diagnose.py','relief',report='geometry-report.json')
run(sys.executable,'-B','transfer.py','relief','transfer')
results={}
for output,control in [('relief/mesh.f32','master.f32'),('relief/model.json','model.json'),('geometry-report.json','brick-diagnostics.json'),('transfer/Depot-Relief.glb','Depot-Relief.glb')]:
    a,b=digest(work/output),digest(src/'examples'/control)
    results[output]=dict(sha256=a,reference=b,identical=a==b)
if args.blender:
    for name,views in [('relief','save main clay clay-right grazing clay-raking'),('old','main clay'),('transfer','main')]:
        run(args.blender.resolve(),'-b','--factory-startup','--disable-autoexec','-t','8','--python-exit-code','1','-P','views.py','--',name,'1440','48','plates',*views.split())
(dst/'comparison.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
if not all(v['identical'] for v in results.values()):sys.exit('Byte differences found. Investigate build and numerical environment before reuse.')
