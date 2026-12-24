"""Rebuild in a blank slate; compare the native exports, not an approximate shape checksum."""
from pathlib import Path
import tempfile,shutil,os,sys,subprocess,hashlib,json
D=Path(__file__).resolve().parents[1];h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();res=[]
with tempfile.TemporaryDirectory(prefix='civic-fragment-rebuild-') as t:
 T=Path(t)
 for path in ['author','production/meshes','production/textures','production/collision','proof']:(T/path).mkdir(parents=True)
 for p in ('form.py','author_mesh.py','author_surface.py','author_proxy.py'):shutil.copy(D/'author'/p,T/'author'/p)
 for p in ('author_mesh.py','author_surface.py','author_proxy.py'):subprocess.run([sys.executable,str(T/'author'/p)],check=True,stdout=subprocess.DEVNULL)
 files=[*sorted((T/'production').rglob('*.obj')),*sorted((T/'production').rglob('*.png')),*sorted((T/'production').rglob('*.tres')),T/'proof/NoCoarseRelief.obj']
 for f in files:
  path=f.relative_to(T);res.append({'path':str(path),'sha256':h(D/path),'exact_independent_rebuild':h(f)==h(D/path)})
result={'asset':'F-CONCRETE-002','independent_empty_directory_rebuild':True,'passed':sum(r['exact_independent_rebuild'] for r in res),'total':len(res),'files':res}
(D/'proof/rebuild-parity.json').write_text(json.dumps(result,indent=2)+'\n');print(result['passed'],result['total']);assert result['passed']==result['total']==8
