"""Fresh disposable source-only rebuild; does not read delivered OBJ/PNG to produce replacements."""
from pathlib import Path
import tempfile,shutil,subprocess,json,hashlib,os,sys
P=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='bracken-source-rebuild-') as n:
 T=Path(n);shutil.copytree(P/'author',T/'author');(T/'production/meshes').mkdir(parents=True);(T/'production/maps').mkdir();(T/'production/materials').mkdir();(T/'proof').mkdir()
 for script in ('form.py','finish.py','native.py'):subprocess.run([sys.executable,'-B',str(T/'author'/script)],check=True,stdout=subprocess.DEVNULL)
 rr={}
 for q in sorted((T/'production').rglob('*')):
  if not q.is_file():continue
  rel=q.relative_to(T);r=P/rel;rr[str(rel)]={'sha256':sha(q),'matches_original':r.is_file() and sha(q)==sha(r),'bytes':q.stat().st_size}
 assert len(rr)==15 and all(r['matches_original'] for r in rr.values()),rr
 (P/'proof/actual-cold-rebuild.json').write_text(json.dumps({'scope':'Generated only from editable geometry/PBR/native authoring and bundled registered intact stock crop. Source-side import UID sidecars are preserved separately, not counted as regenerated geometry/maps.','count':len(rr),'files':rr},indent=2)+'\n');print('reproduced',len(rr))
