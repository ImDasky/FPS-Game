"""Rebuild the 12 original, editable OBJ meshes + prefab, glass material and fixed collider into NEW_OUTPUT.
Usage python -B source/rebuild.py <exact CC0 Concrete040 16-bit height PNG> <NEW_OUTPUT>.
Never modify a previous source or engine cache. Existing native sidecars are import settings, not compiled output.
"""
from pathlib import Path
import hashlib,json,sys,subprocess,tempfile,shutil
source=Path(__file__).resolve().parent; r=source.parent
height=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(exist_ok=False,parents=True)
expected=sorted(p.name for p in (r/'native').iterdir() if p.suffix in ('.tscn','.tres','.obj'))
with tempfile.TemporaryDirectory(prefix='ribbon-') as td:
 temp=Path(td)
 for prog,args in [('make_ribbon.py',[temp]),('build_glazing.py',[temp]),('finish_sill.py',[height,temp]),('make_native.py',[temp])]:
  subprocess.run([sys.executable,'-B',str(source/prog),*map(str,args)],check=True,stdout=subprocess.DEVNULL)
 for name in expected:shutil.copyfile(temp/name,out/name)
persist={}
for name in expected:
 b=(out/name).read_bytes();orig=(r/'native'/name).read_bytes();persist[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'same_as_runtime':b==orig}
summary={'asset':'A-WALL-006','source':'original parametric editable construction and physically scanned-weathering sill mesh; no imported commercial game art','files':persist,'total_bytes':sum(v['bytes'] for v in persist.values()),'pass':all(v['same_as_runtime'] for v in persist.values())}
(out/'reproducible-native.json').write_text(json.dumps(summary,indent=2)+'\n');print('Exact native output',sum(v['same_as_runtime'] for v in persist.values()),'/',len(persist),summary['total_bytes']);sys.exit(0 if summary['pass'] else 3)
