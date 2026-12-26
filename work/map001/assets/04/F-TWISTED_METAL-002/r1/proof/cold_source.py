"""Fresh source-only byte-identical rebuild independent of delivered OBJ/atlas/native resource. No borrowed previews used."""
from pathlib import Path
import tempfile,shutil,subprocess,json,hashlib,sys
P=Path(__file__).resolve().parents[1];H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='halden-editable-') as t:
 W=Path(t);shutil.copytree(P/'author',W/'author');(W/'proof').mkdir();(W/'production/maps').mkdir(parents=True)
 for cmd in ('form.py','finish.py','native.py'):subprocess.run([sys.executable,'-B',str(W/'author'/cmd)],check=True,stdout=subprocess.DEVNULL)
 files={}
 for q in sorted((W/'production').rglob('*')):
  if not q.is_file():continue
  rel=q.relative_to(W);f=P/rel;files[str(rel)]={'identical':f.is_file() and H(q)==H(f),'sha256':H(q),'bytes':q.stat().st_size}
 assert len(files)==7 and all(v['identical'] for v in files.values())
 (P/'proof/actual-source-only-rebuild.json').write_text(json.dumps({'generated_count':len(files),'mode':'Only original editable supply crops, hand-drawn typography/rules and geometry scripts copied to clean temporary directory. Does not consume finished meshes/maps. Godot authored import sidecars kept separate.','files':files},indent=2)+'\n');print(len(files))
