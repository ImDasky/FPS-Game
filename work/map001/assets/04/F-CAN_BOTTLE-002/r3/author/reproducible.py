"""Rebuild all original native geometry, PBR and diagnostic controls in isolation."""
from pathlib import Path
import hashlib,json,subprocess,tempfile,shutil,sys
D=Path(__file__).resolve().parents[1];results=[]
with tempfile.TemporaryDirectory(prefix='F002-rebuild-') as t:
 T=Path(t)
 for f in ['author','production/meshes','production/textures','proof']:(T/f).mkdir(parents=True,exist_ok=True)
 for nm in ('author_bottle.py','author_surface.py'):
  shutil.copy2(D/'author'/nm,T/'author'/nm);subprocess.run([sys.executable,str(T/'author'/nm)],stdout=subprocess.DEVNULL,check=True)
 for a in [*sorted((T/'production').rglob('*.obj')),*sorted((T/'production').rglob('*.png')),T/'proof/UndentedControl.obj']:
  name=a.relative_to(T);h0=hashlib.sha256((D/name).read_bytes()).hexdigest();h1=hashlib.sha256(a.read_bytes()).hexdigest();results.append({'path':str(name),'sha256':h0,'rebuild_matches':h0==h1})
out={'asset':'F-CAN_BOTTLE-002','kind':'independent clean folder rerun of original interactive-author code, exact 2 OBJs + 3 atlas channels + real shape-control','passed':sum(r['rebuild_matches'] for r in results),'total':len(results),'files':results}
(D/'proof/rebuild-parity.json').write_text(json.dumps(out,indent=2)+'\n');print(out['passed'],out['total']);assert all(r['rebuild_matches'] for r in results)
