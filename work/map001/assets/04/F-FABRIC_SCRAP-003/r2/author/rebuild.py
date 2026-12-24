"""Blind author regeneration of three receiving meshes, two matched negatives and three original PBR PNGs."""
from pathlib import Path
import tempfile,subprocess,sys,shutil,hashlib,json,os
D=Path(__file__).resolve().parents[1];h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='wren-r2-clean-author-') as tmp:
 T=Path(tmp)/'new';[(T/p).mkdir(parents=True) for p in ['author','production/meshes','production/textures','proof']]
 for p in ['weave.py','author_plies.py','author_lod.py','author_surface.py']:shutil.copy(D/'author'/p,T/'author'/p)
 for p in ['author_plies.py','author_lod.py','author_surface.py']:subprocess.run([sys.executable,str(T/'author'/p)],env=dict(os.environ,WREN_STAGE=str(T)),capture_output=True,check=True)
 rows=[{'relative_path':str(p.relative_to(T)),'exact':h(p)==h(D/p.relative_to(T)),'sha256_rebuilt':h(p),'sha256_receiving':h(D/p.relative_to(T))} for p in sorted(T.rglob('*')) if p.is_file() and p.suffix in ('.obj','.png')];o={'kind':'fresh empty path rerun all authored source; sequential deterministic native files, no original mesh or texture copied in','matches':sum(x['exact'] for x in rows),'total':len(rows),'outputs':rows};(D/'proof/rebuild.json').write_text(json.dumps(o,indent=2)+'\n');print(o['matches'],o['total']);assert o['matches']==len(rows)==8
