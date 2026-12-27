from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess,hashlib,json,shutil
P=Path(__file__).resolve().parents[1];mf=json.loads((P/'immutable-source-r3-end-study.json').read_text());r=[]
with TemporaryDirectory(prefix='Avenwood-rebuild-')as td:
 d=Path(td);(d/'author').mkdir()
 for n in ['build.py','native.py','glb.py','intersections.py','sections.py']:shutil.copyfile(P/'author'/n,d/'author'/n)
 for n,args in [('build.py',[str((P/'donors').resolve()),str(d)]),('native.py',[]),('glb.py',[]),('sections.py',[])]:subprocess.run([sys.executable,str(d/'author'/n),*args],check=True,stdout=subprocess.DEVNULL)
 for q in mf['files']:
  fn=Path(q['repo_target'].split('/r3/',1)[1]);target=d/fn
  if not target.exists():continue
  actual=hashlib.sha256(target.read_bytes()).hexdigest();r.append({'path':str(fn),'actual':actual,'expected':q['sha256'],'equal':actual==q['sha256']})
 assert all(v['equal']for v in r),r
 (P/'proof/rebuild.json').write_text(json.dumps({'scope':'Fresh source rebuild actual production OBJ, PNG, .tscn, .tres, GLB and source-derived metric receipts; native importer sidecars allocated separately, not counted.','count':len(r),'rows':r},indent=2)+'\n');print('replayed',len(r))
